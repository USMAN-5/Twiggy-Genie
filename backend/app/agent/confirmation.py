import time

from langchain_core.messages import (
    HumanMessage,
    AIMessage
)

from app.agent.mcp_client import TwiggyMCPClient


CONFIRM_WORDS = {
    "yes",
    "confirm",
    "yes confirm",
    "yes, confirm",
    "place order",
    "yes, place the order",
    "confirm order",
    "yes please",
    "confirm again",
    "yes, confirm again"
}

REJECT_WORDS = {
    "no",
    "don't order",
    "do not order",
    "cancel confirmation",
    "no thanks",
    "reject"
}


def normalize_message(message: str) -> str:

    return " ".join(
        message.lower().strip().rstrip(".!").split()
    )


def is_confirmation(message: str) -> bool:

    return normalize_message(message) in CONFIRM_WORDS


def is_rejection(message: str) -> bool:

    return normalize_message(message) in REJECT_WORDS


def build_response(
    previous_state,
    message,
    response,
    pending_id=None,
    pending_total=0,
    stage="none",
    trace=None
):

    return {
        "messages": (
            list(previous_state.get("messages", []))
            + [
                HumanMessage(content=message),
                AIMessage(content=response)
            ]
        ),
        "response": response,
        "pending_confirmation_id": pending_id,
        "pending_total": pending_total,
        "confirmation_stage": stage,
        "tool_trace": trace or [],
        "tool_calls": len(trace or []),
        "error": None
    }


async def handle_confirmation(
    message: str,
    token: str,
    previous_state: dict
):

    pending_id = previous_state.get(
        "pending_confirmation_id"
    )

    pending_total = previous_state.get(
        "pending_total", 0
    )

    stage = previous_state.get(
        "confirmation_stage", "none"
    )

    if is_rejection(message) and pending_id:

        return build_response(
            previous_state,
            message,
            "Order confirmation cancelled. "
            "No order has been placed. "
            "Your cart is still available."
        )

    if not is_confirmation(message):

        return None

    if not pending_id or stage not in {
        "awaiting_confirmation",
        "awaiting_extra_confirmation"
    }:

        return build_response(
            previous_state,
            message,
            "There is no pending order to confirm. "
            "Please preview your order first."
        )

    client = TwiggyMCPClient(token)

    arguments = {
        "confirmation_id": pending_id,
        "confirmed": True,
        "extra_confirmed": (
            stage == "awaiting_extra_confirmation"
        )
    }

    started = time.perf_counter()

    try:

        raw = await client.call_tool(
            "place_order",
            arguments
        )

        latency = round(
            (time.perf_counter() - started) * 1000,
            2
        )

        success = not raw.get("isError", False)

        trace = [{
            "tool": "place_order",
            "arguments": arguments,
            "success": success,
            "latency_ms": latency
        }]

        if not success:

            return build_response(
                previous_state,
                message,
                "Order placement could not be confirmed. "
                "Please check your orders and preview "
                "your cart again if necessary.",
                trace=trace
            )

        result = raw.get("structuredContent", {})

        if result.get("status") == (
            "EXTRA_CONFIRMATION_REQUIRED"
        ):

            return build_response(
                previous_state,
                message,
                f"Your order total is ₹{pending_total:.2f}, "
                "which exceeds ₹2,000. "
                "Please confirm again to place this order.",
                pending_id=pending_id,
                pending_total=pending_total,
                stage="awaiting_extra_confirmation",
                trace=trace
            )

        if result.get("order_placed") is True:

            order_id = result.get("order_id")
            total = result.get("total", pending_total)
            status = result.get("status", "PLACED")

            response = (
                "Your order has been placed successfully!\n\n"
                f"Order ID: {order_id}\n"
                f"Total: ₹{total:.2f}\n"
                f"Status: {status}\n\n"
                "You can ask me to track your order."
            )

            return build_response(
                previous_state,
                message,
                response,
                trace=trace
            )

        return build_response(
            previous_state,
            message,
            "The order has not been placed. "
            "Please preview your cart again.",
            trace=trace
        )

    except Exception:

        return build_response(
            previous_state,
            message,
            "I could not verify whether your order "
            "was placed. Please check your orders "
            "before attempting another purchase.",
            trace=[{
                "tool": "place_order",
                "success": False,
                "latency_ms": round(
                    (time.perf_counter() - started) * 1000,
                    2
                )
            }]
        )
