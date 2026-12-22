from typing import Literal, overload


@overload
def clamp_number(value: int, min_value: int | float, max_value: int | float) -> int: ...


@overload
def clamp_number(
    value: float, min_value: int | float, max_value: int | float
) -> float: ...


def clamp_number(
    value: int | float, min_value: int | float, max_value: int | float
) -> int | float:
    """Clamps the `value` parameter to the specified bounds without raising

    Args:
        value (int | float): Value to clamp
        min_value (int | float): Upper bound
        max_value (int | float): Lower bound

    Returns:
        int | float: Clamped value. Type is the same as `value`'s
    """
    return max(min_value, min(max_value, value))


@overload
def pad_text(
    text: str,
    target_len: int,
    adjust: Literal["left", "center", "right"] = "center",
    filler: str = "-",
    lspace: int = 1,
    rspace: int = 1,
    lshift: int = 0,
) -> str: ...


@overload
def pad_text(
    text: str,
    target_len: int,
    adjust: Literal["left", "center", "right"] = "center",
    filler: str = "-",
    *,
    spacing: int = 1,
    lshift: int = 0,
) -> str: ...


def pad_text(
    text: str,
    target_len: int,
    adjust: Literal["left", "center", "right"] = "center",
    filler: str = "-",
    lspace: int | None = None,
    rspace: int | None = None,
    lshift: int = 0,
    *,
    spacing: int | None = None,
) -> str:

    if spacing is not None:
        if lspace is not None or rspace is not None:
            raise ValueError("`spacing` cannot be combined with `lspace` or `rspace`")
        lspace = rspace = spacing
    else:
        lspace = 1 if lspace is None else lspace
        rspace = 1 if rspace is None else rspace

    filler_len = len(filler)
    text_len = len(text)
    total_spacing = rspace + lspace
    min_len = text_len + total_spacing
    to_fill = target_len - min_len

    if filler_len != 1:
        raise ValueError(f"Parameter `filler` length must be 1, is {filler_len}")

    if lspace < 0:
        raise ValueError(f"Parameter `lspace` must be greater or equal 0, is {lspace}")

    if rspace < 0:
        raise ValueError(f"Parameter `rspace` must be greater or equal 0, is {rspace}")

    if target_len < text_len:
        raise ValueError(f"Parameter `target_len` must be greater or equal to text len")

    if target_len < min_len:
        raise ValueError(
            f"Parameter `target_len` must fit text and spacing: expected >={min_len}, got {target_len}"
        )

    if adjust == "left":
        to_fill_left = 0
        to_fill_right = to_fill
    elif adjust == "right":
        to_fill_left = to_fill
        to_fill_right = 0
    elif adjust == "center":
        to_fill_left = to_fill // 2
    else:
        raise ValueError("`adjust` must be 'left', 'center', or 'right'")

    # A positive left shift moves the text left by transferring filler to the right.
    to_fill_left = clamp_number(to_fill_left - lshift, 0, to_fill)
    to_fill_right = to_fill - to_fill_left

    # Step by step, just for readability
    out = ""
    out += to_fill_left * filler
    out += lspace * " "
    out += text
    out += rspace * " "
    out += to_fill_right * filler

    return out
