
import streamlit as st
import streamlit.components.v1 as components
import importlib.util
import re
from pathlib import Path

from services.history_manager import get_history, clear_history
from services.voice_assistant import generate_speech


# =====================================================
# CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="BillLens AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = Path(__file__).resolve().parent

LANGUAGES = {
    "English": "English",
    "Telugu": "తెలుగు",
    "Hindi": "हिन्दी",
    "Tamil": "தமிழ்",
    "Kannada": "ಕನ್ನಡ",
    "Malayalam": "മലയാളം",
    "Bengali": "বাংলা",
    "Marathi": "मराठी",
    "Gujarati": "ગુજરાતી",
    "Punjabi": "ਪੰਜਾਬੀ",
    "Urdu": "اردو"
}

for key, value in {
    "onboarding_step": "welcome",
    "language": "English",
    "voice_enabled": False,
    "current_page": "Home",
    "voice_audio": None,
    "voice_page": None,
    "voice_audio_text": None,
    "voice_error": None
}.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# VOICE VOCABULARY
# =====================================================

# These translations replace common English bill terms
# before speech generation.
#
# Longer phrases are replaced before shorter phrases
# to avoid partial replacements.

VOICE_TERMS = {
    "Telugu": {
        "previous bill": "గత నెల విద్యుత్ బిల్లు",
        "current bill": "ఈ నెల విద్యుత్ బిల్లు",
        "energy charges": "విద్యుత్ వినియోగానికి అయిన ఖర్చు",
        "consumption charges": "విద్యుత్ వాడకానికి అయిన ఖర్చు",
        "fixed charges": "స్థిర ఛార్జీలు",
        "other charges": "ఇతర ఛార్జీలు",
        "total amount": "మొత్తం బిల్లు మొత్తం",
        "total bill": "మొత్తం విద్యుత్ బిల్లు",
        "bill amount": "బిల్లు మొత్తం",
        "bill comparison": "విద్యుత్ బిల్లుల పోలిక",
        "charge changes": "ఛార్జీలలో మార్పులు",
        "units consumed": "వాడిన విద్యుత్ యూనిట్లు",
        "electricity consumption": "విద్యుత్ వినియోగం",
        "consumption": "మీరు వాడిన విద్యుత్",
        "increase": "పెరుగుదల",
        "increased": "పెరిగింది",
        "decrease": "తగ్గుదల",
        "decreased": "తగ్గింది",
        "changes": "మార్పులు",
        "units": "యూనిట్లు",
        "charges": "ఛార్జీలు",
        "amount": "మొత్తం",
        "previous": "గత",
        "current": "ప్రస్తుత",
        "electricity bill": "విద్యుత్ బిల్లు",
        "savings": "ఆదా",
        "appliance": "విద్యుత్ పరికరం"
    },

    "Hindi": {
        "previous bill": "पिछले महीने का बिजली बिल",
        "current bill": "इस महीने का बिजली बिल",
        "energy charges": "बिजली उपयोग का शुल्क",
        "consumption charges": "बिजली खपत का शुल्क",
        "fixed charges": "निश्चित शुल्क",
        "other charges": "अन्य शुल्क",
        "total amount": "कुल राशि",
        "total bill": "कुल बिजली बिल",
        "bill amount": "बिल की राशि",
        "bill comparison": "बिजली बिल की तुलना",
        "charge changes": "शुल्क में बदलाव",
        "units consumed": "इस्तेमाल की गई बिजली की यूनिट",
        "electricity consumption": "बिजली की खपत",
        "consumption": "आपके द्वारा इस्तेमाल की गई बिजली",
        "increase": "बढ़ोतरी",
        "increased": "बढ़ गया",
        "decrease": "कमी",
        "decreased": "कम हो गया",
        "changes": "बदलाव",
        "units": "यूनिट",
        "charges": "शुल्क",
        "amount": "राशि",
        "previous": "पिछला",
        "current": "वर्तमान",
        "electricity bill": "बिजली बिल",
        "savings": "बचत",
        "appliance": "बिजली का उपकरण"
    },

    "Tamil": {
        "previous bill": "கடந்த மாத மின்சாரக் கட்டணம்",
        "current bill": "இந்த மாத மின்சாரக் கட்டணம்",
        "energy charges": "மின்சாரப் பயன்பாட்டுக்கான கட்டணம்",
        "consumption charges": "மின்சாரப் பயன்பாட்டுக் கட்டணம்",
        "fixed charges": "நிலையான கட்டணம்",
        "other charges": "மற்ற கட்டணங்கள்",
        "total amount": "மொத்தத் தொகை",
        "total bill": "மொத்த மின்சாரக் கட்டணம்",
        "bill amount": "கட்டணத் தொகை",
        "bill comparison": "மின்சாரக் கட்டண ஒப்பீடு",
        "charge changes": "கட்டண மாற்றங்கள்",
        "units consumed": "பயன்படுத்திய மின்சார அலகுகள்",
        "electricity consumption": "மின்சாரப் பயன்பாடு",
        "consumption": "நீங்கள் பயன்படுத்திய மின்சாரம்",
        "increase": "அதிகரிப்பு",
        "increased": "அதிகரித்துள்ளது",
        "decrease": "குறைவு",
        "decreased": "குறைந்துள்ளது",
        "changes": "மாற்றங்கள்",
        "units": "அலகுகள்",
        "charges": "கட்டணங்கள்",
        "amount": "தொகை",
        "previous": "முந்தைய",
        "current": "தற்போதைய",
        "electricity bill": "மின்சாரக் கட்டணம்",
        "savings": "சேமிப்பு",
        "appliance": "மின்சாதனம்"
    },

    "Kannada": {
        "previous bill": "ಹಿಂದಿನ ತಿಂಗಳ ವಿದ್ಯುತ್ ಬಿಲ್",
        "current bill": "ಈ ತಿಂಗಳ ವಿದ್ಯುತ್ ಬಿಲ್",
        "energy charges": "ವಿದ್ಯುತ್ ಬಳಕೆಯ ವೆಚ್ಚ",
        "consumption charges": "ವಿದ್ಯುತ್ ಬಳಕೆಯ ಶುಲ್ಕ",
        "fixed charges": "ಸ್ಥಿರ ಶುಲ್ಕಗಳು",
        "other charges": "ಇತರ ಶುಲ್ಕಗಳು",
        "total amount": "ಒಟ್ಟು ಮೊತ್ತ",
        "total bill": "ಒಟ್ಟು ವಿದ್ಯುತ್ ಬಿಲ್",
        "bill amount": "ಬಿಲ್ ಮೊತ್ತ",
        "bill comparison": "ವಿದ್ಯುತ್ ಬಿಲ್ ಹೋಲಿಕೆ",
        "charge changes": "ಶುಲ್ಕಗಳಲ್ಲಿನ ಬದಲಾವಣೆಗಳು",
        "units consumed": "ಬಳಸಿದ ವಿದ್ಯುತ್ ಯೂನಿಟ್‌ಗಳು",
        "electricity consumption": "ವಿದ್ಯುತ್ ಬಳಕೆ",
        "consumption": "ನೀವು ಬಳಸಿದ ವಿದ್ಯುತ್",
        "increase": "ಹೆಚ್ಚಳ",
        "increased": "ಹೆಚ್ಚಾಗಿದೆ",
        "decrease": "ಇಳಿಕೆ",
        "decreased": "ಕಡಿಮೆಯಾಗಿದೆ",
        "changes": "ಬದಲಾವಣೆಗಳು",
        "units": "ಯೂನಿಟ್‌ಗಳು",
        "charges": "ಶುಲ್ಕಗಳು",
        "amount": "ಮೊತ್ತ",
        "previous": "ಹಿಂದಿನ",
        "current": "ಪ್ರಸ್ತುತ",
        "electricity bill": "ವಿದ್ಯುತ್ ಬಿಲ್",
        "savings": "ಉಳಿತಾಯ",
        "appliance": "ವಿದ್ಯುತ್ ಉಪಕರಣ"
    },

    "Malayalam": {
        "previous bill": "കഴിഞ്ഞ മാസത്തെ വൈദ്യുതി ബിൽ",
        "current bill": "ഈ മാസത്തെ വൈദ്യുതി ബിൽ",
        "energy charges": "വൈദ്യുതി ഉപയോഗത്തിനുള്ള ചെലവ്",
        "consumption charges": "വൈദ്യുതി ഉപയോഗത്തിനുള്ള നിരക്ക്",
        "fixed charges": "സ്ഥിര നിരക്കുകൾ",
        "other charges": "മറ്റ് നിരക്കുകൾ",
        "total amount": "ആകെ തുക",
        "total bill": "ആകെ വൈദ്യുതി ബിൽ",
        "bill amount": "ബിൽ തുക",
        "bill comparison": "വൈദ്യുതി ബിൽ താരതമ്യം",
        "charge changes": "നിരക്കുകളിലെ മാറ്റങ്ങൾ",
        "units consumed": "ഉപയോഗിച്ച വൈദ്യുതി യൂണിറ്റുകൾ",
        "electricity consumption": "വൈദ്യുതി ഉപയോഗം",
        "consumption": "നിങ്ങൾ ഉപയോഗിച്ച വൈദ്യുതി",
        "increase": "വർധനവ്",
        "increased": "വർധിച്ചു",
        "decrease": "കുറവ്",
        "decreased": "കുറഞ്ഞു",
        "changes": "മാറ്റങ്ങൾ",
        "units": "യൂണിറ്റുകൾ",
        "charges": "നിരക്കുകൾ",
        "amount": "തുക",
        "previous": "മുൻ",
        "current": "നിലവിലെ",
        "electricity bill": "വൈദ്യുതി ബിൽ",
        "savings": "ലാഭം",
        "appliance": "വൈദ്യുത ഉപകരണം"
    },

    "Bengali": {
        "previous bill": "আগের মাসের বিদ্যুৎ বিল",
        "current bill": "এই মাসের বিদ্যুৎ বিল",
        "energy charges": "বিদ্যুৎ ব্যবহারের খরচ",
        "consumption charges": "বিদ্যুৎ ব্যবহারের চার্জ",
        "fixed charges": "নির্দিষ্ট চার্জ",
        "other charges": "অন্যান্য চার্জ",
        "total amount": "মোট পরিমাণ",
        "total bill": "মোট বিদ্যুৎ বিল",
        "bill amount": "বিলের পরিমাণ",
        "bill comparison": "বিদ্যুৎ বিলের তুলনা",
        "charge changes": "চার্জের পরিবর্তন",
        "units consumed": "ব্যবহৃত বিদ্যুতের ইউনিট",
        "electricity consumption": "বিদ্যুৎ ব্যবহার",
        "consumption": "আপনার ব্যবহৃত বিদ্যুৎ",
        "increase": "বৃদ্ধি",
        "increased": "বেড়েছে",
        "decrease": "হ্রাস",
        "decreased": "কমেছে",
        "changes": "পরিবর্তন",
        "units": "ইউনিট",
        "charges": "চার্জ",
        "amount": "পরিমাণ",
        "previous": "আগের",
        "current": "বর্তমান",
        "electricity bill": "বিদ্যুৎ বিল",
        "savings": "সঞ্চয়",
        "appliance": "বৈদ্যুতিক যন্ত্র"
    },

    "Marathi": {
        "previous bill": "मागील महिन्याचे वीज बिल",
        "current bill": "या महिन्याचे वीज बिल",
        "energy charges": "वीज वापराचा खर्च",
        "consumption charges": "वीज वापराचे शुल्क",
        "fixed charges": "निश्चित शुल्क",
        "other charges": "इतर शुल्क",
        "total amount": "एकूण रक्कम",
        "total bill": "एकूण वीज बिल",
        "bill amount": "बिलाची रक्कम",
        "bill comparison": "वीज बिलाची तुलना",
        "charge changes": "शुल्कातील बदल",
        "units consumed": "वापरलेले वीज युनिट",
        "electricity consumption": "वीज वापर",
        "consumption": "तुम्ही वापरलेली वीज",
        "increase": "वाढ",
        "increased": "वाढले",
        "decrease": "घट",
        "decreased": "कमी झाले",
        "changes": "बदल",
        "units": "युनिट",
        "charges": "शुल्क",
        "amount": "रक्कम",
        "previous": "मागील",
        "current": "सध्याचे",
        "electricity bill": "वीज बिल",
        "savings": "बचत",
        "appliance": "विद्युत उपकरण"
    },

    "Gujarati": {
        "previous bill": "ગયા મહિનાનું વીજળી બિલ",
        "current bill": "આ મહિનાનું વીજળી બિલ",
        "energy charges": "વીજળી વપરાશનો ખર્ચ",
        "consumption charges": "વીજળી વપરાશનો ચાર્જ",
        "fixed charges": "નિશ્ચિત ચાર્જ",
        "other charges": "અન્ય ચાર્જ",
        "total amount": "કુલ રકમ",
        "total bill": "કુલ વીજળી બિલ",
        "bill amount": "બિલની રકમ",
        "bill comparison": "વીજળી બિલની સરખામણી",
        "charge changes": "ચાર્જમાં ફેરફાર",
        "units consumed": "વપરાયેલા વીજળીના યુનિટ",
        "electricity consumption": "વીજળીનો વપરાશ",
        "consumption": "તમે વાપરેલી વીજળી",
        "increase": "વધારો",
        "increased": "વધ્યો",
        "decrease": "ઘટાડો",
        "decreased": "ઘટ્યો",
        "changes": "ફેરફારો",
        "units": "યુનિટ",
        "charges": "ચાર્જ",
        "amount": "રકમ",
        "previous": "અગાઉનું",
        "current": "વર્તમાન",
        "electricity bill": "વીજળી બિલ",
        "savings": "બચત",
        "appliance": "વીજ ઉપકરણ"
    },

    "Punjabi": {
        "previous bill": "ਪਿਛਲੇ ਮਹੀਨੇ ਦਾ ਬਿਜਲੀ ਬਿੱਲ",
        "current bill": "ਇਸ ਮਹੀਨੇ ਦਾ ਬਿਜਲੀ ਬਿੱਲ",
        "energy charges": "ਬਿਜਲੀ ਦੀ ਵਰਤੋਂ ਦਾ ਖਰਚਾ",
        "consumption charges": "ਬਿਜਲੀ ਦੀ ਵਰਤੋਂ ਦਾ ਖਰਚਾ",
        "fixed charges": "ਨਿਸ਼ਚਿਤ ਖਰਚੇ",
        "other charges": "ਹੋਰ ਖਰਚੇ",
        "total amount": "ਕੁੱਲ ਰਕਮ",
        "total bill": "ਕੁੱਲ ਬਿਜਲੀ ਬਿੱਲ",
        "bill amount": "ਬਿੱਲ ਦੀ ਰਕਮ",
        "bill comparison": "ਬਿਜਲੀ ਬਿੱਲ ਦੀ ਤੁਲਨਾ",
        "charge changes": "ਖਰਚਿਆਂ ਵਿੱਚ ਬਦਲਾਅ",
        "units consumed": "ਵਰਤੇ ਗਏ ਬਿਜਲੀ ਯੂਨਿਟ",
        "electricity consumption": "ਬਿਜਲੀ ਦੀ ਵਰਤੋਂ",
        "consumption": "ਤੁਹਾਡੇ ਵੱਲੋਂ ਵਰਤੀ ਗਈ ਬਿਜਲੀ",
        "increase": "ਵਾਧਾ",
        "increased": "ਵਧਿਆ",
        "decrease": "ਕਮੀ",
        "decreased": "ਘਟਿਆ",
        "changes": "ਬਦਲਾਅ",
        "units": "ਯੂਨਿਟ",
        "charges": "ਖਰਚੇ",
        "amount": "ਰਕਮ",
        "previous": "ਪਿਛਲਾ",
        "current": "ਮੌਜੂਦਾ",
        "electricity bill": "ਬਿਜਲੀ ਬਿੱਲ",
        "savings": "ਬਚਤ",
        "appliance": "ਬਿਜਲੀ ਦਾ ਉਪਕਰਣ"
    },

    "Urdu": {
        "previous bill": "گزشتہ مہینے کا بجلی کا بل",
        "current bill": "اس مہینے کا بجلی کا بل",
        "energy charges": "بجلی کے استعمال کا خرچ",
        "consumption charges": "بجلی کے استعمال کے اخراجات",
        "fixed charges": "مقررہ اخراجات",
        "other charges": "دیگر اخراجات",
        "total amount": "کل رقم",
        "total bill": "کل بجلی کا بل",
        "bill amount": "بل کی رقم",
        "bill comparison": "بجلی کے بل کا موازنہ",
        "charge changes": "اخراجات میں تبدیلی",
        "units consumed": "استعمال کیے گئے بجلی کے یونٹ",
        "electricity consumption": "بجلی کا استعمال",
        "consumption": "آپ کی استعمال کردہ بجلی",
        "increase": "اضافہ",
        "increased": "بڑھ گیا",
        "decrease": "کمی",
        "decreased": "کم ہو گیا",
        "changes": "تبدیلیاں",
        "units": "یونٹ",
        "charges": "اخراجات",
        "amount": "رقم",
        "previous": "پچھلا",
        "current": "موجودہ",
        "electricity bill": "بجلی کا بل",
        "savings": "بچت",
        "appliance": "بجلی کا آلہ"
    }
}


