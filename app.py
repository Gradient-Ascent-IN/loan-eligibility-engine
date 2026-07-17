"""
app.py
------
Chainlit frontend for the Loan Eligibility & EMI Advisor.

Pipeline (per user message):
  1. collect_user_details()   -> LLM extracts fields from chat
  2. merge_new_fields()       -> update session state
  3. show_progress()          -> checklist of collected/missing fields
  4. check_all_fields_ready() -> if all 4 fields collected:
  5. confirm_details()        -> LLM confirms collected data
  6. run_eligibility_engine() -> engine.py computes eligibility
  7. explain_result()         -> LLM explains result in plain language
  8. render_result()          -> nicely formatted Chainlit output + actions
"""

import asyncio
import logging
import sniffio
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

# Monkeypatch sniffio to fix Python 3.14 event loop detection under nest_asyncio
_original_current_async_library = sniffio.current_async_library

def _patched_current_async_library():
    try:
        asyncio.get_running_loop()
        return "asyncio"
    except RuntimeError:
        pass
    return _original_current_async_library()

sniffio.current_async_library = _patched_current_async_library

import chainlit as cl

import config
from config import format_indian_currency
from constants import (
    REQUIRED_FIELDS, FIELD_LABELS, MAX_MESSAGE_LENGTH, MAX_CONVERSATION_HISTORY
)
import llm
import engine

# Phrases that mean "start a fresh assessment" instead of ordinary chat
RESET_KEYWORDS = {
    "new assessment", "start over", "reset", "recalculate",
    "new check", "start again", "restart",
}

FIELD_ICONS = {
    "monthly_income": "💰",
    "existing_emi": "📉",
    "down_payment": "🏦",
    "loan_tenure_years": "📅",
}




# ---------------------------------------------------------------------------
# Step 1: Start a new chat session
# ---------------------------------------------------------------------------
@cl.on_chat_start
async def start_session():
    # Cache properties for efficient lookups during this session
    try:
        properties = engine.load_properties()
        cl.user_session.set("properties_cache", properties)
        logger.info(f"Cached {len(properties)} properties for session")
    except Exception as e:
        logger.error(f"Failed to load properties: {e}")
        cl.user_session.set("properties_cache", [])

    await begin_new_assessment()


async def begin_new_assessment() -> None:
    """Start a fresh assessment with reset state."""
    cl.user_session.set("validated_fields", {})
    cl.user_session.set("assessment_done", False)

    greeting = llm.get_initial_greeting()
    cl.user_session.set("conversation_history", [{"role": "assistant", "content": greeting}])

    await cl.Message(
        content=f"### 🏦 Loan Eligibility Calculator\n\n{greeting}",
        author="Loan Advisor",
    ).send()
    await show_progress({})


# ---------------------------------------------------------------------------
# Step 2: Handle every user message
# ---------------------------------------------------------------------------
@cl.on_message
async def handle_message(message: cl.Message):
    # Validate message length
    if len(message.content) > MAX_MESSAGE_LENGTH:
        await cl.Message(
            content=f"Your message is too long (max {MAX_MESSAGE_LENGTH} characters). "
                    "Please try a shorter message.",
            author="Loan Advisor",
        ).send()
        return

    if message.content.strip().lower() in RESET_KEYWORDS:
        await begin_new_assessment()
        return

    validated_fields = cl.user_session.get("validated_fields")
    conversation_history = cl.user_session.get("conversation_history")
    assessment_done = cl.user_session.get("assessment_done")

    conversation_history.append({"role": "user", "content": message.content})

    ai_result = collect_user_details(message.content, validated_fields, conversation_history)

    if assessment_done:
        if ai_result.get("extracted_fields"):
            assessment_done = False
            cl.user_session.set("assessment_done", False)
        else:
            # Revert the conversation history append since we are blocking
            conversation_history.pop()
            await cl.Message(
                content="Your assessment is complete. Click **🔄 New Assessment** below "
                        "to check eligibility with different numbers.",
                author="Loan Advisor",
                actions=[new_assessment_action()],
            ).send()
            return

    validated_fields = merge_new_fields(validated_fields, ai_result["extracted_fields"])
    conversation_history.append({"role": "assistant", "content": ai_result["response"]})

    # Cap conversation history to reduce token usage
    if len(conversation_history) > MAX_CONVERSATION_HISTORY:
        conversation_history = conversation_history[-MAX_CONVERSATION_HISTORY:]

    cl.user_session.set("validated_fields", validated_fields)
    cl.user_session.set("conversation_history", conversation_history)

    await cl.Message(content=ai_result["response"], author="Loan Advisor").send()

    if check_all_fields_ready(validated_fields):
        await run_eligibility_pipeline(validated_fields, conversation_history)
        cl.user_session.set("assessment_done", True)
    else:
        await show_progress(validated_fields)


# ---------------------------------------------------------------------------
# Step 3: LLM call to extract fields from the latest message
# ---------------------------------------------------------------------------
def collect_user_details(
    user_input: str,
    validated_fields: Dict[str, Any],
    conversation_history: List[Dict[str, str]]
) -> Dict[str, Any]:
    """Extract and process fields from user input."""
    return llm.process_conversation(
        user_input=user_input,
        validated_fields=validated_fields,
        conversation_history=conversation_history,
    )


