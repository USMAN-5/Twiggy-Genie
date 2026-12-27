import asyncio
import json
import time
import uuid

import httpx

from app.agent.graph import run_agent


BASE_URL = "http://127.0.0.1:8000"


async def main():

    async with httpx.AsyncClient(timeout=30) as http:

        response = await http.post(
            f"{BASE_URL}/api/eval/token",
            json={
                "diet": "veg",
                "allergens": ["peanut"],
                "city": "Bengaluru",
                "budget": 1000
            }
        )

        response.raise_for_status()

        token = response.json()["token"]

        profile_response = await http.get(
            f"{BASE_URL}/api/auth/me",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        profile_response.raise_for_status()

        profile = profile_response.json()

    print("[PASS] Authentication successful")

    conversation_id = str(uuid.uuid4())

    message = (
        "Find South Indian vegetarian food "
        "under 500 rupees in Bengaluru. "
        "I am allergic to peanuts. "
        "Recommend suitable dishes."
    )

    print("\nUser:", message)

    print("\nAI Agent is processing...\n")

    started = time.perf_counter()

    result = await run_agent(
        message=message,
        token=token,
        user_profile=profile,
        conversation_id=conversation_id
    )

    elapsed = round(
        time.perf_counter() - started, 2
    )

    print("\n========== AI RESPONSE ==========\n")

    print(result.get("response"))

    print("\n========== TOOL TRACE ==========\n")

    print(
        json.dumps(
            result.get("tool_trace", []),
            indent=2,
            default=str
        )
    )

    print("\n========== METRICS ==========\n")

    print(
        "Tool calls:",
        result.get("tool_calls", 0)
    )

    print("Latency:", elapsed, "seconds")

    trace = result.get("tool_trace", [])

    assert any(
        item["tool"] == "search_restaurants"
        and item["success"]
        for item in trace
    ), "Restaurant search tool was not successful"

    assert result.get("response"), (
        "AI response is empty"
    )

    print("\n================================")
    print("AI AGENT TEST PASSED")
    print("================================")


if __name__ == "__main__":
    asyncio.run(main())
