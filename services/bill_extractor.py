
import pymupdf
import re


def extract_text_from_pdf(uploaded_file):
    """Extract readable text from an electricity bill PDF."""

    try:
        pdf_bytes = uploaded_file.getvalue()

        with pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        ) as document:

            pages_text = [
                page.get_text("text")
                for page in document
            ]

        extracted_text = "\n".join(pages_text).strip()

        if not extracted_text:
            raise ValueError(
                "No readable text found. This may be a scanned PDF. "
                "Please use a text-based PDF."
            )

        return extracted_text

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            f"Could not read this PDF: {error}"
        )


def extract_bill_details(text):
    """Extract common electricity bill fields where identifiable."""

    patterns = {
        "units": [
            r"(?:units\s+consumed|total\s+units|consumption\s+units)"
            r"\s*[:\-]?\s*([\d,]+(?:\.\d+)?)",

            r"(?:energy\s+consumption)"
            r"\s*[:\-]?\s*([\d,]+(?:\.\d+)?)"
        ],

        "amount": [
            r"(?:total\s+amount\s+payable|net\s+amount\s+payable|"
            r"amount\s+payable|net\s+payable|total\s+amount|"
            r"bill\s+amount)"
            r"\s*[:\-]?\s*(?:₹|Rs\.?|INR)?\s*"
            r"([\d,]+(?:\.\d{1,2})?)"
        ],

        "billing_days": [
            r"(?:billing\s+days|no\.?\s+of\s+days|"
            r"number\s+of\s+days|bill\s+days)"
            r"\s*[:\-]?\s*(\d+)"
        ],

        "energy_charges": [
            r"energy\s+charges"
            r"\s*[:\-]?\s*(?:₹|Rs\.?|INR)?\s*"
            r"([\d,]+(?:\.\d{1,2})?)"
        ],

        "fixed_charges": [
            r"fixed\s+charges"
            r"\s*[:\-]?\s*(?:₹|Rs\.?|INR)?\s*"
            r"([\d,]+(?:\.\d{1,2})?)"
        ],

        "other_charges": [
            r"other\s+charges(?:\s*/\s*adjustments)?"
            r"\s*[:\-]?\s*(?:₹|Rs\.?|INR)?\s*"
            r"([\d,]+(?:\.\d{1,2})?)"
        ],
    }

    details = {}

    for field, expressions in patterns.items():

        details[field] = None

        for expression in expressions:

            match = re.search(
                expression,
                text,
                re.IGNORECASE
            )

            if match:

                value = match.group(1).replace(",", "")

                try:
                    details[field] = float(value)
                    break

                except ValueError:
                    continue

    return details
