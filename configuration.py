"""
configuration.py
---------------
DEPRECATED: This module has been refactored into separate files:
  - constants.py    : Static system constants (never change)
  - config.py       : Environment-specific configuration (loaded from .env)

This file is kept for backward compatibility only.
New code should import directly from constants.py and config.py

Example:
  from constants import REQUIRED_FIELDS, FIELD_LABELS
  from config import OPENAI_API_KEY, format_indian_currency
"""

import warnings
from constants import *
from config import *

warnings.warn(
    "configuration.py is deprecated. Import from constants.py and config.py instead.",
    DeprecationWarning,
    stacklevel=2
)