def localize_voice_summary(text, language):
    """
    Replace common English electricity-bill terminology
    with the selected language before speech generation.
    """

    if not isinstance(text, str) or language == "English":
        return text

    translations = VOICE_TERMS.get(language, {})

    # Replace longer phrases first.
    sorted_terms = sorted(
        translations.items(),
        key=lambda item: len(item[0]),
        reverse=True
    )

    result = text

    for english, translated in sorted_terms:
        pattern = re.compile(
            r"(?<!\w)" + re.escape(english) + r"(?!\w)",
            flags=re.IGNORECASE
        )
        result = pattern.sub(lambda match: translated, result)

    return result


# =====================================================
# DESIGN
# =====================================================

st.markdown("""
<style>
.stApp {
    background: #F7F9F5;
    color: #153B38;
}

.block-container {
    max-width: 1150px;
    padding-top: 1.5rem;
    padding-bottom: 5rem;
}

#MainMenu, footer, header {
    visibility: hidden;
}

.brand {
    font-size: 25px;
    font-weight: 800;
    color: #075B59;
    letter-spacing: -1px;
}

.brand span {
    color: #079C71;
}

.stButton > button {
    background: #087E78;
    color: white;
    border: none;
    border-radius: 12px;
    min-height: 45px;
    font-weight: 700;
}

.stButton > button:hover {
    background: #06645F;
    color: white;
}

[data-testid="stMetric"] {
    background: white;
    padding: 17px;
    border: 1px solid #E2EBE5;
    border-radius: 14px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border-color: #E2EBE5;
    border-radius: 16px;
}

div[class*="st-key-home_card_"] {
    height: 220px;
    min-height: 220px;
    box-sizing: border-box;
}

div[class*="st-key-home_card_"] [data-testid="stVerticalBlockBorderWrapper"] {
    height: 220px;
    min-height: 220px;
    box-sizing: border-box;
}

div[class*="st-key-home_card_"] [data-testid="stVerticalBlock"] {
    height: 100%;
    min-height: 220px;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# LOGO
# =====================================================

logo_svg = """
<svg viewBox="0 0 180 180" width="180" height="180"
xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="circleGradient" x1="0" y1="0" x2="1" y2="1">
<stop offset="0%" stop-color="#0A9B83"/>
<stop offset="100%" stop-color="#075B59"/>
</linearGradient>
</defs>
<circle cx="90" cy="90" r="80" fill="#E0F4EB"
stroke="url(#circleGradient)" stroke-width="6"/>
<path d="M38 82 L90 40 L142 82" fill="none"
stroke="#075B59" stroke-width="8" stroke-linecap="round"
stroke-linejoin="round"/>
<path d="M51 77 V132 H129 V77" fill="none"
stroke="#075B59" stroke-width="7" stroke-linejoin="round"/>
<rect x="72" y="91" width="17" height="17" rx="2" fill="#079C71"/>
<rect x="93" y="91" width="17" height="17" rx="2" fill="#079C71"/>
<path d="M100 45 L78 91 H95 L83 126 L116 78 H99 L111 45 Z"
fill="#F6B928" stroke="#FFFFFF" stroke-width="2"/>
<rect x="119" y="96" width="27" height="37" rx="4"
fill="#FFFFFF" stroke="#087E78" stroke-width="3"/>
<path d="M125 106 H140 M125 114 H140 M125 122 H137"
stroke="#087E78" stroke-width="2.5" stroke-linecap="round"/>
<path d="M29 116 Q42 157 91 155 Q130 154 151 126"
fill="none" stroke="#35A86D" stroke-width="5" stroke-linecap="round"/>
</svg>
"""


# =====================================================
# PAGE LOADER
# =====================================================

def load_feature_page(filename):
    page_path = BASE_DIR / "pages" / filename

    spec = importlib.util.spec_from_file_location(
        f"billlens_{filename.replace('.py', '')}",
        page_path
    )

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.render_page()


# =====================================================
# VOICE SUMMARIES
# =====================================================

VOICE_SUMMARIES = {
    "English": {
        "Home": "Welcome to BillLens AI. Understand your electricity bill, compare changes and explore appliance insights.",
        "Comparison": "You are on the electricity bill comparison page. Upload your previous and current bills to compare them.",
        "Insights": "You are on Appliance Insights. Estimate your household appliance electricity consumption.",
        "History": "You are viewing your saved bill comparison history.",
        "Settings": "You are viewing BillLens AI settings."
    },
    "Telugu": {
        "Home": "బిల్ లెన్స్ ఏఐకి స్వాగతం. మీ విద్యుత్ బిల్లును అర్థం చేసుకోండి. మార్పులను పోల్చండి.",
        "Comparison": "మీ విద్యుత్ బిల్లుల పోలిక పేజీకి స్వాగతం. రెండు బిల్లులను అప్‌లోడ్ చేయండి.",
        "Insights": "మీ ఇంటి విద్యుత్ పరికరాల వినియోగాన్ని అంచనా వేయండి.",
        "History": "మీరు గత బిల్లుల పోలికల చరిత్రను చూస్తున్నారు.",
        "Settings": "మీ బిల్ లెన్స్ ఏఐ సెట్టింగ్‌లను చూస్తున్నారు."
    },
    "Hindi": {
        "Home": "बिललेंस एआई में आपका स्वागत है। अपना बिजली बिल समझें और बदलावों की तुलना करें।",
        "Comparison": "अपने पिछले और वर्तमान बिजली बिल की तुलना करने के लिए दोनों बिल अपलोड करें।",
        "Insights": "अपने घरेलू उपकरणों की बिजली खपत का अनुमान लगाएं।",
        "History": "आप अपने पिछले बिल तुलना का इतिहास देख रहे हैं।",
        "Settings": "आप बिललेंस एआई की सेटिंग देख रहे हैं।"
    },
    "Tamil": {
        "Home": "பில்லென்ஸ் ஏஐக்கு வரவேற்கிறோம். உங்கள் மின்சார கட்டணத்தைப் புரிந்துகொண்டு மாற்றங்களை ஒப்பிடுங்கள்.",
        "Comparison": "உங்கள் முந்தைய மற்றும் தற்போதைய மின்சார கட்டணங்களை பதிவேற்றவும்.",
        "Insights": "உங்கள் வீட்டு மின்சாதனங்களின் மின்சார பயன்பாட்டை மதிப்பிடுங்கள்.",
        "History": "உங்கள் முந்தைய கட்டண ஒப்பீடுகளைப் பார்க்கிறீர்கள்.",
        "Settings": "பில்லென்ஸ் ஏஐ அமைப்புகளைப் பார்க்கிறீர்கள்."
    },
    "Kannada": {
        "Home": "ಬಿಲ್‌ಲೆನ್ಸ್ ಎಐಗೆ ಸ್ವಾಗತ. ನಿಮ್ಮ ವಿದ್ಯುತ್ ಬಿಲ್ ಅರ್ಥಮಾಡಿಕೊಳ್ಳಿ ಮತ್ತು ಬದಲಾವಣೆಗಳನ್ನು ಹೋಲಿಕೆ ಮಾಡಿ.",
        "Comparison": "ನಿಮ್ಮ ಹಿಂದಿನ ಮತ್ತು ಪ್ರಸ್ತುತ ವಿದ್ಯುತ್ ಬಿಲ್‌ಗಳನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
        "Insights": "ನಿಮ್ಮ ಮನೆಯ ಉಪಕರಣಗಳ ವಿದ್ಯುತ್ ಬಳಕೆಯನ್ನು ಅಂದಾಜಿಸಿ.",
        "History": "ನಿಮ್ಮ ಹಿಂದಿನ ಬಿಲ್ ಹೋಲಿಕೆಗಳನ್ನು ವೀಕ್ಷಿಸುತ್ತಿದ್ದೀರಿ.",
        "Settings": "ಬಿಲ್‌ಲೆನ್ಸ್ ಎಐ ಸೆಟ್ಟಿಂಗ್‌ಗಳನ್ನು ವೀಕ್ಷಿಸುತ್ತಿದ್ದೀರಿ."
    },
    "Malayalam": {
        "Home": "ബിൽലെൻസ് എഐയിലേക്ക് സ്വാഗതം. നിങ്ങളുടെ വൈദ്യുതി ബിൽ മനസ്സിലാക്കി മാറ്റങ്ങൾ താരതമ്യം ചെയ്യുക.",
        "Comparison": "മുൻകാലത്തെയും നിലവിലെ വൈദ്യുതി ബില്ലുകളും അപ്‌ലോഡ് ചെയ്യുക.",
        "Insights": "നിങ്ങളുടെ വീട്ടുപകരണങ്ങളുടെ വൈദ്യുതി ഉപയോഗം കണക്കാക്കുക.",
        "History": "നിങ്ങളുടെ മുൻ ബിൽ താരതമ്യങ്ങൾ കാണുന്നു.",
        "Settings": "ബിൽലെൻസ് എഐ ക്രമീകരണങ്ങൾ കാണുന്നു."
    },
    "Bengali": {
        "Home": "বিললেন্স এআই-তে স্বাগতম। আপনার বিদ্যুৎ বিল বুঝুন এবং পরিবর্তন তুলনা করুন।",
        "Comparison": "আপনার আগের এবং বর্তমান বিদ্যুৎ বিল আপলোড করুন।",
        "Insights": "আপনার বাড়ির যন্ত্রপাতির বিদ্যুৎ ব্যবহার অনুমান করুন।",
        "History": "আপনার আগের বিল তুলনার ইতিহাস দেখছেন।",
        "Settings": "বিললেন্স এআই সেটিংস দেখছেন।"
    },
    "Marathi": {
        "Home": "बिललेन्स एआयमध्ये स्वागत आहे. तुमचे वीज बिल समजून घ्या आणि बदलांची तुलना करा.",
        "Comparison": "तुमची मागील आणि सध्याची वीज बिले अपलोड करा.",
        "Insights": "तुमच्या घरगुती उपकरणांचा वीज वापर अंदाजित करा.",
        "History": "तुम्ही मागील बिल तुलनेचा इतिहास पाहत आहात.",
        "Settings": "तुम्ही बिललेन्स एआय सेटिंग्ज पाहत आहात."
    },
    "Gujarati": {
        "Home": "બિલલેન્સ એઆઈમાં આપનું સ્વાગત છે. તમારું વીજળી બિલ સમજો અને ફેરફારોની સરખામણી કરો.",
        "Comparison": "તમારા અગાઉના અને વર્તમાન વીજળી બિલ અપલોડ કરો.",
        "Insights": "તમારા ઘરનાં ઉપકરણોના વીજ વપરાશનો અંદાજ લગાવો.",
        "History": "તમે અગાઉની બિલ સરખામણીનો ઇતિહાસ જોઈ રહ્યા છો.",
        "Settings": "તમે બિલલેન્સ એઆઈ સેટિંગ્સ જોઈ રહ્યા છો."
    },
    "Punjabi": {
        "Home": "ਬਿਲਲੈਂਸ ਏਆਈ ਵਿੱਚ ਤੁਹਾਡਾ ਸਵਾਗਤ ਹੈ। ਆਪਣਾ ਬਿਜਲੀ ਬਿੱਲ ਸਮਝੋ ਅਤੇ ਬਦਲਾਅ ਦੀ ਤੁਲਨਾ ਕਰੋ।",
        "Comparison": "ਆਪਣੇ ਪਿਛਲੇ ਅਤੇ ਮੌਜੂਦਾ ਬਿਜਲੀ ਬਿੱਲ ਅੱਪਲੋਡ ਕਰੋ।",
        "Insights": "ਆਪਣੇ ਘਰੇਲੂ ਉਪਕਰਣਾਂ ਦੀ ਬਿਜਲੀ ਵਰਤੋਂ ਦਾ ਅੰਦਾਜ਼ਾ ਲਗਾਓ।",
        "History": "ਤੁਸੀਂ ਪਿਛਲੇ ਬਿੱਲਾਂ ਦੀ ਤੁਲਨਾ ਦਾ ਇਤਿਹਾਸ ਦੇਖ ਰਹੇ ਹੋ।",
        "Settings": "ਤੁਸੀਂ ਬਿਲਲੈਂਸ ਏਆਈ ਸੈਟਿੰਗਾਂ ਦੇਖ ਰਹੇ ਹੋ।"
    },
    "Urdu": {
        "Home": "بل لینس اے آئی میں خوش آمدید۔ اپنا بجلی کا بل سمجھیں اور تبدیلیوں کا موازنہ کریں۔",
        "Comparison": "اپنے پچھلے اور موجودہ بجلی کے بل اپ لوڈ کریں۔",
        "Insights": "اپنے گھریلو آلات کے بجلی کے استعمال کا اندازہ لگائیں۔",
        "History": "آپ اپنے سابقہ بلوں کے موازنہ کی تاریخ دیکھ رہے ہیں۔",
        "Settings": "آپ بل لینس اے آئی کی ترتیبات دیکھ رہے ہیں۔"
    }
}


# =====================================================
# VOICE PLAYBACK
# =====================================================

def render_voice(page):

    if not st.session_state.voice_enabled:
        return

    language = st.session_state.language

    summaries = st.session_state.get("voice_summaries", {})
    custom_summary = (
        summaries.get(page)
        if isinstance(summaries, dict)
        else None
    )

    if not custom_summary and page == "Comparison":
        custom_summary = st.session_state.get(
            "comparison_voice_summary"
        )

    default_summary = VOICE_SUMMARIES.get(
        language,
        VOICE_SUMMARIES["English"]
    ).get(
        page,
        VOICE_SUMMARIES["English"]["Home"]
    )

    summary = (
        custom_summary.strip()
        if isinstance(custom_summary, str) and custom_summary.strip()
        else default_summary
    )

    # Translate common English bill terminology.
    # Numbers and currency values remain unchanged.
    spoken_summary = localize_voice_summary(
        summary,
        language
    )

    # Regenerate if page, language, or spoken content changes.
    if (
        st.session_state.voice_page != page
        or st.session_state.voice_audio_text != spoken_summary
    ):
        st.session_state.voice_audio = None
        st.session_state.voice_error = None

        try:
            st.session_state.voice_audio = generate_speech(
                spoken_summary,
                language
            )

            st.session_state.voice_page = page
            st.session_state.voice_audio_text = spoken_summary

        except Exception:
            st.session_state.voice_error = (
                "Voice playback is unavailable. "
                "Check your internet connection."
            )

    if st.session_state.voice_error:
        st.warning(st.session_state.voice_error)

    if st.session_state.voice_audio:
        st.audio(
            st.session_state.voice_audio,
            format="audio/mp3",
            autoplay=True
        )


# =====================================================
# WELCOME SCREEN
# =====================================================

if st.session_state.onboarding_step == "welcome":

    components.html(
        f"""
        <html>
        <body style="margin:0;background:transparent;font-family:Arial">
        <div style="background:linear-gradient(145deg,#fff,#EAF6EF);
        border:1px solid #D8EAE0;border-radius:28px;padding:30px 20px;
        text-align:center;box-shadow:0 12px 40px rgba(13,76,65,.07)">
        {logo_svg}
        <h1 style="font-size:45px;color:#073F40;margin:8px">
        BillLens <span style="color:#079C71">AI</span></h1>
        <p style="color:#087E78;font-weight:bold;letter-spacing:3px">
        UNDERSTAND · COMPARE · SAVE</p>
        <h2 style="color:#174B43;font-style:italic">
        “Every unit counts. Every rupee matters.”</h2>
        <p style="color:#5A7169;line-height:1.7">
        See what changed. Understand your bill.<br>
        Make informed energy choices.</p>
        <div style="display:flex;justify-content:center;gap:12px;
        flex-wrap:wrap;margin-top:25px">
        <div style="background:white;padding:18px;border-radius:15px">
        📄 Compare Bills</div>
        <div style="background:white;padding:18px;border-radius:15px">
        💡 Understand Changes</div>
        <div style="background:white;padding:18px;border-radius:15px">
        🌱 Discover Savings</div>
        </div>
        <p style="color:#087E78;font-weight:bold;margin-top:25px">
        SMARTER DECISIONS. LOWER BILLS.</p>
        </div>
        </body>
        </html>
        """,
        height=510,
        scrolling=False
    )

    left, middle, right = st.columns([1, 2, 1])

    with middle:
        if st.button("Get Started →", use_container_width=True):
            st.session_state.onboarding_step = "language"
            st.rerun()

    st.stop()


# =====================================================
# LANGUAGE SELECTION
# =====================================================

if st.session_state.onboarding_step == "language":

    st.markdown(
        '<div class="brand">⚡ BillLens <span>AI</span></div>',
        unsafe_allow_html=True
    )

    st.title("Choose your language")

    language_names = list(LANGUAGES.values())

    selected_label = st.selectbox(
        "Preferred language",
        language_names,
        index=language_names.index(
            LANGUAGES[st.session_state.language]
        )
    )

    selected_language = next(
        key for key, value in LANGUAGES.items()
        if value == selected_label
    )

    if st.button("Continue →", use_container_width=True):
        st.session_state.language = selected_language
        st.session_state.onboarding_step = "dashboard"
        st.session_state.current_page = "Home"
        st.rerun()

    st.stop()


# =====================================================
# TOP BAR
# =====================================================

top1, top2, top3 = st.columns([6, 1, 1])

with top1:
    st.markdown(
        '<div class="brand">⚡ BillLens <span>AI</span></div>',
        unsafe_allow_html=True
    )

with top2:
    icon = "🔊" if st.session_state.voice_enabled else "🔇"

    if st.button(
        icon,
        help="Toggle read-aloud",
        use_container_width=True
    ):
        st.session_state.voice_enabled = (
            not st.session_state.voice_enabled
        )
        st.session_state.voice_audio = None
        st.session_state.voice_page = None
        st.session_state.voice_audio_text = None
        st.session_state.voice_error = None
        st.rerun()

with top3:
    if st.button(
        "⚙️",
        help="Settings",
        use_container_width=True
    ):
        st.session_state.current_page = "Settings"
        st.rerun()


# =====================================================
# NAVIGATION
# =====================================================

pages = ["Home", "Comparison", "Insights", "History"]

nav_labels = {
    "Home": "🏠 Home",
    "Comparison": "📊 Compare",
    "Insights": "💡 Insights",
    "History": "🕘 History"
}

nav_cols = st.columns(4)

for index, page in enumerate(pages):
    with nav_cols[index]:

        if st.button(
            nav_labels[page],
            key=f"nav_{page}",
            use_container_width=True,
            type=(
                "primary"
                if st.session_state.current_page == page
                else "secondary"
            )
        ):
            st.session_state.current_page = page
            st.session_state.voice_audio = None
            st.session_state.voice_page = None
            st.session_state.voice_audio_text = None
            st.rerun()

st.divider()


# =====================================================
# CURRENT PAGE
# =====================================================

current_page = st.session_state.current_page


# =====================================================
# HOME
# =====================================================

if current_page == "Home":

    st.title("Your Electricity Overview")

    st.caption(
        "Understand your electricity bill. "
        "Discover what changed. Make smarter energy decisions."
    )

    st.subheader("Explore BillLens AI")

    c1, c2 = st.columns(2)

    with c1:
        with st.container(
            border=True,
            key="home_card_compare"
        ):
            st.subheader("📊 Bill Comparison")

            st.write(
                "Compare two electricity bills, identify changes "
                "and understand charge differences."
            )

            if st.button(
                "Compare bills →",
                key="home_compare",
                use_container_width=True
            ):
                st.session_state.current_page = "Comparison"
                st.session_state.voice_page = None
                st.session_state.voice_audio_text = None
                st.rerun()

    with c2:
        with st.container(
            border=True,
            key="home_card_insights"
        ):
            st.subheader("💡 Appliance Insights")

            st.write(
                "Estimate household appliance consumption "
                "and explore electricity costs."
            )

            if st.button(
                "Explore appliances →",
                key="home_insights",
                use_container_width=True
            ):
                st.session_state.current_page = "Insights"
                st.session_state.voice_page = None
                st.session_state.voice_audio_text = None
                st.rerun()

    c3, c4 = st.columns(2)

    with c3:
        with st.container(
            border=True,
            key="home_card_history"
        ):
            st.subheader("🕘 Bill History")

            st.write(
                "Review your saved bill comparisons."
            )

            if st.button(
                "View history →",
                key="home_history",
                use_container_width=True
            ):
                st.session_state.current_page = "History"
                st.session_state.voice_page = None
                st.session_state.voice_audio_text = None
                st.rerun()

    with c4:
        with st.container(
            border=True,
            key="home_card_settings"
        ):
            st.subheader("⚙️ Settings")

            st.write(
                "Manage your language and read-aloud preference."
            )

            if st.button(
                "Open settings →",
                key="home_settings",
                use_container_width=True
            ):
                st.session_state.current_page = "Settings"
                st.session_state.voice_page = None
                st.session_state.voice_audio_text = None
                st.rerun()

    render_voice(current_page)


# =====================================================
# COMPARISON
# =====================================================

elif current_page == "Comparison":

    load_feature_page("1_Bill_Comparison.py")


# =====================================================
# APPLIANCE INSIGHTS
# =====================================================

elif current_page == "Insights":

    load_feature_page("2_Appliance_Insights.py")
    render_voice(current_page)


# =====================================================
# BILL HISTORY
# =====================================================

elif current_page == "History":

    st.title("🕘 Bill Comparison History")

    history = get_history()

    if history:

        st.write(f"Saved comparisons: {len(history)}")

        st.dataframe(
            [
                {
                    "Date": item["created_at"],
                    "Previous bill": (
                        f"₹{item['previous_amount']:,.2f}"
                        if item["previous_amount"] is not None
                        else "—"
                    ),
                    "Current bill": (
                        f"₹{item['current_amount']:,.2f}"
                        if item["current_amount"] is not None
                        else "—"
                    ),
                    "Bill change": (
                        f"₹{item['amount_change']:+,.2f}"
                        if item["amount_change"] is not None
                        else "—"
                    ),
                    "Previous units": item["previous_units"],
                    "Current units": item["current_units"],
                    "Unit change": item["units_change"]
                }
                for item in history
            ],
            use_container_width=True,
            hide_index=True
        )

        if st.button("Clear comparison history"):
            clear_history()
            st.rerun()

    else:

        st.info(
            "No saved comparisons yet. Compare two electricity bills "
            "to see your history here."
        )

    render_voice(current_page)


# =====================================================
# SETTINGS
# =====================================================

elif current_page == "Settings":

    st.title("⚙️ Settings")

    st.subheader("Language")

    language_labels = list(LANGUAGES.values())
    current_label = LANGUAGES[st.session_state.language]

    chosen_label = st.selectbox(
        "Choose your preferred language",
        language_labels,
        index=language_labels.index(current_label),
        key="settings_language"
    )

    chosen_language = next(
        key for key, value in LANGUAGES.items()
        if value == chosen_label
    )

    if chosen_language != st.session_state.language:

        st.session_state.language = chosen_language
        st.session_state.voice_audio = None
        st.session_state.voice_page = None
        st.session_state.voice_audio_text = None
        st.rerun()

    st.divider()

    st.subheader("Read-aloud assistance")

    voice_choice = st.toggle(
        "Enable voice assistance",
        value=st.session_state.voice_enabled
    )

    if voice_choice != st.session_state.voice_enabled:

        st.session_state.voice_enabled = voice_choice
        st.session_state.voice_audio = None
        st.session_state.voice_page = None
        st.session_state.voice_audio_text = None
        st.rerun()

    st.caption(
        "Voice generation uses an internet connection. "
        "Only short page summaries are sent for speech generation."
    )

    render_voice(current_page)


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "BillLens AI | AI for Everyday India | "
    "Understand · Compare · Save"
)
