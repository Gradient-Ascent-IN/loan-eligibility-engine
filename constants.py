"""
constants.py
-----------
Static system constants that never change.
These define the structure and constraints of the loan eligibility system.
"""

MONTHS_IN_YEAR = 12

# Required fields for loan eligibility assessment
REQUIRED_FIELDS = [
    "monthly_income",
    "existing_emi",
    "down_payment",
    "loan_tenure_years",
]

# Display labels for UI
FIELD_LABELS = {
    "monthly_income": "Monthly Income",
    "existing_emi": "Existing Monthly EMI",
    "down_payment": "Down Payment",
    "loan_tenure_years": "Loan Tenure (years or months)",
}

# Validation constraints (system design, rarely change)
LOAN_TENURE_MIN = 1
LOAN_TENURE_MAX = 30
MONTHLY_INCOME_MIN = 1000

# Message and conversation limits (system constraints)
MAX_MESSAGE_LENGTH = 5000
MAX_CONVERSATION_HISTORY = 20
LLM_HISTORY_WINDOW = 8

# Zero equivalents for field extraction
ZERO_EQUIVALENTS = {
    "no", "none", "nil", "zero", "nahi", "nope", "nothing",
    "not any", "no emi", "na"
}
