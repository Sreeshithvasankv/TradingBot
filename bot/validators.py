def validate_symbol(symbol: str) -> str:
    """Validates that the symbol passed is formatted correctly."""
    if not symbol.isalnum():
        raise ValueError("Symbol must be alphanumeric (e.g., BTCUSDT). No slashes or hyphens allowed.")
    return symbol.upper()