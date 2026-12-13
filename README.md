# ⚡ BillLens AI

### Understand your electricity bill. Discover what changed. Make informed energy decisions.

**BillLens AI** is a multilingual, AI-powered electricity bill analysis application designed to help everyday Indian consumers understand their electricity bills, identify unexpected changes, and investigate confusing charges.

## 🌐 Live Demo

**[Open BillLens AI](https://billlens-ai.streamlit.app/)**

Try the application directly in your browser without installing anything.

## 📌 Problem Statement

Electricity bills can be difficult to understand, especially when charges increase unexpectedly. Many consumers struggle to identify why their bills have increased, verify charge calculations, and understand unfamiliar billing components.

Language barriers and complex terminology make this even more challenging.

## 💡 Our Solution

BillLens AI simplifies electricity bill analysis through PDF extraction, two-bill comparison, calculation validation, AI-powered explanations, and multilingual voice assistance.

It helps consumers understand what changed, why it may have changed, and which charges deserve further investigation.

## ✨ Key Features

- **📄 PDF Bill Extraction:** Extract electricity consumption, billing days, and charge components from uploaded bills.
- **📊 Two-Bill Comparison:** Compare previous and current electricity bills to identify changes in consumption and charges.
- **🧮 Calculation Validation:** Check extracted bill calculations and highlight potential inconsistencies.
- **🤖 Smart AI Bill Explanation:** Generate easy-to-understand explanations of bill changes using Adaption AI.
- **🔍 AI Charge Investigator:** Investigate confusing or unexpected billing components.
- **🌍 Multilingual Assistance:** Interact with BillLens AI using supported languages.
- **🎙️ Voice Input:** Ask questions using voice input.
- **🔊 Section-Wise Voice Output:** Listen to selected explanations, investigation results, page introductions, and the latest AI answer.
- **⚡ Appliance Insights:** Explore household appliance electricity consumption.
- **📚 Bill History:** Review previously saved bill comparisons.
- **🧪 Demo Mode:** Explore the application using synthetic sample electricity bills.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | User interface |
| Adaption AI | AI-powered explanations and investigation |
| Pandas | Data processing |
| PyMuPDF | PDF text extraction |
| gTTS | Text-to-speech |
| SQLite | Comparison history |

## 🚀 Run Locally

**1. Clone the repository**

```bash
git clone https://github.com/yashwitha-ai9/BillLens-AI.git
cd BillLens-AI
```

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

**3. Configure your API key**

Create `.streamlit/secrets.toml`:

```toml
ADAPTION_API_KEY = "your_api_key"
```

Keep your API key private. Never commit your secrets file to GitHub.

**4. Run the application**

```bash
streamlit run app.py
```

## 📂 Project Structure

```text
BillLens-AI/
│
├── app.py
├── pages/
│   └── 1_Bill_Comparison.py
├── components/
├── services/
├── data/
│   └── sample_bills/
├── requirements.txt
├── README.md
└── .gitignore
```

## 🧪 Demo Data

Synthetic sample electricity bills are available in:

`data/sample_bills/`

These can be used to explore the comparison and analysis features.

## 🔮 Future Scope

- Support for additional electricity bill formats and providers.
- Improved bill anomaly detection.
- More Indian regional languages.
- Enhanced consumer guidance for resolving billing discrepancies.
- Expanded household energy-saving insights.

## ⚠️ Disclaimer

BillLens AI provides informational analysis and is not an official electricity billing authority. Extracted values and AI-generated explanations should always be verified against the original electricity bill. For official billing disputes, contact the relevant electricity provider.

---

**Built with Python, Streamlit, and AI to make electricity bills easier to understand.** ⚡

**GitHub:** [yashwitha-ai9/BillLens-AI](https://github.com/yashwitha-ai9/BillLens-AI)  
**Live Application:** [billlens-ai.streamlit.app](https://billlens-ai.streamlit.app/)
