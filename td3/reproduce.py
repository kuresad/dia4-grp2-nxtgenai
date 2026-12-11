#!/usr/bin/env python3
"""Rebuild both TD3 tables and their per-question evidence, entirely offline."""
import csv
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(ROOT / "td2"), str(ROOT / "td2/B-consensus")]
from common import (REFERENCE, TRACES_BASE, load_vote, proposal_from_row,
                    question_families, read_csv, reference_rows, reference_values)
from probes import population_lines
from sandbox_sqlite import execute_query

SMALL = "openai/gpt-oss-20b"
LARGE = "openai/gpt-oss-120b"
DAY = "inclusionai/ling-3.0-flash-sante:free"
NORTH = "cohere/north-mini-code:free"
DOTS = "dots-studio/dots-3-note-preview:free"
QWEN = "qwen/qwen3.8-27b"
CONFIGS = {
    "20b solo": (SMALL,), "120b solo": (LARGE,), "Day model solo": (DAY,),
    "TD2 quorum": (LARGE, NORTH, QWEN), "Day quorum": (LARGE, SMALL, DAY),
    "TD2 routing": (),
}
# The TD2 dashboard policy, with base-batch eligibility and included capacity.
ROUTES = {
    "period": (NORTH, DOTS, SMALL), "product list": (NORTH, DOTS, SMALL),
    "completed age at a date": (SMALL, LARGE, QWEN),
    "age at the order": (SMALL, LARGE), "combinations": (SMALL,),
}
BASE = "td1/traces-td1-base.csv"
DAY_FILE = "td3/traces-day-model.csv"
FREE_EVIDENCE = "td1/five-model-summary-en.csv, Groq Free plan for TD1 runs of 2026-10-21"
NA = "N/A"
ERROR_COST = D("0.50")
ABSTENTION_COST = D("0.10")


