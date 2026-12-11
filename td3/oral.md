# Oral practice — TD3

**Opening (about 30 seconds).** “We replayed our base model calls and the day model traces on twenty revenue questions. We compared accuracy, access failures and costs, and repeated the comparison after the 120B model was withdrawn. For an internal dashboard, our measured results support a limited 20B pilot with deterministic checks.”

| Likely question | Suggested answer |
|---|---|
| Why did you use the base trace? | “It has one designated run per model. The six retries belong to those runs. Other runs are separate observations. For example, 20B was right on all twenty base questions and missed two in FULL-1.” |
| Why can actual spend be zero while API-equivalent cost is positive? | “The calls used included capacity on Groq Free. API equivalent applies the dated Developer prices to the tokens of the same model. Ling has no documented paid route for the exact model, so its API-equivalent cost is unavailable.” |
| Show the numbers for one call. | “For C01, 20B used 638 input and 144 output tokens. At 17 and 36 cents per million tokens, the equivalent is $0.00016030. The README links to both inputs.” |
| What does 40 out of 60 mean for the day quorum? | “Forty successful attempts had usable dated prices. The twenty Ling responses had token counters and no documented equivalent price. The retry adds one attempt but no known usage.” |
| Where did consensus fail? | “On C19, 120B and Ling both voted for zero. 20B and the reference give 1,990 cents. A read-only count and positive-amount check finds one matching order line, so zero cannot be published.” |
| What changes when the 120B route returns 404? | “Every 120B request counts as one refused attempt at zero cost and without tokens. Both panels still need two votes. The TD2 panel goes from sixteen to ten right answers. The day panel goes from nineteen right and one wrong to eighteen right and two abstentions. The dashboard routing never reached its 120B fallback.” |
| Why choose one model for the dashboard? | “Our 20B run had twenty right answers with an API-equivalent total of $0.000211933 per question. We limit it to internal use, apply SQL checks, and review a sample of positive answers because the checks can miss some errors.” |
| Does zero observed error mean zero production risk? | “The 95% Wilson upper endpoint is 16.11%. It exceeds the 10.04% break-even rate with 120B held at its observed point. Under that stress test, 20B costs about $0.080777 per question versus $0.050395 for 120B. The small, related test questions also limit how far we can generalize.” |
| How would you monitor without ground truth on every query? | “Track access failures, abstentions, token spend and failed checks by query family. Compare a sample against independently written SQL on the same snapshot. Route rejected checks to an analyst and log whether the result was corrected.” |
| Who checked what? | Each member should name a task they actually did, open the primary evidence, and describe one verification with its results. Fill the three review files after the reviews. |

Have the [six-row comparison](configuration-comparison.csv), [case evidence](configuration-comparison-cases.csv), [outage replay](modified-case-table.csv) and [slide evidence](slide3-sources.md) open. Practise navigating directly to C19, the price rows and the review evidence.
