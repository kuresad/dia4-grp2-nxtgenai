# Slide 3 — Figure-by-figure evidence

Run `python td3/reproduce.py` from the repository root. Read the baseline rows in `decision-calculations.csv` and the sensitivity results printed to stdout. All money below is in USD excluding tax.

| Figure on the slide | Value and unit | Evidence and inputs |
|---|---|---|
| Error cost | $0.50 per error | One minute at an assumed $30/hour, [decision assumptions](decision.md). Used by `ERROR_COST` in [reproduce.py](reproduce.py). |
| Abstention cost | $0.10 per abstention | Twelve seconds at an assumed $30/hour, [decision assumptions](decision.md). Used by `ABSTENTION_COST` in [reproduce.py](reproduce.py). |
| Recorded spend | $0 per question | [20b row of the configuration table](configuration-comparison.csv#L2). 21 attempts for C01–C20 in B-1, including the C19 HTTP 429. Groq Free plan used on 21 Oct 2026, [TD1 cost evidence](../td1/five-model-summary-en.csv#L3). |
| API-equivalent total | $0.000211933 per question | [20b baseline decision](decision-calculations.csv#L2). In the [base trace](../td1/traces-td1-base.csv), filter `model_requested=openai/gpt-oss-20b`, `run_id=B-1`, C01–C20. The 20 HTTP 200 rows sum to 12,814 input and 5,723 output tokens. C19 also has a zero-cost HTTP 429. Multiply by $0.17 and $0.36 per million, [Groq Developer price, 2 Dec 2026](day-prices.csv#L3). Total $0.00423866 before dividing by 20. Both outcome penalties are zero. |
| Observed errors | 0 questions | [20b case rows](configuration-comparison-cases.csv#L2), C01–C20, scored against [TD1 references](../td1/reference-td1.csv). |
| Observed abstentions | 0 questions | [Same case rows](configuration-comparison-cases.csv#L2), C01–C20, including the recovered retry at C19. |
| Batch size | 20 questions | C01–C20 in [reference file](../td1/reference-td1.csv). |
| Error tipping point | 10.04% | [Analysis equation](analysis.md#seuil-en-fréquence-derreur-du-20b), computed by the root command from the 20b call cost, 120b point total, and $0.50 per error. |
| Wilson confidence level | 95% | [Wilson calculation](analysis.md#wilson-à-95), z = 1.96 in [reproduce.py](reproduce.py). |
| Wilson interval | 0–16.11% | Same command, 0 wrong answers out of 20 for 20b. Unrounded upper endpoint 16.11301255%. |
| 20b stress total | $0.080777 per question | Same command. Add $0.000211933 API calls and $0.080565063 expected error cost at the Wilson upper bound. Abstentions stay at zero. |
| 120b point total | $0.050395 per question | [120b baseline decision](decision-calculations.csv#L3). The [base trace](../td1/traces-td1-base.csv), `model_requested=openai/gpt-oss-120b`, A-jason-1, C01–C20, gives 12,814 input and 5,182 output tokens. At [$0.33/$0.71 per million, 2 Dec 2026](day-prices.csv#L2), calls cost $0.000395392/question. Add (2/20) × $0.50, for wrong values on C15 and C19. |

| Decision at the upper bound | Choice flips to 120B | Compare the two lines above: $0.080777 (20b stress total) > $0.050395 (120b point total), [analysis](analysis.md#wilson-à-95). |

Cross-check by another pair: three links followed (`day-prices.csv#L3`, `decision-calculations.csv#L3`, `../td1/five-model-summary-en.csv#L3`), each leads to the value shown. Details in [review C](review-C.md#trois-liens-de-la-slide-3-suivis-étape-6).