def save(name, rows):
    with (HERE / name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def money(tokens, price):
    return (D(tokens[0]) * D(price["input_usd_per_million"])
            + D(tokens[1]) * D(price["output_usd_per_million"])) / D(1_000_000)


def displayed(amount):
    return NA if amount is None else format(amount, ".10f")


def checked_value(case, family, value, refs):
    if value is None:
        return None, "no executable value"
    if family in ("completed age at a date", "age at the order"):
        if value == 0 and population_lines(case) > 0:
            return None, "non-empty check rejected zero"
        return value, "non-empty check passed"
    if family == "combinations":
        # Remove the age restriction from the trusted query, keeping date/product filters.
        upper_sql, count = re.subn(r" AND c\.birth_date > DATE\(.*$", "", refs[case]["sql"])
        if count != 1:
            raise ValueError(f"{case}: cannot construct the relaxed bound query")
        result = execute_query(ROOT / "data/boutique.sqlite", upper_sql)
        if not result["ok"]:
            raise ValueError(f"{case}: could not compute bound: {result}")
        upper = result["value"]
        return (value if value <= upper else None), f"upper bound {upper} cents"
    return value, "read-only integer output"


def replay(cells, references, families, refs, prices, outage):
    vote = load_vote()
    details, totals = [], []
    for config, panel in CONFIGS.items():
        attempts, outcomes, used_models = [], Counter(), set()
        for case, truth in references.items():
            taken, proposals = [], []
            routes = panel or ROUTES[families[case]]
            for model in routes:
                traces = cells[model, case]
                if outage and model == LARGE:
                    traces = [dict(traces[0], http_status="404", value="", verdict="not_executed",
                                   tokens_prompt="", tokens_completion="", tokens_reasoning="",
                                   cost_native="", nature="simulation", latency_ms="",
                                   locator="td3/modified-case-en.md (HTTP 404)")]
                taken.extend(traces)
                proposal = proposal_from_row(traces[-1])
                proposals.append(proposal)
                if not panel and traces[-1]["http_status"] == "200":
                    break
            if len(panel) == 3:
                decision = vote(proposals, 2)
                value, check = decision["value"], f'{decision["votes"]} votes, k=2, n=3'
            elif panel:
                value, check = proposals[0].value, "solo"
            else:
                value, check = checked_value(case, families[case], proposals[-1].value, refs)
            outcome = "abstentions" if value is None else "correct" if value == truth else "incorrect"
            outcomes[outcome] += 1
            attempts.extend(taken)
            used_models.update(r["model_requested"] for r in taken)
            details.append(dict(configuration=config, case_id=case, family=families[case], value=value,
                                reference=truth, outcome=outcome, check=check,
                                attempts=" | ".join(f'{r["model_requested"]} HTTP {r["http_status"]} '
                                                    f'{r["tokens_prompt"]}/{r["tokens_completion"]} '
                                                    f'{r["locator"]}' for r in taken)))
        totals.append(summarize(config, panel, attempts, outcomes, used_models, prices, references))
    return totals, details


def summarize(config, panel, attempts, outcomes, models, prices, references):
    usage = costed = failures = tokens_in = tokens_out = 0
    subtotal = actual = D(0)
    estimated_complete = actual_complete = True
    price_models, evidence = set(), set()
    for r in attempts:
        model = r["model_requested"]
        status = r["http_status"]
        refused = status in {"401", "403", "404", "429"}
        if status != "200":
            failures += 1
        if refused:
            evidence.add(f"HTTP {status}, refused before answer")
            continue
        raw_tokens = (r["tokens_prompt"], r["tokens_completion"])
        known = all(token.isdecimal() for token in raw_tokens)
        price = prices[r["provider"], model]
        price_models.add((r["provider"], model))
        if known:
            usage += 1
            tokens_in += int(raw_tokens[0])
            tokens_out += int(raw_tokens[1])
        if known and price["input_usd_per_million"] != NA and price["output_usd_per_million"] != NA:
            subtotal += money(raw_tokens, price)
            costed += 1
        else:
            estimated_complete = False
        if r["cost_native"]:
            actual += D(r["cost_native"])
            evidence.add("cost_native in trace (historical for replay)")
        elif status == "200" and r["provider"] == "groq" and r.get("in_base_batch") == "yes":
            evidence.add(FREE_EVIDENCE)
        else:
            actual_complete = False
    dates = sorted(f'{model}: {prices[provider, model]["price_date"]}' for provider, model in price_models)
    sources = sorted(f'{model}: {prices[provider, model]["price_source"]}' for provider, model in price_models)
    origins = {r["nature"] for r in attempts}
    files = sorted({r["locator"].split("#")[0].split(" (")[0] for r in attempts})
    # elapsed_seconds: sum of latency_ms of every attempt read, as if the calls were sequential.
    # A simulated HTTP 404 has no measured latency, so the sum is N/A (never 0).
    latencies = [r["latency_ms"] for r in attempts]
    elapsed = (NA if not all(latencies)
               else format(sum(D(ms) for ms in latencies) / D(1000), ".3f"))
    cases = sorted(references)
    limitations = ("Offline batch; historical costs; TD2 dashboard policy fitted on base cells"
                   if not panel else "Offline batch; historical costs; correlated questions")
    limitations += ("; elapsed_seconds = sum of latency_ms of the attempts (sequential calls), "
                    "replay latency from the original run" if elapsed != NA
                    else "; elapsed_seconds N/A: a simulated HTTP 404 has no measured latency")
    # Columns in the order of the course template td3/configuration-comparison-en.csv,
    # then coverage (asked on every line by the statement, absent from the template).
    return dict(configuration=config, panel=" | ".join(panel or sorted(models)),
                threshold="2 of 3" if len(panel) == 3 else NA,
                case_ids=f"{cases[0]}-{cases[-1]}",
                nature=" + ".join(sorted(origins)), questions_submitted=len(references),
                correct=outcomes["correct"], incorrect=outcomes["incorrect"],
                abstentions=outcomes["abstentions"], access_failures=failures, attempts=len(attempts),
                known_usage_attempts=usage, costed_attempts=costed,
                input_tokens=tokens_in, output_tokens=tokens_out, elapsed_seconds=elapsed,
                actual_spend_usd_ex_tax=displayed(actual if actual_complete else None),
                actual_spend_evidence=" | ".join(sorted(evidence)),
                api_equivalent_usd_ex_tax=displayed(subtotal if estimated_complete else None),
                known_subtotal_usd_ex_tax=displayed(None if estimated_complete else subtotal),
                api_equivalent_per_question_usd_ex_tax=displayed(
                    subtotal / len(references) if estimated_complete else None),
                price_date=" | ".join(dates) or NA,
                price_source=" | ".join(sources) or NA, trace_file=" | ".join(files),
                limitations=limitations,
                coverage=f"{costed}/{usage} ({costed / usage:.1%})" if usage else NA)


def wilson(errors, n):
    p, z = errors / n, 1.96
    denominator = 1 + z*z/n
    centre = (p + z*z/(2*n)) / denominator
    half = z * sqrt(p*(1-p)/n + z*z/(4*n*n)) / denominator
    return max(0, centre - half), min(1, centre + half)


def economics(tables, n):
    rows = []
    for label, table in tables:
        for r in table:
            calls = r["api_equivalent_per_question_usd_ex_tax"]
            errors = D(r["incorrect"]) / n * ERROR_COST
            abstain = D(r["abstentions"]) / n * ABSTENTION_COST
            rows.append(dict(scenario=label, configuration=r["configuration"],
                             wrong=f'{r["incorrect"]} of {n}', no_answer=f'{r["abstentions"]} of {n}',
                             api_calls_usd_per_question=calls, errors_usd_per_question=displayed(errors),
                             abstentions_usd_per_question=displayed(abstain), total_usd_per_question=
                             NA if calls == NA else displayed(D(calls) + errors + abstain)))
    save("decision-calculations.csv", rows)
    baseline = {r["configuration"]: r for r in tables[0][1]}
    small, large = baseline["20b solo"], baseline["120b solo"]
    small_calls, large_calls = (D(r["api_equivalent_per_question_usd_ex_tax"]) for r in (small, large))
    large_total = (large_calls + D(large["incorrect"])/n * ERROR_COST
                   + D(large["abstentions"])/n * ABSTENTION_COST)
    tipping = (large_total - small_calls - D(small["abstentions"])/n*ABSTENTION_COST) / ERROR_COST
    low, high = wilson(small["incorrect"], n)
    stress_errors = D(str(high)) * ERROR_COST
    print(f"Error cost {ERROR_COST} USD, abstention cost {ABSTENTION_COST} USD")
    print(f"20b tipping error frequency {tipping:.8%}; Wilson 95% [{low:.8%}, {high:.8%}]")
    print(f"20b stress error cost {stress_errors:.10f}, stress total {small_calls+stress_errors:.10f}; "
          f"120b point total {large_total:.10f} USD/question")


def main():
    cells = defaultdict(list)
    references, families = reference_values(REFERENCE), question_families()
    if set(references) != set(families) or len(references) != 20:
        raise ValueError("Expected the same twenty questions in the reference and family map")
    for file in (BASE, DAY_FILE):
        for row in read_csv(ROOT / file):
            expected = "real" if file == BASE else "replay"
            if row["nature"] != expected or (file == BASE and row["in_base_batch"] != "yes"):
                raise ValueError(f"Unexpected origin in {file}: {row['cell_id']}")
            row["locator"] = f'{file}#{row["case_id"]} {row.get("run_id", "replay")} {row["date_utc"]}'
            cells[row["model_requested"], row["case_id"]].append(row)
    if set(cells) != {(m, c) for m in (SMALL, LARGE, DAY, NORTH, DOTS, QWEN) for c in references}:
        raise ValueError("Missing or unexpected cells")
    runs_by_model = defaultdict(set)
    for key, traces in cells.items():
        model, _ = key
        runs_by_model[model].update(r.get("run_id") for r in traces)
        dates = [r["date_utc"] for r in traces]
        if dates != sorted(dates) or any(r["http_status"] != "429" for r in traces[:-1]):
            raise ValueError(f"Expected chronological attempts and only 429 retries: {key}")
    if any(len(runs) != 1 for runs in runs_by_model.values()):
        raise ValueError("Expected one run per model across the full batch")
    for case, family in families.items():
        for model in ROUTES[family]:
            if proposal_from_row(cells[model, case][-1]).value != references[case]:
                raise ValueError(f"TD2 eligibility conflict on {model}, {case}")
    prices = {(r["provider"], r["model_id"]): r for r in read_csv(HERE / "day-prices.csv")}
    tables = []
    for label, outage, filename in (("baseline", False, "configuration-comparison.csv"),
                                    ("HTTP 404", True, "modified-case-table.csv")):
        totals, details = replay(cells, references, families, reference_rows(REFERENCE), prices, outage)
        template = (HERE / "configuration-comparison-en.csv").read_text(encoding="utf-8").splitlines()[0]
        if list(totals[0]) != template.split(",") + ["coverage"]:
            raise ValueError("Columns differ from the template configuration-comparison-en.csv")
        save(filename, totals)
        save(f"{Path(filename).stem}-cases.csv", details)
        print(f"{filename}: {len(totals)} configurations, {len(details)} question decisions")
        tables.append((label, totals))
    economics(tables, len(references))


if __name__ == "__main__":
    main()
