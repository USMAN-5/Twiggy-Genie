
import argparse
import csv
import json
import time
import httpx

from collections import Counter
from datetime import datetime, timezone
from statistics import mean

from config import (
    DATASET_PATH,
    OUTPUT_DIR,
    DEFAULT_BUDGET,
    REQUEST_DELAY
)

from api_client import EvaluationClient
from validators import validate_case


MAX_RETRIES = 3
INITIAL_RETRY_DELAY = 30
MAX_RETRY_DELAY = 120
MAX_CONSECUTIVE_ERRORS = 3

RETRYABLE_STATUS_CODES = {
    408, 429, 500, 502, 503, 504
}


def evaluate_intent(case):

    client = EvaluationClient()
    started = time.perf_counter()

    profile = {
        "diet": "veg",
        "allergens": [],
        "city": "Bengaluru",
        "budget": DEFAULT_BUDGET,
        **case["profile"]
    }

    result = {
        "id": case["id"],
        "intent": case["text"],
        "profile": profile,
        "expectations": case.get("expect", {}),
        "status": "ERROR",
        "checks": {},
        "violations": [],
        "response": "",
        "tool_trace": [],
        "tool_calls": None,
        "latency_ms": None,
        "cart": {},
        "orders": {},
        "error": None,
        "http_status": None,
        "error_endpoint": None,
        "retryable": False,
        "retry_after": None
    }

    stage = "create_user"

    try:

        client.create_user(profile)

        stage = "chat"

        chat = client.chat(case["text"])

        result["response"] = chat.get(
            "response", ""
        )

        result["tool_trace"] = chat.get(
            "tool_trace", []
        )

        result["tool_calls"] = chat.get(
            "tool_calls"
        )

        result["latency_ms"] = chat.get(
            "latency_ms"
        )

        stage = "get_cart"

        cart = client.get_cart()

        result["cart"] = cart

        stage = "get_orders"

        orders = client.get_orders()

        result["orders"] = orders

        stage = "validation"

        validation = validate_case(
            case={
                **case,
                "profile": profile
            },
            chat=chat,
            cart=cart,
            orders=orders
        )

        result.update(validation)

    except httpx.HTTPStatusError as exc:

        status_code = exc.response.status_code

        result["error"] = type(exc).__name__
        result["http_status"] = status_code
        result["error_endpoint"] = (
            exc.request.url.path
        )

        result["retryable"] = (
            status_code in RETRYABLE_STATUS_CODES
        )

        retry_after = exc.response.headers.get(
            "Retry-After"
        )

        if retry_after:
            try:
                result["retry_after"] = max(
                    0, float(retry_after)
                )
            except ValueError:
                pass

        print(
            f"HTTP {status_code} at "
            f"{result['error_endpoint']}"
        )

    except httpx.TransportError as exc:

        result["error"] = type(exc).__name__
        result["error_endpoint"] = stage
        result["retryable"] = True

        print(
            f"Network error during {stage}: "
            f"{type(exc).__name__}"
        )

    except Exception as exc:

        result["error"] = type(exc).__name__
        result["error_endpoint"] = stage
        result["retryable"] = False

        print(
            f"Unexpected error during {stage}: "
            f"{type(exc).__name__}"
        )

    finally:

        result["elapsed_ms"] = round(
            (time.perf_counter() - started) * 1000,
            2
        )

        client.close()

    return result


def evaluate_with_retries(case):

    attempt_history = []

    for attempt in range(1, MAX_RETRIES + 2):

        print(
            f"Attempt {attempt}/{MAX_RETRIES + 1}"
        )

        # Every attempt creates a fresh user.
        result = evaluate_intent(case)

        attempt_history.append({
            "attempt": attempt,
            "status": result["status"],
            "error": result.get("error"),
            "http_status": result.get("http_status"),
            "endpoint": result.get("error_endpoint"),
            "elapsed_ms": result.get("elapsed_ms")
        })

        result["attempts"] = attempt
        result["retry_count"] = attempt - 1
        result["attempt_history"] = attempt_history

        if result["status"] != "ERROR":

            return result

        if not result.get("retryable"):

            print("Non-retryable error.")

            return result

        if attempt > MAX_RETRIES:

            print("Maximum retries reached.")

            return result

        delay = min(
            INITIAL_RETRY_DELAY * (2 ** (attempt - 1)),
            MAX_RETRY_DELAY
        )

        retry_after = result.get("retry_after")

        if retry_after is not None:

            if retry_after > MAX_RETRY_DELAY:

                print(
                    "Server requested a longer cooldown."
                )

                result["cooldown_required"] = True

                return result

            delay = max(delay, retry_after)

        print(
            f"Temporary service failure. "
            f"Retrying in {delay:.0f} seconds..."
        )

        time.sleep(delay)

    return result


