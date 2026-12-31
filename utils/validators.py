from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

VALID_MODE = ("BRUTO", "NETO")
TWO_DECIMALS = Decimal("0.01")


def parse_int(value, field_name: str, min_val: int, max_val: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{field_name} harus berupa bilangan bulat.")
    if value < min_val or value > max_val:
        raise ValueError(f"{field_name} harus di antara {min_val} dan {max_val}.")
    return value


def parse_decimal(
    value,
    field_name: str,
    min_val: Decimal = Decimal("0"),
    max_val: Decimal | None = None,
    strictly_greater: bool = False,
) -> Decimal:
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{field_name} harus berupa angka.")
    try:
        dec = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"{field_name} harus berupa angka yang valid.")

    if not dec.is_finite():
        raise ValueError(f"{field_name} harus berupa angka yang valid.")
    if strictly_greater and dec <= min_val:
        raise ValueError(f"{field_name} harus lebih besar dari {min_val}.")
    if not strictly_greater and dec < min_val:
        raise ValueError(f"{field_name} tidak boleh kurang dari {min_val}.")
    if max_val is not None and dec > max_val:
        raise ValueError(f"{field_name} tidak boleh lebih besar dari {max_val}.")

    return dec.quantize(TWO_DECIMALS, rounding=ROUND_HALF_UP)


def parse_mode(value) -> str:
    mode = str(value).upper() if value is not None else ""
    if mode not in VALID_MODE:
        raise ValueError(f"mode_perhitungan harus salah satu dari: {', '.join(VALID_MODE)}.")
    return mode