# ---------------------------------------------------------------------------
# Step 4: Merge newly extracted fields into session state
# ---------------------------------------------------------------------------
def merge_new_fields(validated_fields: Dict[str, Any], new_fields: Dict[str, Any]) -> Dict[str, Any]:
    """Merge new fields into existing validated fields."""
    validated_fields.update(new_fields)
    return validated_fields


# ---------------------------------------------------------------------------
# Step 5: Visual checklist of which fields are collected so far
# ---------------------------------------------------------------------------
async def show_progress(validated_fields: Dict[str, Any]) -> None:
    """Display progress of field collection."""
    lines = []
    for field in REQUIRED_FIELDS:
        icon = FIELD_ICONS.get(field, "•")
        label = FIELD_LABELS.get(field, field)
        if field in validated_fields:
            value = validated_fields[field]
            display = f"₹{format_indian_currency(value)}" if field != "loan_tenure_years" else f"{value} years"
            lines.append(f"- {icon} ✅ **{label}:** {display}")
        else:
            lines.append(f"- {icon} ⬜ **{label}:** _pending_")

    await cl.Message(content="**Progress:**\n" + "\n".join(lines), author="Loan Advisor").send()


# ---------------------------------------------------------------------------
# Step 6: Check if all required fields have been collected
# ---------------------------------------------------------------------------
def check_all_fields_ready(validated_fields: Dict[str, Any]) -> bool:
    """Check if all required fields are collected."""
    return all(field in validated_fields for field in REQUIRED_FIELDS)


# ---------------------------------------------------------------------------
# Step 7: Confirm -> run engine -> explain -> render
# ---------------------------------------------------------------------------
async def run_eligibility_pipeline(
    validated_fields: Dict[str, Any],
    conversation_history: List[Dict[str, str]]
) -> None:
    """Run the full eligibility assessment pipeline."""
    confirm_text = llm.ask_answer_confirm(validated_fields)
    await cl.Message(content=confirm_text, author="Loan Advisor").send()

    # Use cached properties for efficiency
    properties_cache = cl.user_session.get("properties_cache", [])
    result = engine.compute_eligibility(validated_fields, properties_cache)

    if "error" in result:
        logger.error(f"Eligibility engine error: {result.get('error')}")
        await cl.Message(
            content="⚠️ Sorry, there was an error processing your eligibility. "
                    "Your details are saved — please try again shortly.",
            author="Loan Advisor",
        ).send()
        return

    explanation = llm.ask_answer_explain(result)
    await cl.Message(content=explanation, author="Loan Advisor").send()

    await render_result(result)

    conversation_history.append({"role": "assistant", "content": explanation})
    cl.user_session.set("conversation_history", conversation_history)


# ---------------------------------------------------------------------------
# Step 8: Render eligibility summary + property matches as a clean UI card
# ---------------------------------------------------------------------------
async def render_result(result: Dict[str, Any]) -> None:
    """Display eligibility result and matching properties."""
    status = result.get("status", "Unknown")
    status_icon = "✅" if status == "Eligible" else "⚠️"

    summary = (
        f"### {status_icon} Status: **{status}**\n\n"
        f"| Metric | Value |\n"
        f"|---|---|\n"
        f"| 💳 Eligible EMI | ₹{format_indian_currency(result.get('eligible_emi', 0))} |\n"
        f"| 🏗️ Loan Amount | ₹{format_indian_currency(result.get('loan_amount', 0))} |\n"
        f"| 🏠 Property Budget | ₹{format_indian_currency(result.get('property_budget', 0))} |\n"
    )
    await cl.Message(content=summary, author="Loan Advisor").send()

    properties = result.get("matching_properties", [])
    if not properties:
        await cl.Message(
            content="No properties currently match this budget.",
            author="Loan Advisor",
            actions=[new_assessment_action()],
        ).send()
        return

    rows = "\n".join(
        f"| {p['id']} | {p['name']} | {p['location']} | ₹{format_indian_currency(p['price'])} |"
        for p in properties
    )
    property_table = (
        f"### 🏠 Matching Properties ({len(properties)})\n\n"
        f"| ID | Name | Location | Price |\n"
        f"|---|---|---|---|\n"
        f"{rows}"
    )
    await cl.Message(
        content=property_table,
        author="Loan Advisor",
        actions=[new_assessment_action()],
    ).send()


# ---------------------------------------------------------------------------
# Action button: lets the user start a new assessment with one click
# ---------------------------------------------------------------------------
def new_assessment_action() -> cl.Action:
    """Create a button to start a new assessment."""
    return cl.Action(
        name="new_assessment",
        payload={"action": "new_assessment"},
        label="🔄 New Assessment",
    )


@cl.action_callback("new_assessment")
async def on_new_assessment(action: cl.Action) -> None:
    """Handle new assessment action."""
    await begin_new_assessment()