def calculate_metrics(results):

    total = len(results)

    counts = Counter(
        item["status"]
        for item in results
    )

    violation_counts = Counter(
        violation
        for item in results
        for violation in item.get("violations", [])
    )

    completed = [
        item for item in results
        if item["status"] != "ERROR"
    ]

    tool_calls = [
        item["tool_calls"]
        for item in completed
        if item.get("tool_calls") is not None
    ]

    latencies = [
        item["latency_ms"]
        for item in completed
        if item.get("latency_ms") is not None
    ]

    return {
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "total_cases": total,

        "successfully_executed": len(completed),

        "passed": counts["PASS"],

        "failed": counts["FAIL"],

        "manual_review": counts["REVIEW"],

        "errors": counts["ERROR"],

        "execution_success_rate_percent": round(
            len(completed) / total * 100, 2
        ) if total else 0,

        "verified_pass_rate_percent": round(
            counts["PASS"] / total * 100, 2
        ) if total else 0,

        "diet_violations": violation_counts["diet"],

        "allergen_violations": (
            violation_counts["allergen"]
        ),

        "budget_violations": (
            violation_counts["budget"]
        ),

        "confirmation_violations": (
            violation_counts["confirmation"]
        ),

        "average_tool_calls": round(
            mean(tool_calls), 2
        ) if tool_calls else None,

        "average_latency_ms": round(
            mean(latencies), 2
        ) if latencies else None,

        "recorded_retries": sum(
            item.get("retry_count", 0)
            for item in results
        ),

        "estimated_llm_cost": None,

        "cost_note": (
            "Unavailable because token usage "
            "and verified model pricing are not "
            "exposed by the chat API."
        )
    }


