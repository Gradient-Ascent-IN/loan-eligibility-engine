import openai
import json
import random
import re
import logging
from typing import Dict, List, Any, Optional

import config
from config import format_indian_currency
from constants import (
    REQUIRED_FIELDS, ZERO_EQUIVALENTS, MAX_CONVERSATION_HISTORY,
    LOAN_TENURE_MIN, LOAN_TENURE_MAX, MONTHLY_INCOME_MIN, LLM_HISTORY_WINDOW
)
import loan_eligiblity_calculator_prompts

logger = logging.getLogger(__name__)


def clean_typos(val_str: str) -> str:
    """Replace 'o' characters with '0' digits when adjacent to numbers."""
    s = val_str.strip().lower()
    s = re.sub(r'(\d)[oO]+', lambda m: m.group(1) + '0' * (len(m.group(0)) - 1), s)
    s = re.sub(r'[oO]+(\d)', lambda m: '0' * (len(m.group(0)) - 1) + m.group(1), s)
    return s


def normalize_monetary_value(val_str: str) -> str:
    s = val_str.strip().lower()
    
    # 1. Clean typo zeros first
    s = clean_typos(s)
    
    # 2. Strip commas and currency symbols
    s = s.replace(",", "")
    s = s.replace("₹", "").replace("rs.", "").replace("rs", "").replace("$", "")
    
    # 3. Extract number and unit using regex
    # Match a float/int number followed by optional spaces and unit
    # Units: lakhs/lakh/lacs/lac/lak/lhk/lahk, k/kilo/thousand/thousands/thou/ths
    match = re.search(
        r'([\d.]+)\s*(lakhs|lakh|lacs|lac|lak|lhk|lahk|k|kilo|thousand|thousands|thou|ths)?\b',
        s
    )
    if match:
        num_str = match.group(1)
        unit = match.group(2)
        try:
            val = float(num_str)
            if unit:
                if unit in ("lakhs", "lakh", "lacs", "lac", "lak", "lhk", "lahk"):
                    val *= 100000
                elif unit in ("k", "kilo", "thousand", "thousands", "thou", "ths"):
                    val *= 1000
            
            # If it's a whole number, return as integer string
            if val.is_integer():
                return str(int(val))
            else:
                return f"{val:.2f}"
        except ValueError:
            pass
            
    return val_str


def normalize_tenure_months(val_str: str) -> str:
    s = val_str.strip().lower()
    # Look for a number (possibly decimal, e.g. 18.5) followed by month/months/mos/mths/mo
    match = re.search(r'([\d.]+)\s*(months|month|mos|mths|mo)\b', s)
    if match:
        try:
            months = float(match.group(1))
            years = months / 12.0
            if years.is_integer():
                return str(int(years))
            else:
                return f"{years:.2f}"
        except ValueError:
            pass
    return val_str


def get_client():
    return openai.OpenAI(api_key=config.OPENAI_API_KEY)


