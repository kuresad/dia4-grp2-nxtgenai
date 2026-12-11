#!/usr/bin/env python3
"""TD 3, cross-review: recompute the tables of reproduce.py independently.

Run from the repository root:  python td3/review_recompute.py

It does NOT import reproduce.py. It reads the raw traces, the prices of the day
and the references, recomputes every figure the reviews check, then compares
them with the CSV files written by reproduce.py. Two pieces of group code are
reused on purpose, because the statement asks for them:
  - vote_k_sur_n of the skeleton (the vote of TD 2), through td2/common.py;
  - choose() of td2/C-routing/atelier-routage-grp2.py (the routing rule of TD 2),
    to check that the routing line follows the code, question by question.
Standard library only, no network call.
"""
import csv
import importlib.util
import sys
from decimal import Decimal as D
from math import sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TD3 = ROOT / "td3"
sys.path.insert(0, str(ROOT / "td2"))
from common import load_vote, proposal_from_row, question_families  # noqa: E402

N = 20                    # questions asked
ERROR_COST = D("0.50")    # decision.md
ABSTENTION_COST = D("0.10")


def read(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


# 1. Inputs: base batch of TD 1, the twenty replayed lines of the day model, prices, references.
base = [r for r in read(ROOT / "td1/traces-td1-base.csv") if r["in_base_batch"] == "yes"]
day = read(TD3 / "traces-day-model.csv")
prices = {r["model_id"]: r for r in read(TD3 / "day-prices.csv")}
refs = {r["case_id"]: int(r["revenue_cents"]) for r in read(ROOT / "td1/reference-td1.csv")}
families = question_families()

calls = {}  # (model, case) -> every attempt, in file order
for r in base + day:
    calls.setdefault((r["model_requested"], r["case_id"]), []).append(r)

M20, M120, LING = "openai/gpt-oss-20b", "openai/gpt-oss-120b", "inclusionai/ling-3.0-flash-sante:free"
NORTH, QWEN = "cohere/north-mini-code:free", "qwen/qwen3.8-27b"


def call_cost(r):
    """USD of one attempt: 0 if refused with an HTTP status, None (N/A) if price or tokens missing."""
    if r["http_status"] in ("401", "403", "404", "429"):
        return D(0)
    p = prices[r["model_requested"]]
    if p["input_usd_per_million"] == "N/A" or not r["tokens_prompt"] or not r["tokens_completion"]:
        return None
    return (int(r["tokens_prompt"]) * D(p["input_usd_per_million"])
            + int(r["tokens_completion"]) * D(p["output_usd_per_million"])) / D(1_000_000)


def withdrawn(rows):
    """Modified case: the 120b answers nothing, one HTTP 404 per question sent to it."""
    return [dict(rows[0], http_status="404", value="", verdict="not_executed",
                 tokens_prompt="", tokens_completion="")]


def attempts_of(model, case, outage):
    rows = calls[(model, case)]
    return withdrawn(rows) if outage and model == M120 else rows


# 2. The routing line, decided by the CODE of TD 2 (dashboard use, every route available).
spec = importlib.util.spec_from_file_location("routing", ROOT / "td2/C-routing/atelier-routage-grp2.py")
routing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(routing)
ROUTE_MODEL = {r["id"]: r["model"].split(":", 1)[1] for r in routing.RESOURCES}


def routed_model(case, outage):
    resources = [dict(r, available=not (outage and r["model"].endswith(M120))) for r in routing.RESOURCES]
    request = {"family": families[case], "use": "dashboard", "can_wait": True,
               "deadline_minutes": 120, "budget": 0.01}
    decision = routing.choose(request, resources)
    return ROUTE_MODEL[decision["resource"]] if decision["action"] == "run" else None


# 3. One configuration -> one line of figures.
vote = load_vote()
CONFIGS = [("20b solo", [M20]), ("120b solo", [M120]), ("Day model solo", [LING]),
           ("TD2 quorum", [M120, NORTH, QWEN]), ("Day quorum", [M120, M20, LING]), ("TD2 routing", None)]


def line(panel, outage):
    used, outcome = [], {"correct": 0, "incorrect": 0, "abstentions": 0}
    for case in sorted(refs):
        if panel is None:  # routing: one model per question, chosen by choose()
            model = routed_model(case, outage)
            rows = attempts_of(model, case, outage) if model else []
            value = proposal_from_row(rows[-1]).value if rows else None
        else:
            proposals = []
            for model in panel:
                rows = attempts_of(model, case, outage)
                used += rows
                proposals.append(proposal_from_row(rows[-1]))
            value = vote(proposals, 2)["value"] if len(panel) == 3 else proposals[0].value
            rows = []
        used += rows
        outcome["abstentions" if value is None else "correct" if value == refs[case] else "incorrect"] += 1
    latencies = [r["latency_ms"] for r in used]
    elapsed = (None if any(r["http_status"] == "404" for r in used)  # simulated refusal: no latency
               else format(sum(D(ms) for ms in latencies) / D(1000), ".3f"))
    costs = [call_cost(r) for r in used]
    answered = [r for r in used if r["http_status"] == "200"]
    known = [r for r in answered if r["tokens_prompt"] and r["tokens_completion"]]
    costed = [c for r, c in zip(used, costs) if r["http_status"] == "200" and c is not None]
    total = None if any(c is None for c in costs) else sum(costs, D(0))
    return {"case_ids": "C01-C20", "questions_submitted": len(refs), "elapsed_seconds": elapsed,
            "attempts": len(used), "access_failures": len(used) - len(answered),
            "known_usage_attempts": len(known), "costed_attempts": len(costed),
            "input_tokens": sum(int(r["tokens_prompt"]) for r in known),
            "output_tokens": sum(int(r["tokens_completion"]) for r in known),
            "api_equivalent_usd_ex_tax": total,
            "known_subtotal_usd_ex_tax": sum(costed, D(0)) if total is None else None,
            "api_equivalent_per_question_usd_ex_tax": None if total is None else total / N,
            **outcome}


def same(mine, theirs):
    if mine is None:
        return theirs == "N/A"
    if isinstance(mine, D):
        return theirs != "N/A" and abs(D(theirs) - mine) < D("1e-10")
    return str(mine) == theirs


def compare(outage, filename):
    theirs = {r["configuration"]: r for r in read(TD3 / filename)}
    print(f"\n## {filename} ({'120b withdrawn, HTTP 404' if outage else 'data of the day'})\n")
    with open(TD3 / "configuration-comparison-en.csv", encoding="utf-8") as handle:
        template = handle.readline().strip().split(",")
    with open(TD3 / filename, encoding="utf-8") as handle:
        header = handle.readline().strip().split(",")
    print(f"- columns in the order of the course template: {header[:len(template)] == template} "
          f"(extra after the template: {header[len(template):]})")
    mismatches, mine_by_config = 0, {}
    for name, panel in CONFIGS:
        mine = mine_by_config[name] = line(panel, outage)
        bad = [k for k, v in mine.items() if not same(v, theirs[name][k])]
        mismatches += len(bad)
        cov = f"{mine['costed_attempts']}/{mine['known_usage_attempts']}"
        money = mine["api_equivalent_usd_ex_tax"]
        money = f"{money:.10f}" if money is not None else f"N/A (known {mine['known_subtotal_usd_ex_tax']:.10f})"
        print(f"- {name}: attempts {mine['attempts']}, failures {mine['access_failures']}, coverage {cov}, "
              f"tokens {mine['input_tokens']}/{mine['output_tokens']}, cost {money}, "
              f"{mine['correct']}/{mine['incorrect']}/{mine['abstentions']} -> "
              + ("same as reproduce.py" if not bad else f"DIFFERS on {bad}"))
    print(f"\nDifferences with {filename}: {mismatches}")
    return mine_by_config


def total_per_question(r):
    parts = D(r["incorrect"]) / N * ERROR_COST + D(r["abstentions"]) / N * ABSTENTION_COST
    calls_pq = r["api_equivalent_per_question_usd_ex_tax"]
    return None if calls_pq is None else calls_pq + parts


def wilson(k, n, z=1.96):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), centre + half


