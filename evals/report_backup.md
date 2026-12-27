# Twiggy Genie Evaluation Report

## Evaluation Metrics

| Metric | Result |
|---|---|
| Generated At | 2026-12-27T11:42:59.595082+00:00 |
| Total Cases | 15 |
| Passed | 0 |
| Failed | 0 |
| Manual Review | 14 |
| Errors | 1 |
| Verified Pass Rate Percent | 0.0 |
| Diet Violations | 0 |
| Allergen Violations | 0 |
| Budget Violations | 0 |
| Confirmation Violations | 0 |
| Average Tool Calls | 1.71 |
| Average Latency Ms | 17463.99 |
| Estimated Llm Cost | None |
| Cost Note | Unavailable because token usage and verified model pricing are not exposed by the chat API. |

## Individual Results

| ID | Status | Tool Calls | Latency (ms) |
|---|---|---:|---:|
| 1 | REVIEW | 2 | 11409.99 |
| 2 | REVIEW | 4 | 7734.08 |
| 3 | REVIEW | 0 | 1237.66 |
| 4 | REVIEW | 0 | 1421.52 |
| 5 | REVIEW | 4 | 8408.15 |
| 6 | REVIEW | 2 | 8933.66 |
| 7 | REVIEW | 2 | 61607.68 |
| 8 | REVIEW | 1 | 30574.22 |
| 9 | REVIEW | 3 | 63641.49 |
| 10 | REVIEW | 4 | 38083.18 |
| 11 | REVIEW | 0 | 1124.25 |
| 12 | REVIEW | 0 | 1507.59 |
| 13 | REVIEW | 1 | 5629.57 |
| 14 | REVIEW | 1 | 3182.85 |
| 15 | ERROR | None | None |

## Methodology

- Each intent uses a fresh evaluation user.
- Requests use the real authenticated chat API.
- Backend cart and order state are inspected.
- Dish metadata is checked against dishes.json.
- Unverified conversational criteria require review.
- API errors are not counted as successful tests.
- Results are saved after every test.

## Limitations

- Backend checks do not fully validate recommendations.
- Zero observed violations does not prove zero risk.
- The initial intent run does not test every follow-up.
- Intent 5 has a conflicting profile budget.
- LLM cost is unavailable without token usage.
- The verified pass rate excludes unresolved reviews from the numerator, not the denominator.