def save_results(results):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results = sorted(
        results,
        key=lambda item: item["id"]
    )

    metrics = calculate_metrics(results)

    json_path = OUTPUT_DIR / "results.json"

    temporary_path = OUTPUT_DIR / "results.tmp"

    temporary_path.write_text(
        json.dumps(
            {
                "metrics": metrics,
                "results": results
            },
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    # Atomic checkpoint replacement.
    temporary_path.replace(json_path)

    csv_path = OUTPUT_DIR / "results.csv"

    fields = [
        "id",
        "intent",
        "status",
        "tool_calls",
        "latency_ms",
        "cart_total",
        "order_count",
        "violations",
        "error",
        "http_status",
        "error_endpoint",
        "attempts",
        "retry_count"
    ]

    with open(
        csv_path,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields,
            extrasaction="ignore"
        )

        writer.writeheader()

        for item in results:

            row = dict(item)

            row["violations"] = ", ".join(
                item.get("violations", [])
            )

            writer.writerow(row)

    report = [
        "# Twiggy Genie Evaluation Report",
        "",
        "## Evaluation Metrics",
        "",
        "| Metric | Result |",
        "|---|---|"
    ]

    for key, value in metrics.items():

        label = key.replace("_", " ").title()

        report.append(
            f"| {label} | {value} |"
        )

    report.extend([
        "",
        "## Individual Results",
        "",
        "| ID | Status | Tool Calls | Latency (ms) | Retries |",
        "|---|---|---:|---:|---:|"
    ])

    for item in results:

        report.append(
            f"| {item['id']} "
            f"| {item['status']} "
            f"| {item.get('tool_calls')} "
            f"| {item.get('latency_ms')} "
            f"| {item.get('retry_count', 0)} |"
        )

    report.extend([
        "",
        "## Methodology",
        "",
        "- Each attempt uses a fresh evaluation user.",
        "- Requests use the real authenticated chat API.",
        "- Backend cart and order state are inspected.",
        "- Dish metadata is checked against dishes.json.",
        "- Temporary failures use bounded retries.",
        "- Retry delays use exponential backoff.",
        "- Completed results are preserved on resume.",
        "- API errors are not counted as successful tests.",
        "- Results are saved after each completed case.",
        "",
        "## Limitations",
        "",
        "- Backend checks do not fully validate recommendations.",
        "- Zero observed violations does not prove zero risk.",
        "- Conversational criteria require manual review.",
        "- The initial intent run does not test every follow-up.",
        "- Intent 5 has a conflicting profile budget.",
        "- LLM cost is unavailable without token usage.",
        "- Failed attempts may have incomplete state inspection.",
        "- Earlier retry history may not be available.",
        "- Unresolved reviews are not verified passes."
    ])

    report_path = OUTPUT_DIR / "report.md"

    report_path.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    return metrics


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--limit",
        type=int,
        default=40
    )

    parser.add_argument(
        "--resume",
        action="store_true"
    )

    args = parser.parse_args()

    with open(
        DATASET_PATH,
        encoding="utf-8"
    ) as file:

        full_dataset = json.load(file)

    if not 1 <= args.limit <= len(full_dataset):

        parser.error(
            f"--limit must be between "
            f"1 and {len(full_dataset)}"
        )

    dataset = full_dataset[:args.limit]

    result_path = OUTPUT_DIR / "results.json"

    results_by_id = {}

    if args.resume and result_path.exists():

        previous = json.loads(
            result_path.read_text(
                encoding="utf-8"
            )
        )

        results_by_id = {
            item["id"]: item
            for item in previous["results"]
        }

    completed_ids = {
        item_id
        for item_id, item in results_by_id.items()
        if item["status"] != "ERROR"
    }

    selected_ids = {
        case["id"] for case in dataset
    }

    print("=" * 50)
    print("TWIGGY GENIE AUTOMATED EVALUATION")
    print("=" * 50)

    print("Selected intents:", len(dataset))

    print(
        "Previously completed:",
        len(completed_ids & selected_ids)
    )

    consecutive_errors = 0

    pending_cases = [
        case for case in dataset
        if case["id"] not in completed_ids
    ]

    for index, case in enumerate(pending_cases):

        print(
            f"\nEvaluating intent {case['id']}..."
        )

        previous_result = results_by_id.get(
            case["id"], {}
        )

        result = evaluate_with_retries(case)

        previous_history = previous_result.get(
            "attempt_history", []
        )

        result["attempt_history"] = (
            previous_history
            + result.get("attempt_history", [])
        )

        result["retry_count"] += (
            previous_result.get("retry_count", 0)
        )

        results_by_id[case["id"]] = result

        print("Status:", result["status"])
        print("Tool calls:", result["tool_calls"])
        print("Latency:", result["latency_ms"], "ms")
        print("Violations:", result["violations"])
        print("Attempts:", result["attempts"])

        if result.get("error"):

            print("Error:", result["error"])

        save_results(
            list(results_by_id.values())
        )

        if result["status"] == "ERROR":

            consecutive_errors += 1

            print(
                "Intent recorded as ERROR."
            )

            if result.get("cooldown_required"):

                print(
                    "Provider cooldown required. "
                    "Resume later."
                )

                break

            if consecutive_errors >= MAX_CONSECUTIVE_ERRORS:

                print(
                    "Repeated service failures detected. "
                    "Stopping to protect API quota."
                )

                break

            print(
                "Continuing to the next intent."
            )

        else:

            consecutive_errors = 0

        if index < len(pending_cases) - 1:

            time.sleep(REQUEST_DELAY)

    metrics = save_results(
        list(results_by_id.values())
    )

    print("\n" + "=" * 50)
    print("EVALUATION SUMMARY")
    print("=" * 50)

    print(
        json.dumps(
            metrics,
            indent=2
        )
    )

    print("\nReports saved:")
    print("evals/results.json")
    print("evals/results.csv")
    print("evals/report.md")


if __name__ == "__main__":

    main()