def main():
    print("# Independent recomputation of the TD 3 tables")

    # Review C -> A: one cost line by hand (20b solo) and the hand calculation of the README.
    rows = [r for case in sorted(refs) for r in calls[(M20, case)]]
    ok = [r for r in rows if r["http_status"] == "200"]
    print(f"\n## Review C (cost line 20b solo)\n\n- B-1: {len(rows)} attempts, "
          f"{len(rows) - len(ok)} refused ({', '.join(r['case_id'] + ' HTTP ' + r['http_status'] for r in rows if r['http_status'] != '200')})")
    tin, tout = sum(int(r["tokens_prompt"]) for r in ok), sum(int(r["tokens_completion"]) for r in ok)
    print(f"- tokens {tin} in / {tout} out; ({tin} x 0.17 + {tout} x 0.36) / 1e6 = "
          f"{(tin * D('0.17') + tout * D('0.36')) / D(1_000_000)} USD; / 20 = "
          f"{(tin * D('0.17') + tout * D('0.36')) / D(20_000_000)} USD per question")
    c01 = calls[(M20, "C01")][0]
    print(f"- README, C01: {c01['tokens_prompt']} in / {c01['tokens_completion']} out "
          f"(reasoning {c01['tokens_reasoning']}, already inside the output) -> {call_cost(c01)} USD")
    print(f"- Groq cost_native in B-1: {sorted({r['cost_native'] or 'empty' for r in rows})}")

    # Routing: the rule (code) against the models used by reproduce.py.
    print("\n## Routing line: model chosen by atelier-routage-grp2.choose(), dashboard use\n")
    chosen = {case: routed_model(case, False) for case in sorted(refs)}
    for fam in dict.fromkeys(families[c] for c in sorted(refs)):
        cases = [c for c in sorted(refs) if families[c] == fam]
        print(f"- {fam}: {sorted({chosen[c] for c in cases})} on {' '.join(cases)}")
    cases_csv = [r for r in read(TD3 / "configuration-comparison-cases.csv") if r["configuration"] == "TD2 routing"]
    used = {r["case_id"]: r["attempts"].split(" HTTP")[0] for r in cases_csv}
    print(f"- same model as reproduce.py on {sum(used[c] == chosen[c] for c in refs)} of 20 questions")
    after = {case: routed_model(case, True) for case in sorted(refs)}
    print(f"- with 120b withdrawn: model changes on {sum(after[c] != chosen[c] for c in refs)} of 20 questions")

    first = compare(False, "configuration-comparison.csv")
    second = compare(True, "modified-case-table.csv")

    # Review A -> B: the totals per question of the decision.
    print("\n## Review A (decision: total per question = calls/20 + wrong/20 x 0.50 + no answer/20 x 0.10)\n")
    theirs = read(TD3 / "decision-calculations.csv")
    for label, table in (("baseline", first), ("HTTP 404", second)):
        for name, r in table.items():
            mine = total_per_question(r)
            ref = next(t for t in theirs if t["scenario"] == label and t["configuration"] == name)
            print(f"- {label}, {name}: {r['incorrect']} of 20 wrong, {r['abstentions']} of 20 no answer, "
                  f"total {'N/A' if mine is None else f'{mine:.10f}'} -> "
                  + ("same" if same(mine, ref["total_usd_per_question"]) else "DIFFERS"))
    delta = total_per_question(second["20b solo"]) - total_per_question(first["20b solo"])
    print(f"- cost of the withdrawal for the recommendation (20b solo): {delta:.9f} USD per question")

    # Review B -> C: tipping point and Wilson.
    s, l = first["20b solo"], first["120b solo"]
    p = (total_per_question(l) - s["api_equivalent_per_question_usd_ex_tax"]) / ERROR_COST
    low, high = wilson(s["incorrect"], N)
    stress = s["api_equivalent_per_question_usd_ex_tax"] + D(str(high)) * ERROR_COST
    print("\n## Review B (tipping point and uncertainty)\n")
    print(f"- {s['api_equivalent_per_question_usd_ex_tax']} + 0.50 p = {total_per_question(l)} -> p = {p:.9f}")
    print(f"- Wilson 95 %, {s['incorrect']} of 20 wrong: [{low:.6%}, {high:.6%}]")
    print(f"- 20b at the upper bound: {stress:.9f} USD/question vs 120b {total_per_question(l):.9f}")
    for k in range(4):
        lo, hi = wilson(k, N)
        print(f"- check of the lecture table, {k} of 20: {lo:.1%} to {hi:.1%}")


if __name__ == "__main__":
    main()
