import json

from api_client import EvaluationClient


def main():

    client = EvaluationClient()

    try:

        profile = {
            "diet": "veg",
            "allergens": ["peanut"],
            "city": "Bengaluru",
            "budget": 1000
        }

        client.create_user(profile)

        print("[PASS] Evaluation user created")

        result = client.chat(
            "Find vegetarian Mysore Masala Dosa "
            "under 400 rupees in Bengaluru."
        )

        assert result.get("conversation_id")
        assert result.get("response")

        print("[PASS] AI chat response received")

        print("\n========== AI RESPONSE ==========")

        print(result["response"])

        print("\n========== TOOL TRACE ==========")

        print(json.dumps(
            result.get("tool_trace", []),
            indent=2,
            ensure_ascii=False
        ))

        cart = client.get_cart()

        print("\n========== CART ==========")

        print(json.dumps(cart, indent=2))

        print("[PASS] Cart retrieved")

        orders = client.get_orders()

        print("\n========== ORDERS ==========")

        print(json.dumps(orders, indent=2))

        print("[PASS] Orders retrieved")

        profile = client.get_profile()

        assert profile.get("diet") == "veg"
        assert "peanut" in profile.get("allergens", [])

        print("[PASS] Profile verified")

        print("\n========== METRICS ==========")

        print(
            "Tool calls:",
            result.get("tool_calls")
        )

        print(
            "Latency (ms):",
            result.get("latency_ms")
        )

        print("\n===================================")
        print("EVALUATION CLIENT TESTS PASSED")
        print("===================================")

    finally:

        client.close()


if __name__ == "__main__":
    main()