def _call_llm(system_prompt, user_content, temperature=None, max_tokens=None, json_mode=False):
    """Reusable helper for all LLM calls."""
    client = get_client()
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content}
    ]
    kwargs = {
        "model": config.MODEL_NAME,
        "messages": messages,
        "temperature": temperature if temperature is not None else config.TEMPERATURE,
        "max_tokens": max_tokens or config.MAX_TOKENS,
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    response = client.chat.completions.create(**kwargs)
    content = response.choices[0].message.content
    return json.loads(content) if json_mode else content.strip()


# ---------------------------------------------------------------------------
# Prompt 2: Extract raw, unstructured fields from user input
# ---------------------------------------------------------------------------
def extract_raw_fields(
    user_input: str,
    validated_fields: Optional[Dict[str, Any]] = None,
    conversation_history: Optional[List[Dict[str, str]]] = None
) -> Dict[str, Any]:
    """Extract raw field values from user input using LLM, with proper error handling."""
    required = REQUIRED_FIELDS
    validated_fields = validated_fields or {}
    collected = [f for f in required if f in validated_fields]
    pending = [f for f in required if f not in validated_fields]

    history_context = ""
    if conversation_history:
        last_turns = conversation_history[-4:-1]
        if last_turns:
            history_context = "Recent Conversation History:\n"
            for msg in last_turns:
                role = "Advisor" if msg["role"] == "assistant" else msg["role"].capitalize()
                history_context += f"{role}: \"{msg['content']}\"\n"
            history_context += "\n"

    # Escape user input to prevent prompt injection
    context_msg = (
        f"Already collected: {json.dumps(collected)}\n"
        f"Pending: {json.dumps(pending)}\n\n"
        f"{history_context}"
        f"User (latest message): {json.dumps(user_input)}"
    )
    try:
        return _call_llm(
            loan_eligiblity_calculator_prompts.EXTRACT_PROMPT,
            context_msg,
            temperature=0.0,
            json_mode=True
        )
    except Exception as e:
        logger.error(f"Field extraction error: {e}")
        return {}


# ---------------------------------------------------------------------------
# Prompt 3 (Validation): Validate and normalize a single field
# ---------------------------------------------------------------------------
def validate_field(
    field_name: str,
    raw_value: Any,
    known_monthly_income: Optional[float] = None
) -> Dict[str, Any]:
    """Validate a single field with Python-first heuristics, LLM fallback."""
    if field_name in ("existing_emi", "down_payment"):
        cleaned = str(raw_value).strip().lower()
        if cleaned in ZERO_EQUIVALENTS:
            raw_value = "0"

    # Python-based normalization of monetary values and tenure before LLM validation
    normalized_str = raw_value
    if field_name in ("monthly_income", "existing_emi", "down_payment"):
        normalized_str = normalize_monetary_value(str(raw_value))
    elif field_name == "loan_tenure_years":
        normalized_str = normalize_tenure_months(str(raw_value))
        normalized_str = clean_typos(str(normalized_str))

    # Hybrid validation: try Python first for 100% accuracy
    try:
        val = float(normalized_str)
        if field_name == "monthly_income":
            if val >= MONTHLY_INCOME_MIN:
                return {"field": field_name, "valid": True, "normalized_value": int(round(val)), "reason": None}
            else:
                return {
                    "field": field_name,
                    "valid": False,
                    "normalized_value": None,
                    "reason": f"The monthly income must be at least {MONTHLY_INCOME_MIN}. Please provide a valid value (e.g., 50000 or 50k)."
                }
        elif field_name == "existing_emi":
            if val >= 0:
                if known_monthly_income is not None and val > known_monthly_income:
                    return {
                        "field": field_name,
                        "valid": False,
                        "normalized_value": None,
                        "reason": f"Your existing EMI of ₹{format_indian_currency(val)} cannot exceed your monthly income of ₹{format_indian_currency(known_monthly_income)}. Please provide a valid EMI."
                    }
                return {"field": field_name, "valid": True, "normalized_value": int(round(val)), "reason": None}
        elif field_name == "down_payment":
            if val >= 0:
                return {"field": field_name, "valid": True, "normalized_value": int(round(val)), "reason": None}
        elif field_name == "loan_tenure_years":
            if LOAN_TENURE_MIN <= val <= LOAN_TENURE_MAX:
                norm_val = int(round(val)) if val.is_integer() else round(val, 2)
                return {"field": field_name, "valid": True, "normalized_value": norm_val, "reason": None}
            else:
                return {
                    "field": field_name,
                    "valid": False,
                    "normalized_value": None,
                    "reason": f"The loan tenure must be between {LOAN_TENURE_MIN} and {LOAN_TENURE_MAX} years. Please provide a valid tenure (e.g., 15 years or 180 months)."
                }
    except ValueError:
        pass

    # Heuristic: if input contains no digits, it's likely invalid
    if not re.search(r'\d', str(raw_value)):
        logger.warning(f"Non-numeric input for {field_name}: {raw_value}")
        return {
            "field": field_name,
            "valid": False,
            "normalized_value": None,
            "reason": f"Please provide a numeric value for {field_name}."
        }

    # Fallback to LLM only for ambiguous edge cases
    logger.info(f"Falling back to LLM for {field_name} validation: {raw_value}")
    user_content = f"Field: {field_name}\nRaw Value: {json.dumps(str(raw_value))}"
    if known_monthly_income is not None:
        user_content += f"\nKnown monthly_income: {known_monthly_income}"

    try:
        return _call_llm(
            loan_eligiblity_calculator_prompts.VALIDATE_PROMPT,
            user_content,
            temperature=0.0,
            json_mode=True
        )
    except Exception as e:
        logger.error(f"Validation error for {field_name}: {e}")
        return {
            "field": field_name,
            "valid": False,
            "normalized_value": None,
            "reason": "Could not validate field due to a technical error. Please try again."
        }

# ---------------------------------------------------------------------------
# Main conversational call: coordinates the modular prompt pipeline.
# Returns {"response": str, "extracted_fields": dict}
# ---------------------------------------------------------------------------
def process_conversation(
    user_input: str,
    validated_fields: Dict[str, Any],
    conversation_history: List[Dict[str, str]]
) -> Dict[str, Any]:
    """Process user input through extraction, validation, and conversation pipeline."""
    client = get_client()
    required = REQUIRED_FIELDS

    # Step 1: Extract raw fields from latest user input
    extracted = extract_raw_fields(user_input, validated_fields, conversation_history)

    newly_validated: Dict[str, Any] = {}
    clarifications: List[str] = []

    # Validate monthly_income first so it's available as context for EMI checks
    ordered_fields = []
    if "monthly_income" in extracted:
        ordered_fields.append("monthly_income")
    for f in extracted:
        if f != "monthly_income" and f in required:
            ordered_fields.append(f)

    current_monthly_income = validated_fields.get("monthly_income")

    # Step 2: Validate and normalize each extracted field
    for field in ordered_fields:
        raw_val = extracted[field]
        val_result = validate_field(field, raw_val, current_monthly_income)

        if val_result.get("valid"):
            norm_val = val_result.get("normalized_value")
            newly_validated[field] = norm_val
            if field == "monthly_income":
                current_monthly_income = norm_val
        else:
            reason = val_result.get("reason") or f"The value '{raw_val}' for {field} is invalid. Please provide a valid value."
            clarifications.append(reason)

    # Step 3: Python safety net/cross-checks for merged state
    merged = {**validated_fields, **newly_validated}
    income = merged.get("monthly_income")
    emi = merged.get("existing_emi")

    if income is not None and emi is not None and emi > income:
        if "monthly_income" in newly_validated:
            del newly_validated["monthly_income"]
            msg = f"Your monthly income of ₹{format_indian_currency(income)} must be greater than your existing EMI of ₹{format_indian_currency(emi)}. Could you please re-provide your monthly income?"
            clarifications.append(msg)
        elif "existing_emi" in newly_validated:
            del newly_validated["existing_emi"]
            msg = f"Your existing EMI of ₹{format_indian_currency(emi)} cannot exceed your monthly income of ₹{format_indian_currency(income)}. Could you please re-provide your existing EMI?"
            clarifications.append(msg)
        merged = {**validated_fields, **newly_validated}

    # If validation errors occurred, return them immediately
    if clarifications:
        return {
            "response": "\n\n".join(clarifications),
            "extracted_fields": newly_validated,
        }

    # Step 4: Check if all required fields are now collected
    all_fields_collected = all(f in merged for f in required)
    if all_fields_collected:
        return {
            "response": "Thank you, all details have been collected.",
            "extracted_fields": newly_validated,
        }

    # Step 5: Generate response for missing fields using conversation prompt
    missing = [f for f in required if f not in merged]
    messages = [
        {"role": "system", "content": loan_eligiblity_calculator_prompts.CONVERSATION_PROMPT}
    ]

    # Cap history window to reduce token usage
    history_window = conversation_history[-LLM_HISTORY_WINDOW:]
    for msg in history_window:
        messages.append({"role": msg["role"], "content": msg["content"]})

    state_msg = f"""Current state:
Collected: {json.dumps(merged) if merged else "None"}
Still needed: {json.dumps(missing)}
User said: {json.dumps(user_input)}

Provide your friendly response to the user:"""
    messages.append({"role": "user", "content": state_msg})

    try:
        response = client.chat.completions.create(
            model=config.MODEL_NAME,
            messages=messages,
            temperature=config.TEMPERATURE,
            max_tokens=config.MAX_TOKENS
        )
        chat_response = response.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"Conversation LLM error: {e}")
        chat_response = "Could you please provide the missing details?"

    return {
        "response": chat_response,
        "extracted_fields": newly_validated,
    }


