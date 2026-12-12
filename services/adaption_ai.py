
import json
import os

import streamlit as st
from adaption import Adaption


MODEL = "deepseek-v4-flash"


def generate_ai_explanation(
    previous_details,
    current_details,
    comparison,
    charge_changes,
    language="English"
):
    """
    Generate an AI explanation using verified, extracted bill values.
    Never send complete PDF text or personal consumer information.
    """

    api_key = os.getenv("ADAPTION_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets.get("ADAPTION_API_KEY")
        except Exception:
            api_key = None

    if not api_key:
        return (
            "AI explanation is currently unavailable. "
            "Please configure the Adaption API key."
        )

    bill_data = {
        "previous_bill": {
            "amount": previous_details.get("amount"),
            "units": previous_details.get("units"),
            "billing_days": previous_details.get("billing_days"),
        },
        "current_bill": {
            "amount": current_details.get("amount"),
            "units": current_details.get("units"),
            "billing_days": current_details.get("billing_days"),
        },
        "calculated_comparison": comparison,
        "verified_charge_changes": charge_changes,
    }

    prompt = f"""
You are BillLens AI, a careful electricity bill explanation assistant.

Explain the following comparison in {language} only.

VERIFIED DATA:
{json.dumps(bill_data, ensure_ascii=False, indent=2)}

Instructions:
1. Explain the differences between the two bills in simple language.
2. Explain which supplied charge components increased or decreased.
3. Explain the difference in consumption and total bill amount when available.
4. Clearly distinguish calculated observations from possible explanations.
5. Never invent values, tariff changes, taxes, penalties, meter issues,
   billing errors, or reasons for an increase.
6. Do not calculate or assume a tariff rate.
7. Do not claim a charge is incorrect merely because it changed.
8. If the cause is not established by the supplied data, say so.
9. Suggest practical items the consumer can verify on the original bills.
10. Keep the answer concise, clear, and useful.
11. Do not repeat the answer in English or another language.
12. Do not include personal information.

Use short headings and bullet points.
"""

    try:
        client = Adaption(api_key=api_key)

        response = client.responses.create(
            model=MODEL,
            input=prompt
        )

        explanation = response.output_text

        if explanation and explanation.strip():
            return explanation.strip()

        return "The AI could not generate an explanation. Please try again."

    except Exception as error:
        return f"AI explanation unavailable: {error}"
