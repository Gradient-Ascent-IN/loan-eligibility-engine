"""
config.py
--------
Environment-specific configuration loaded from .env or system environment.
Use .env for local development, environment variables for production.
"""

import os
import logging
from dotenv import load_dotenv

load_dotenv()

# =========================================================================
# LLM Configuration
# =========================================================================
OPENAI_API_KEY = (
    os.getenv("open_api_key", "").strip() or
    os.getenv("OPENAI_API_KEY", "").strip()
)

MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1024"))

# =========================================================================
# Financial Configuration (Loan Product Policy)
# =========================================================================
# These values typically change based on business policy and can vary by environment
FOIR_RATIO = float(os.getenv("FOIR_RATIO", "0.50"))
ANNUAL_INTEREST_RATE = float(os.getenv("ANNUAL_INTEREST_RATE", "0.08"))

# =========================================================================
# Data Sources
# =========================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROPERTY_CATALOGUE_CSV = os.path.join(
    BASE_DIR,
    os.getenv("PROPERTY_CATALOGUE_CSV", "sample_property_catalogue.csv")
)

# =========================================================================
# Environment & Logging
# =========================================================================
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

if DEBUG:
    logger.info(f"Running in {ENVIRONMENT} mode with DEBUG={DEBUG}")


# =========================================================================
# Utility Functions
# =========================================================================
def format_indian_currency(amount: float) -> str:
    """Format a number in the Indian numbering system (e.g., 45,26,757)."""
    amount = int(round(amount))
    is_negative = amount < 0
    amount = abs(amount)
    s = str(amount)
    if len(s) <= 3:
        result = s
    else:
        last3 = s[-3:]
        rest = s[:-3]
        groups = []
        while len(rest) > 2:
            groups.append(rest[-2:])
            rest = rest[:-2]
        groups.append(rest)
        groups.reverse()
        result = ",".join(groups) + "," + last3
    return ("-" if is_negative else "") + result
