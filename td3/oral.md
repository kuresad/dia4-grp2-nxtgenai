# Oral practice — TD3

The oral is a 5–7 minute discussion in English, with no AI assistant and no messaging. It covers the three
lectures and the three lab sessions (TD 1, TD 2, TD 3), and the instructor gives each question to one named
member. Four subjects: the purpose of the project, the results actually observed, who did what and what was
checked, and how we monitor in production. Every member should be able to explain any figure of the table.

**Opening (about 30 seconds).** “We replayed our base model calls and the day model traces on twenty revenue questions. We compared accuracy, access failures and costs, and repeated the comparison after the 120B model was withdrawn. For an internal dashboard, our measured results support a limited 20B pilot with deterministic checks.”

## 1. Purpose of the project

| Likely question | Suggested answer |
|---|---|
| What is the project about? | “Text-to-SQL on a shop database: a model writes a read-only SQL query for a revenue question, and we check the value against a reference. Over the three sessions we measured five models (TD 1), combined them by vote and routing (TD 2), then put a cost on each configuration and chose one for a named use case (TD 3).” |
| Why not just take the most powerful model? | “Because the decision depends on what an error costs. For an internal dashboard we set $0.50 per error and $0.10 per abstention; for a figure shown to a customer or an amount paid, a quorum or a deterministic check is required.” |

## 2. Results actually observed

| Likely question | Suggested answer |
|---|---|
| TD 1: what did the five models score? | “On the base batch, 20 questions each: gpt-oss-20b 20/20, gpt-oss-120b 18/20, qwen3.8-27b 16/20, dots-3-note 14/20, north-mini-code 10/20. Nearly all failures are on customer-age filters. This is one batch of twenty, not a general error rate or a ranking.” |
| TD 1: are the results stable? | “No. Same prompt, temperature 0, and the 20B got 18/20 in run FULL-1, with errors on C02 and C11. Qwen ranges from 13 to 16 out of 20 over its five runs. That is why we keep one designated run per model and label the repetitions.” |
| TD 2: what does the 2-of-3 quorum give? | “On the base batch, 16 consensus answers, 0 wrong, 4 abstentions. An abstention is not a detected error: it only means no value reached k = 2 votes. And k is the threshold, not the number of votes obtained.” |
| TD 2: did a quorum ever agree on a wrong value? | “Yes. Our systematic scan found that the fixed panel returns 0 on C09 in 12 of the 40 combinations of one run per member. In FULL-1, gpt-oss-20b and north-mini-code both returned 0 on C02, with two different SQL mistakes that both select an empty set.” |
| TD 2: what is your routing rule? | “A model is eligible on a question family only if it was right on every base-batch question of that family. The cheapest eligible included route goes first: north-mini-code for period and product lists, gpt-oss-20b for age and combinations. The check depends on the use. A model that failed a family is never a fallback.” |
| Why did you use the base trace? | “It has one designated run per model. The six retries belong to those runs. Other runs are separate observations. For example, 20B was right on all twenty base questions and missed two in FULL-1.” |
| Why can actual spend be zero while API-equivalent cost is positive? | “The calls used included capacity on Groq Free. API equivalent applies the dated Developer prices to the tokens of the same model. Ling has no documented paid route for the exact model, so its API-equivalent cost is unavailable.” |
| Show the numbers for one call. | “For C01, 20B used 638 input and 144 output tokens. At 17 and 36 cents per million tokens, the equivalent is $0.00016030. The README links to both inputs.” |
| What does 40 out of 60 mean for the day quorum? | “Forty successful attempts had usable dated prices. The twenty Ling responses had token counters and no documented equivalent price. The retry adds one attempt but no known usage.” |
| Where did consensus fail? | “On C19, 120B and Ling both voted for zero. 20B and the reference give 1,990 cents. A read-only count and positive-amount check finds one matching order line, so zero cannot be published.” |
| What changes when the 120B route returns 404? | “Every 120B request counts as one refused attempt at zero cost and without tokens. Both panels still need two votes. The TD2 panel goes from sixteen to ten right answers. The day panel goes from nineteen right and one wrong to eighteen right and two abstentions. The dashboard routing never reached its 120B fallback.” |
| Why choose one model for the dashboard? | “Our 20B run had twenty right answers with an API-equivalent total of $0.000211933 per question. We limit it to internal use, apply SQL checks, and review a sample of positive answers because the checks can miss some errors.” |
| Does zero observed error mean zero production risk? | “No. We write 0 to 16.1 %, not ‘no error’: the 95% Wilson upper endpoint is 16.11%. It exceeds the 10.04% break-even rate with 120B held at its observed point. Under that stress test, 20B costs about $0.080777 per question versus $0.050395 for 120B, so the choice flips. The small, related test questions also limit how far we can generalize.” |

## 3. Who did what, and what was checked

| Pair | Members | TD 3 step | Review file |
|---|---|---|---|
| A — calls and costs | Jason ZOH, Yohan ALLOUCHE | configuration table, prices of the day, hand calculation | [review-A.md](review-A.md): recomputed B's decision |
| B — outcomes and decision | Florent SEYDOUX, Paul CHARMOILLE, Roy WEHBE | right / wrong / no answer, use case, decision, slides | [review-B.md](review-B.md): recomputed C's tipping point and Wilson |
| C — tipping point and limits | Thomas ANQUETIN, Kuresa RAMEN, Enzo SIERRA-GUISSET | tipping point, interval, limits, slide 3 evidence | [review-C.md](review-C.md): recomputed A's 20b cost line, followed three slide links |

| Likely question | Suggested answer |
|---|---|
| Who checked what? | Each member names the step of their pair, opens one piece of primary evidence (a trace line, a price line, a review file) and gives one verification with its result. Example: “`python td3/review_recompute.py` recomputes both tables from the raw traces without the main script and finds 0 differences; it also checks that the routing line matches `choose()` of our TD 2 code on 20 of 20 questions.” |
| What did the reviews find and fix? | “The README command could not run while the files sat in `td3/td3/`; the table did not follow the course template; pair B's working note cited a script missing from the repository. All three are fixed, with the commits before and after the review recorded in the review files. The proof of the Groq free plan is still weak and is written as a limitation.” |

## 4. Monitoring in production, where no reference exists

| Likely question | Suggested answer |
|---|---|
| How would you monitor without ground truth on every query? | “Every week, draw questions at random from the real traffic, not questions chosen by the team, and have each drawn answer verified by an exact query or by a person. Count the wrong answers separately for each model version: a new version starts again from zero. Report the measured error rate with its 95% interval, and switch back to the quorum or the reference check if the upper bound passes our 10% break-even rate.” |
| What do you log on every call? | “At one point, for every call: model and version, HTTP status, tokens, latency, the value, the result of the checks (non-empty population, upper bound) and whether the answer was published, abstained or sent to an analyst. Access failures, abstentions and failed checks are counted by question family.” |

Have the [six-row comparison](configuration-comparison.csv), [case evidence](configuration-comparison-cases.csv), [outage replay](modified-case-table.csv), [slide evidence](slide3-sources.md), the [TD 1 traces](../td1/traces-td1-base.csv) and the [TD 2 vote](../td2/A-quorum/results/vote-base.md) open. Practise navigating directly to C19, the price rows and the review evidence.
