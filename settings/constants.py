from decimal import Decimal

"""
Revenue configuration constants.

Values should be overridden via environment-specific settings imports
or patched during deployment rather than hardcoded in business logic.
"""

BASIC_PERCENTAGE: Decimal = Decimal("0.20")  # 20% of session fee
PRO_PERCENTAGE: Decimal = Decimal("0.10")  # 10% of session fee

BASIC_FIXED_AMOUNT: Decimal = Decimal("0.00")
PRO_FIXED_AMOUNT: Decimal = Decimal("0.00")

