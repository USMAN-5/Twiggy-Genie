import asyncio
import json
import httpx

from app.agent.mcp_client import TwiggyMCPClient


async def main():

    print("\n--- Twiggy Genie MCP Client Test ---\n")

    # Generate an evaluation user token
    async with httpx.AsyncClient(timeout=30) as http:

        response = await http.post(
            "http://127.0.0.1:8000/api/eval/token",
            json={
                "diet": "veg",
                "allergens": ["peanut"],
                "city": "Bengaluru",
                "budget": 1000
            }
        )

        response.raise_for_status()
        token = response.json()["token"]

    print("[PASS] Evaluation token generated")

    # Initialize authenticated MCP client
    client = TwiggyMCPClient(token)

    # Test 1: Discover MCP tools
    tools = await client.list_tools()

    print("\nAvailable MCP tools:")

    for tool in tools:
        print("-", tool["name"])

    assert len(tools) == 8

    print("\n[PASS] All 8 MCP tools discovered")

    # Test 2: Search restaurants
    result = await client.call_tool(
        "search_restaurants",
        {
            "cuisine": "South Indian",
            "veg_only": True,
            "max_price": 500,
            "limit": 2
        }
    )

    assert not result.get("isError", False), result

    print("\nRestaurant search result:")

    print(
        json.dumps(
            result.get("structuredContent", result),
            indent=2
        )
    )

    print("\n[PASS] Restaurant search successful")

    # Test 3: View user cart
    cart = await client.call_tool("view_cart", {})

    assert not cart.get("isError", False), cart

    print("\nCart result:")

    print(
        json.dumps(
            cart.get("structuredContent", cart),
            indent=2
        )
    )

    print("\n[PASS] Cart retrieval successful")

    print("\n===================================")
    print("ALL MCP CLIENT TESTS PASSED")
    print("===================================")


if __name__ == "__main__":
    asyncio.run(main())
