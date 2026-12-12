# ⚡ BillLens AI

**Understand your electricity bill. Discover what changed. Make informed energy decisions.**

BillLens AI is a multilingual electricity bill analysis application built for everyday Indian consumers.

## Features

- Compare two electricity bills using PDF uploads.
- Extract consumption, billing days and charge components.
- Validate extracted bill calculations.
- Explain bill changes using Adaption AI.
- Explore household appliance electricity consumption.
- Review saved comparison history.
- Multilingual interface and voice assistance.
- Try the application using synthetic sample bills.

## Technology

- Python
- Streamlit
- Adaption AI
- Pandas
- PyMuPDF
- gTTS
- SQLite

## Run locally

1. Clone this repository.
2. Install dependencies:

   `pip install -r requirements.txt`

3. Configure your Adaption API key in `.streamlit/secrets.toml`:

   `ADAPTION_API_KEY = "your_api_key"`

4. Start the application:

   `streamlit run app.py`

## Demo data

Synthetic sample electricity bills are available in `data/sample_bills/`.

## Disclaimer

BillLens AI provides informational analysis. Always verify extracted values against the original electricity bill and contact your electricity provider for official billing disputes.