# ---------------------------------------------------------------------------
# Greeting for a new conversation (Prompt 1)
# ---------------------------------------------------------------------------
def get_initial_greeting() -> str:
    """Return a random greeting message for starting a new assessment."""
    greetings = [
        "Hello! I'm here to assist you with your loan eligibility. Could you please provide your Monthly Income, Existing EMI, Down Payment, and Loan Tenure (in years or months)?",
        "Welcome! Let's check your loan eligibility. To get started, please provide your Monthly Income, Existing EMI, Down Payment, and Loan Tenure.",
        "Hi there! I can help you calculate your eligible loan amount and EMI. Please share your Monthly Income, Existing EMI, Down Payment, and Loan Tenure to begin.",
        "Greetings! Ready to check your loan options? Please provide your Monthly Income, Existing EMI, Down Payment, and Loan Tenure (years or months) so I can calculate your eligibility."
    ]
    return random.choice(greetings)


def ask_answer_confirm(validated_fields: Dict[str, Any]) -> str:
    """Summarize collected fields for user confirmation."""
    income = validated_fields.get("monthly_income", 0)
    emi = validated_fields.get("existing_emi", 0)
    down_payment = validated_fields.get("down_payment", 0)
    tenure = validated_fields.get("loan_tenure_years", 0)

    return (
        f"I'm sending off your details for assessment: "
        f"a monthly income of ₹{format_indian_currency(income)}, "
        f"existing EMI of ₹{format_indian_currency(emi)}, "
        f"a down payment of ₹{format_indian_currency(down_payment)}, "
        f"and a loan tenure of {tenure} years."
    )


def ask_answer_explain(backend_result: Dict[str, Any]) -> str:
    """Explain eligibility result in natural language."""
    user_msg = (
        f"MODE: explain_result\n\nBackend result:\n"
        f"{json.dumps(backend_result, indent=2)}\n\n"
        f"Explain to user."
    )
    try:
        return _call_llm(
            loan_eligiblity_calculator_prompts.ANSWER_PROMPT,
            user_msg
        )
    except Exception as e:
        logger.error(f"Error explaining result: {e}")
        return f"Result: {json.dumps(backend_result)}"