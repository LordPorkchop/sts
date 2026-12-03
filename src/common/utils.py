def clamp(
    value: int | float, min_value: int | float, max_value: int | float
) -> int | float:
    return max(min_value, min(max_value, value))
