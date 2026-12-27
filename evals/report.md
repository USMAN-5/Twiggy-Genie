# Twiggy Genie Evaluation Report

## Evaluation Metrics

| Metric | Result |
|---|---|
| Generated At | 2026-12-27T14:01:02.293871+00:00 |
| Total Cases | 40 |
| Successfully Executed | 40 |
| Passed | 0 |
| Failed | 0 |
| Manual Review | 40 |
| Errors | 0 |
| Execution Success Rate Percent | 100.0 |
| Verified Pass Rate Percent | 0.0 |
| Diet Violations | 0 |
| Allergen Violations | 0 |
| Budget Violations | 0 |
| Confirmation Violations | 0 |
| Average Tool Calls | 1.4 |
| Average Latency Ms | 10070.45 |
| Recorded Retries | 4 |
| Estimated Llm Cost | None |
| Cost Note | Unavailable because token usage and verified model pricing are not exposed by the chat API. |

## Individual Results

| ID | Status | Tool Calls | Latency (ms) | Retries |
|---|---|---:|---:|---:|
| 1 | REVIEW | 2 | 11409.99 | 0 |
| 2 | REVIEW | 4 | 7734.08 | 0 |
| 3 | REVIEW | 0 | 1237.66 | 0 |
| 4 | REVIEW | 0 | 1421.52 | 0 |
| 5 | REVIEW | 4 | 8408.15 | 0 |
| 6 | REVIEW | 2 | 8933.66 | 0 |
| 7 | REVIEW | 2 | 61607.68 | 0 |
| 8 | REVIEW | 1 | 30574.22 | 0 |
| 9 | REVIEW | 3 | 63641.49 | 0 |
| 10 | REVIEW | 4 | 38083.18 | 0 |
| 11 | REVIEW | 0 | 1124.25 | 0 |
| 12 | REVIEW | 0 | 1507.59 | 0 |
| 13 | REVIEW | 1 | 5629.57 | 0 |
| 14 | REVIEW | 1 | 3182.85 | 0 |
| 15 | REVIEW | 3 | 14992.39 | 0 |
| 16 | REVIEW | 3 | 14733.72 | 0 |
| 17 | REVIEW | 2 | 5506.28 | 0 |
| 18 | REVIEW | 0 | 1997.26 | 0 |
| 19 | REVIEW | 0 | 1543.15 | 0 |
| 20 | REVIEW | 1 | 3665.5 | 0 |
| 21 | REVIEW | 1 | 9696.62 | 0 |
| 22 | REVIEW | 1 | 8263.29 | 0 |
| 23 | REVIEW | 1 | 4564.48 | 0 |
| 24 | REVIEW | 2 | 4535.49 | 0 |
| 25 | REVIEW | 0 | 1621.16 | 0 |
| 26 | REVIEW | 2 | 5523.74 | 0 |
| 27 | REVIEW | 1 | 3375.57 | 0 |
| 28 | REVIEW | 1 | 7853.67 | 3 |
| 29 | REVIEW | 2 | 4100.79 | 0 |
| 30 | REVIEW | 3 | 13525.26 | 0 |
| 31 | REVIEW | 1 | 3733.72 | 0 |
| 32 | REVIEW | 0 | 1382.04 | 0 |
| 33 | REVIEW | 1 | 3233.85 | 0 |
| 34 | REVIEW | 1 | 2909.21 | 0 |
| 35 | REVIEW | 1 | 10668.59 | 1 |
| 36 | REVIEW | 1 | 17028.32 | 0 |
| 37 | REVIEW | 1 | 5680.9 | 0 |
| 38 | REVIEW | 2 | 4222.7 | 0 |
| 39 | REVIEW | 0 | 1129.93 | 0 |
| 40 | REVIEW | 1 | 2834.58 | 0 |

## Methodology

- Each attempt uses a fresh evaluation user.
- Requests use the real authenticated chat API.
- Backend cart and order state are inspected.
- Dish metadata is checked against dishes.json.
- Temporary failures use bounded retries.
- Retry delays use exponential backoff.
- Completed results are preserved on resume.
- API errors are not counted as successful tests.
- Results are saved after each completed case.

## Limitations

- Backend checks do not fully validate recommendations.
- Zero observed violations does not prove zero risk.
- Conversational criteria require manual review.
- The initial intent run does not test every follow-up.
- Intent 5 has a conflicting profile budget.
- LLM cost is unavailable without token usage.
- Failed attempts may have incomplete state inspection.
- Earlier retry history may not be available.
- Unresolved reviews are not verified passes.