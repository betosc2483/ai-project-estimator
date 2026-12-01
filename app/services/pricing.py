MODEL_PRICING = {
    "claude-haiku-4-5-20251001": {
        "input": 1.00,
        "output": 5.00,
    },
}


def calculate_cost(
    model: str,
    input_tokens: int,
    output_tokens: int,
) -> float | None:

    pricing = MODEL_PRICING.get(model)

    if pricing is None:
        return None

    input_cost = input_tokens * pricing["input"] / 1_000_000
    output_cost = output_tokens * pricing["output"] / 1_000_000

    return input_cost + output_cost