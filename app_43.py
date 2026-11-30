import streamlit as st
import tensorflow as tf
import numpy as np
import pandas as pd
import json
import hashlib
import streamlit.components.v1 as components

from PIL import Image
from datetime import date
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from database import create_database, save_food, get_food_history


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="FoodAI | Smart Food Recognition",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

create_database()


# ==========================================
# CHEF FOODIE - ANIMATED AI ASSISTANT
# Chef stays in one fixed position below HERO
# ==========================================

def speak_text(text, announcement_id, placeholder=None):

    # Prevent repeated announcements during Streamlit reruns
    if st.session_state.get("last_voice_id") == announcement_id:
        return

    st.session_state["last_voice_id"] = announcement_id

    safe_text = json.dumps(str(text))

    chef_html = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="UTF-8">

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            padding: 8px;
            font-family: Arial, sans-serif;
            background: transparent;
            overflow: hidden;
        }

        .chef-container {
            width: 100%;
            min-height: 285px;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 20px;
            background: linear-gradient(135deg, #fff3e8, #ffe1c8);
            border: 2px solid #f4a36c;
            border-radius: 22px;
            padding: 12px;
            overflow: hidden;
        }

        .chef-area {
            width: 190px;
            min-width: 150px;
            display: flex;
            justify-content: center;
            align-items: center;
        }

        .chef-svg {
            width: 180px;
            height: 245px;
            overflow: visible;
        }

        .chef-body {
            transform-origin: 100px 220px;
            animation: breathe 2.5s ease-in-out infinite;
        }

        .chef-container.speaking .chef-body {
            animation: bounce 0.6s ease-in-out infinite alternate;
        }

        .chef-container.speaking .mouth {
            animation: talking 0.16s ease-in-out infinite alternate;
            transform-box: fill-box;
            transform-origin: center;
        }

        .left-arm {
            transform-origin: 62px 145px;
        }

        .right-arm {
            transform-origin: 138px 145px;
        }

        .chef-container.speaking .left-arm {
            animation: explain 0.7s ease-in-out infinite alternate;
        }

        .chef-container.speaking .right-arm {
            animation: explain 0.7s ease-in-out infinite alternate-reverse;
        }

        .chef-container.waving .right-arm {
            animation: wave 0.5s ease-in-out infinite alternate;
        }

        .chef-container.waving .left-arm {
            animation: explain 1s ease-in-out infinite alternate;
        }

        .chef-container.speaking .eyes {
            animation: blink 3s infinite;
        }

        .chef-message {
            flex: 1;
            min-width: 0;
            background: white;
            padding: 17px;
            border-radius: 18px;
            border: 2px solid #ffd0aa;
            box-shadow: 0 4px 12px rgba(120, 65, 25, 0.08);
            position: relative;
        }

        .chef-message:before {
            content: "";
            position: absolute;
            left: -11px;
            top: 45px;
            width: 20px;
            height: 20px;
            background: white;
            border-left: 2px solid #ffd0aa;
            border-bottom: 2px solid #ffd0aa;
            transform: rotate(45deg);
        }

        .chef-name {
            color: #e65d22;
            font-size: 19px;
            font-weight: 800;
            margin-bottom: 8px;
        }

        .chef-text {
            color: #503325;
            font-size: 14px;
            line-height: 1.6;
            overflow-wrap: anywhere;
        }

        .chef-status {
            color: #d66a2d;
            font-size: 12px;
            font-weight: bold;
            margin-top: 12px;
        }

        .chef-status span {
            display: inline-block;
            width: 6px;
            height: 6px;
            background: #f47b35;
            border-radius: 50%;
            margin-right: 4px;
            animation: pulse 1s infinite alternate;
        }

        @keyframes breathe {
            from { transform: translateY(0); }
            to { transform: translateY(-4px); }
        }

        @keyframes bounce {
            from { transform: translateY(0) rotate(-1deg); }
            to { transform: translateY(-5px) rotate(1deg); }
        }

        @keyframes talking {
            from { transform: scaleY(0.4); }
            to { transform: scaleY(2.2); }
        }

        @keyframes explain {
            from { transform: rotate(-5deg); }
            to { transform: rotate(18deg); }
        }

        @keyframes wave {
            from { transform: rotate(-25deg); }
            to { transform: rotate(35deg); }
        }

        @keyframes blink {
            0%, 45%, 50%, 100% { opacity: 1; }
            47% { opacity: 0.1; }
        }

        @keyframes pulse {
            from { opacity: 0.3; }
            to { opacity: 1; }
        }

        @media(max-width: 500px) {
            .chef-container {
                gap: 5px;
                padding: 8px;
            }

            .chef-area {
                width: 125px;
                min-width: 110px;
            }

            .chef-svg {
                width: 125px;
                height: 190px;
            }

            .chef-message {
                padding: 10px;
            }

            .chef-name {
                font-size: 16px;
            }

            .chef-text {
                font-size: 12px;
            }
        }
    </style>
    </head>

    <body>

    <div class="chef-container waving" id="chef">

        <div class="chef-area">

            <svg class="chef-svg" viewBox="0 0 200 260"
                 xmlns="http://www.w3.org/2000/svg">

                <!-- Chef hat -->
                <ellipse cx="100" cy="55" rx="43" ry="12"
                         fill="#e8e8e8"/>

                <path d="M60 53
                         C43 30 61 12 79 22
                         C78 -2 115 -3 120 22
                         C143 10 163 32 140 54 Z"
                      fill="#ffffff"
                      stroke="#d7d7d7"
                      stroke-width="3"/>

                <rect x="61" y="49" width="78" height="17"
                      rx="7" fill="#ffffff"
                      stroke="#d7d7d7" stroke-width="2"/>

                <!-- Body -->
                <g class="chef-body">

                    <path d="M65 126 Q100 105 135 126
                             L153 225 Q100 244 47 225 Z"
                          fill="#ffffff"
                          stroke="#d9d9d9"
                          stroke-width="3"/>

                    <path d="M83 125 L100 145 L117 125"
                          fill="#e85d25"/>

                    <!-- Buttons -->
                    <circle cx="100" cy="165" r="4" fill="#e85d25"/>
                    <circle cx="100" cy="185" r="4" fill="#e85d25"/>
                    <circle cx="100" cy="205" r="4" fill="#e85d25"/>

                    <!-- Neck -->
                    <rect x="87" y="105" width="26" height="28"
                          rx="8" fill="#f5b98e"/>

                    <!-- Face -->
                    <ellipse cx="100" cy="87" rx="39" ry="43"
                             fill="#f5bd91"
                             stroke="#d99b72"
                             stroke-width="2"/>

                    <!-- Hair -->
                    <path d="M62 76 Q65 39 102 43
                             Q137 40 139 76
                             Q122 55 100 58
                             Q80 55 62 76"
                          fill="#493025"/>

                    <!-- Eyes -->
                    <g class="eyes">
                        <ellipse cx="85" cy="86" rx="4" ry="6"
                                 fill="#38231b"/>
                        <ellipse cx="115" cy="86" rx="4" ry="6"
                                 fill="#38231b"/>
                    </g>

                    <!-- Eyebrows -->
                    <path d="M77 76 Q85 70 93 76"
                          stroke="#493025" stroke-width="3"
                          fill="none" stroke-linecap="round"/>

                    <path d="M107 76 Q115 70 123 76"
                          stroke="#493025" stroke-width="3"
                          fill="none" stroke-linecap="round"/>

                    <!-- Nose -->
                    <path d="M97 91 Q91 103 101 103"
                          stroke="#d38e66"
                          stroke-width="2"
                          fill="none"
                          stroke-linecap="round"/>

                    <!-- Mouth -->
                    <ellipse class="mouth"
                             cx="100" cy="113"
                             rx="8" ry="2.5"
                             fill="#8b302b"/>

                    <!-- Cheeks -->
                    <circle cx="73" cy="105" r="7"
                            fill="#ee9683" opacity="0.45"/>

                    <circle cx="127" cy="105" r="7"
                            fill="#ee9683" opacity="0.45"/>

                </g>

                <!-- Left arm -->
                <g class="left-arm">
                    <path d="M60 140 Q35 150 38 180"
                          stroke="#f5bd91"
                          stroke-width="15"
                          fill="none"
                          stroke-linecap="round"/>

                    <circle cx="38" cy="183" r="11"
                            fill="#f5bd91"/>
                </g>

                <!-- Right arm -->
                <g class="right-arm">
                    <path d="M140 140 Q165 150 164 180"
                          stroke="#f5bd91"
                          stroke-width="15"
                          fill="none"
                          stroke-linecap="round"/>

                    <circle cx="164" cy="183" r="11"
                            fill="#f5bd91"/>

                    <!-- Fingers -->
                    <path d="M158 176 L153 166
                             M164 174 L164 162
                             M170 176 L176 166"
                          stroke="#f5bd91"
                          stroke-width="5"
                          stroke-linecap="round"/>
                </g>

                <!-- Shoes -->
                <ellipse cx="75" cy="233" rx="23" ry="9"
                         fill="#493025"/>
                <ellipse cx="125" cy="233" rx="23" ry="9"
                         fill="#493025"/>

                <!-- Chef badge -->
                <circle cx="120" cy="155" r="10"
                        fill="#f47b35"/>
                <text x="120" y="159" text-anchor="middle"
                      font-size="11" fill="white">★</text>

            </svg>

        </div>

        <div class="chef-message">

            <div class="chef-name">👨‍🍳 Chef Foodie</div>

            <div class="chef-text" id="chefText">
                Hello! I am Chef Foodie.
            </div>

            <div class="chef-status" id="chefStatus">
                <span></span> Ready to help you!
            </div>

        </div>

    </div>

    <script>
    (() => {

        const chef = document.getElementById("chef");
        const chefText = document.getElementById("chefText");
        const chefStatus = document.getElementById("chefStatus");

        const speechText = __SPEECH_TEXT__;

        chefText.textContent = speechText;

        if (!("speechSynthesis" in window)) {
            chefStatus.textContent = "Voice is not supported by this browser.";
            return;
        }

        const message = new SpeechSynthesisUtterance(speechText);

        message.lang = "en-IN";
        message.rate = 0.9;
        message.pitch = 1.05;
        message.volume = 1;

        message.onstart = function() {
            chef.classList.remove("waving");
            chef.classList.add("speaking");
            chefStatus.textContent = "🔊 Chef Foodie is speaking...";
        };

        message.onend = function() {
            chef.classList.remove("speaking");
            chef.classList.add("waving");
            chefStatus.textContent = "👋 Ready for your next food scan!";
        };

        message.onerror = function() {
            chef.classList.remove("speaking");
            chef.classList.add("waving");
            chefStatus.textContent = "Voice playback unavailable.";
        };

        function startSpeaking() {

            window.speechSynthesis.cancel();

            const voices = window.speechSynthesis.getVoices();

            const indianVoice = voices.find(
                voice => voice.lang.toLowerCase() === "en-in"
            );

            if (indianVoice) {
                message.voice = indianVoice;
            }

            window.speechSynthesis.speak(message);
        }

        if (window.speechSynthesis.getVoices().length > 0) {
            startSpeaking();
        } else {

            window.speechSynthesis.onvoiceschanged = function() {
                startSpeaking();
                window.speechSynthesis.onvoiceschanged = null;
            };

            // Fallback if the browser does not fire onvoiceschanged
            setTimeout(function() {
                if (window.speechSynthesis.getVoices().length > 0) {
                    startSpeaking();
                }
            }, 1000);
        }

    })();
    </script>

    </body>
    </html>
    """

    chef_html = chef_html.replace("__SPEECH_TEXT__", safe_text)

    # Render the chef inside the fixed placeholder near the top of the page.
    if placeholder is not None:
        with placeholder.container():
            components.html(
                chef_html,
                height=310,
                scrolling=False
            )
    else:
        components.html(
            chef_html,
            height=310,
            scrolling=False
        )


# ==========================================
# CUSTOM FOOD THEME
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Poppins', sans-serif;
}

.stApp {
    background: #FFF9F0;
}

[data-testid="stHeader"] {
    background: rgba(255,249,240,0.9);
}

[data-testid="stSidebar"] {
    background: #3B2419;
}

[data-testid="stSidebar"] * {
    color: #FFF8EE !important;
}

.main-title {
    font-size: 42px;
    font-weight: 800;
    color: #3B2419;
    margin-bottom: 0;
}

.subtitle {
    color: #856B5B;
    font-size: 16px;
    margin-bottom: 20px;
}

.hero {
    background: linear-gradient(120deg, #F47B35, #E95D27);
    padding: 32px;
    border-radius: 22px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 8px 25px rgba(180, 85, 30, 0.15);
}

.hero h1 {
    color: white;
    font-size: 34px;
    font-weight: 800;
    margin: 0;
}

.hero p {
    color: #FFF2E7;
    font-size: 15px;
    margin-bottom: 0;
}

.section-heading {
    color: #3B2419;
    font-size: 24px;
    font-weight: 700;
    margin-top: 15px;
}

.info-card {
    background: #FFFFFF;
    border: 1px solid #F2E4D6;
    border-radius: 18px;
    padding: 20px;
    margin-bottom: 15px;
}

.food-result {
    background: #FFF0E5;
    border-left: 5px solid #F47B35;
    padding: 20px;
    border-radius: 14px;
    margin: 15px 0;
}

.food-result h2 {
    color: #3B2419;
    margin: 0;
}

.small-muted {
    color: #856B5B;
    font-size: 13px;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #F0E2D4;
    padding: 18px;
    border-radius: 16px;
    box-shadow: 0 3px 12px rgba(70,40,20,0.04);
}

div[data-testid="stMetricLabel"] {
    color: #856B5B;
}

div[data-testid="stMetricValue"] {
    color: #E96A2C;
    font-weight: 700;
}

.stButton > button {
    background: #F47B35;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 10px 22px;
    font-weight: 600;
}

.stButton > button:hover {
    background: #D95720;
    color: white;
    border: none;
}

[data-testid="stFileUploader"] {
    background: #FFFFFF;
    border: 2px dashed #F0B58E;
    border-radius: 15px;
    padding: 15px;
}

.stSelectbox, .stNumberInput {
    background: #FFFFFF;
}

hr {
    border-color: #F0E2D4;
}

.footer {
    text-align: center;
    color: #927968;
    padding: 20px;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("# 🍽️ FoodAI")
    st.caption("SMART FOOD RECOGNITION")
    st.divider()

    st.markdown("### 🧠 AI Food Scanner")
    st.write("Identify Indian and popular food using artificial intelligence.")

    st.markdown("### ✨ Features")
    st.write("📸 Food image scanning")
    st.write("🤖 AI food prediction")
    st.write("🥗 Nutrition estimation")
    st.write("🔊 Voice output")
    st.write("📊 Daily nutrition tracking")
    st.write("💾 Food history")

    st.divider()

    st.markdown("### 🍛 Food Categories")
    st.metric("Available Categories", "43")

    with st.expander("View all food categories"):
        st.write("""
        Aloo Gobi, Aloo Masala, Bhindi Masala,
        Biryani, Burger, Butter Naan, Chai,
        Chapati, Chicken Curry, Chole,
        Chole Bhature, Coconut Chutney,
        Dal Makhani, Dhokla, Dum Aloo,
        Fish Curry, Fried Rice, Ghevar,
        Green Chutney, Gulab Jamun, Idli,
        Jalebi, Kaathi Rolls, Kadai Paneer,
        Kebab, Kheer, Kulfi, Lassi,
        Masala Dosa, Modak, Momos,
        Mutton Curry, Paani Puri, Pakode,
        Palak Paneer, Pav Bhaji, Pizza,
        Poha, Rajma Curry, Ras Malai,
        Samosa, Shahi Paneer, White Rice.
        """)

    st.divider()
    st.caption("Powered by TensorFlow + Streamlit")


# ==========================================
# HERO SECTION
# ==========================================

st.markdown("""
<div class="hero">
    <h1>🍲 Welcome to FoodAI</h1>
    <p>Your smart food companion. Scan food, discover what is on your plate,
    and explore its estimated nutritional value.</p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# FIXED CHEF FOODIE POSITION
# Chef is displayed here and updated in-place
# ==========================================

chef_slot = st.empty()

speak_text(
    "Hello! Welcome to Food AI. "
    "I am Chef Foodie, your personal food assistant. "
    "Upload a food photograph or use your camera. "
    "I will help identify your food and explain its estimated nutrition. "
    "Let's get cooking!",
    "chef_foodie_welcome",
    chef_slot
)


st.markdown(
    "<p class='main-title'>Discover What's on Your Plate</p>",
    unsafe_allow_html=True
)

st.markdown(
    "<p class='subtitle'>Upload a food photo or use your camera to let AI identify it.</p>",
    unsafe_allow_html=True
)


# ==========================================
# LOAD AI MODEL
# ==========================================

@st.cache_resource
def load_model():
    return tf.keras.models.load_model(
        "model/food_model_43.keras",
        compile=False,
        safe_mode=False,
        custom_objects={
            "preprocess_input": preprocess_input
        }
    )


@st.cache_data
def load_class_names():
    with open("model/class_names_43.txt", "r") as file:
        return file.read().splitlines()


try:

    model = load_model()
    class_names = load_class_names()

    if len(class_names) != model.output_shape[-1]:
        st.error("Model output count does not match the class names file.")
        st.stop()

except Exception as e:

    st.error(f"Could not load AI model: {e}")
    st.stop()


# ==========================================
# NUTRITION DATABASE
# APPROXIMATE VALUES PER 100 GRAMS
# ==========================================

nutrition = {
    "aloo_gobi": {"calories": 100, "protein": 3, "carbs": 12, "fat": 5},
    "aloo_masala": {"calories": 130, "protein": 2, "carbs": 18, "fat": 6},
    "bhindi_masala": {"calories": 110, "protein": 3, "carbs": 10, "fat": 7},
    "biryani": {"calories": 150, "protein": 5, "carbs": 25, "fat": 4},
    "burger": {"calories": 295, "protein": 17, "carbs": 24, "fat": 14},
    "butter_naan": {"calories": 310, "protein": 9, "carbs": 50, "fat": 8},
    "chai": {"calories": 45, "protein": 1, "carbs": 7, "fat": 2},
    "chapati": {"calories": 297, "protein": 9, "carbs": 50, "fat": 7},
    "chicken_curry": {"calories": 150, "protein": 15, "carbs": 5, "fat": 8},
    "chole": {"calories": 160, "protein": 8, "carbs": 22, "fat": 5},
    "chole_bhature": {"calories": 300, "protein": 8, "carbs": 35, "fat": 14},
    "coconut_chutney": {"calories": 250, "protein": 3, "carbs": 10, "fat": 23},
    "dal_makhani": {"calories": 180, "protein": 7, "carbs": 16, "fat": 9},
    "dhokla": {"calories": 160, "protein": 6, "carbs": 22, "fat": 5},
    "dum_aloo": {"calories": 150, "protein": 3, "carbs": 16, "fat": 9},
    "fish_curry": {"calories": 130, "protein": 14, "carbs": 4, "fat": 7},
    "fried_rice": {"calories": 170, "protein": 4, "carbs": 28, "fat": 5},
    "ghevar": {"calories": 400, "protein": 5, "carbs": 55, "fat": 18},
    "green_chutney": {"calories": 60, "protein": 3, "carbs": 8, "fat": 2},
    "gulab_jamun": {"calories": 380, "protein": 5, "carbs": 55, "fat": 16},
    "idli": {"calories": 130, "protein": 4, "carbs": 26, "fat": 1},
    "jalebi": {"calories": 400, "protein": 3, "carbs": 65, "fat": 15},
    "kaathi_rolls": {"calories": 250, "protein": 10, "carbs": 30, "fat": 10},
    "kadai_paneer": {"calories": 190, "protein": 9, "carbs": 8, "fat": 13},
    "kebab": {"calories": 220, "protein": 18, "carbs": 8, "fat": 13},
    "kheer": {"calories": 150, "protein": 4, "carbs": 22, "fat": 5},
    "kulfi": {"calories": 200, "protein": 5, "carbs": 25, "fat": 9},
    "lassi": {"calories": 90, "protein": 3, "carbs": 12, "fat": 3},
    "masala_dosa": {"calories": 168, "protein": 4, "carbs": 28, "fat": 4},
    "modak": {"calories": 250, "protein": 4, "carbs": 40, "fat": 8},
    "momos": {"calories": 180, "protein": 7, "carbs": 25, "fat": 6},
    "mutton_curry": {"calories": 200, "protein": 16, "carbs": 5, "fat": 13},
    "paani_puri": {"calories": 150, "protein": 3, "carbs": 25, "fat": 5},
    "pakode": {"calories": 280, "protein": 6, "carbs": 30, "fat": 15},
    "palak_paneer": {"calories": 160, "protein": 9, "carbs": 7, "fat": 11},
    "pav_bhaji": {"calories": 180, "protein": 5, "carbs": 25, "fat": 7},
    "pizza": {"calories": 266, "protein": 11, "carbs": 33, "fat": 10},
    "poha": {"calories": 130, "protein": 3, "carbs": 24, "fat": 3},
    "rajma_curry": {"calories": 140, "protein": 8, "carbs": 20, "fat": 4},
    "ras_malai": {"calories": 250, "protein": 7, "carbs": 30, "fat": 11},
    "samosa": {"calories": 262, "protein": 5, "carbs": 31, "fat": 14},
    "shahi_paneer": {"calories": 220, "protein": 10, "carbs": 9, "fat": 16},
    "white_rice": {"calories": 130, "protein": 2.7, "carbs": 28, "fat": 0.3}
}


# ==========================================
# MAIN TABS
# ==========================================

scanner_tab, dashboard_tab = st.tabs([
    "📸 Food Scanner",
    "📊 Nutrition Dashboard"
])


# ==========================================
# FOOD SCANNER
# ==========================================

with scanner_tab:

    st.markdown(
        "<p class='section-heading'>📸 Scan Your Food</p>",
        unsafe_allow_html=True
    )

    left, right = st.columns([1.1, 0.9], gap="large")

    with left:

        st.markdown("#### Upload Food Image")

        uploaded_file = st.file_uploader(
            "Choose a food photo",
            type=["jpg", "jpeg", "png"],
            key="food_upload"
        )

        st.markdown("#### Or Capture Live Photo")

        camera_image = st.camera_input(
            "Take a picture of your food",
            key="food_camera"
        )

        image_source = (
            uploaded_file
            if uploaded_file is not None
            else camera_image
        )

    with right:

        st.markdown("#### 🍽️ How it works")

        st.markdown("""
        <div class="info-card">
            <h3>1. 📷 Upload</h3>
            <p class="small-muted">Choose a clear photo of your food.</p>
            <hr>
            <h3>2. 🤖 Recognize</h3>
            <p class="small-muted">AI analyzes the image and predicts the food.</p>
            <hr>
            <h3>3. 🥗 Explore</h3>
            <p class="small-muted">Check estimated nutrition and save your food record.</p>
            <hr>
            <h3>4. 🔊 Listen</h3>
            <p class="small-muted">Listen to Chef Foodie's food and nutrition explanation.</p>
        </div>
        """, unsafe_allow_html=True)

    # ======================================
    # FOOD RECOGNITION
    # ======================================

    if image_source:

        try:

            image = Image.open(image_source).convert("RGB")

            image_id = hashlib.sha256(
                image_source.getvalue()
            ).hexdigest()[:16]

            st.divider()

            col_image, col_result = st.columns([1, 1.2])

            with col_image:

                st.markdown("#### 🖼️ Your Food Image")
                st.image(image, width="stretch")

            with st.spinner("🤖 FoodAI is analyzing your image..."):

                resized = image.resize((224, 224))
                image_array = np.array(resized)
                image_array = np.expand_dims(image_array, axis=0)

                predictions = model.predict(
                    image_array,
                    verbose=0
                )[0]

            top_indices = np.argsort(predictions)[::-1][:5]

            detected_food = class_names[np.argmax(predictions)]
            confidence = float(np.max(predictions) * 100)

            with col_result:

                st.markdown("#### 🤖 AI Recognition Result")

                st.markdown(f"""
                <div class="food-result">
                    <p class="small-muted">AI DETECTED FOOD</p>
                    <h2>🍛 {detected_food.replace('_', ' ').title()}</h2>
                    <p><b>Confidence: {confidence:.2f}%</b></p>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("#### Top 5 Predictions")

                for index in top_indices:

                    label = class_names[index]
                    score = float(predictions[index])

                    st.write(
                        f"**{label.replace('_', ' ').title()}** — {score * 100:.2f}%"
                    )

                    st.progress(min(max(score, 0.0), 1.0))

            # ======================================
            # FOOD CONFIRMATION
            # ======================================

            st.divider()

            st.markdown(
                "<p class='section-heading'>🍱 Confirm Your Food</p>",
                unsafe_allow_html=True
            )

            selected_food = st.selectbox(
                "Confirm or change the detected food",
                class_names,
                index=class_names.index(detected_food),
                format_func=lambda food: food.replace("_", " ").title()
            )

            weight = st.number_input(
                "⚖️ Food quantity (grams)",
                min_value=1,
                max_value=2000,
                value=100,
                step=10
            )

            # ======================================
            # NUTRITION INFORMATION
            # ======================================

            st.markdown(
                "<p class='section-heading'>🥗 Nutrition Information</p>",
                unsafe_allow_html=True
            )

            if selected_food in nutrition:

                values = nutrition[selected_food]

                calories = values["calories"] * weight / 100
                protein = values["protein"] * weight / 100
                carbs = values["carbs"] * weight / 100
                fat = values["fat"] * weight / 100

                c1, c2, c3, c4 = st.columns(4)

                c1.metric("🔥 Calories", f"{calories:.1f} kcal")
                c2.metric("💪 Protein", f"{protein:.1f} g")
                c3.metric("🍞 Carbs", f"{carbs:.1f} g")
                c4.metric("🥑 Fat", f"{fat:.1f} g")

                # ======================================
                # CHEF FOODIE SPEECH
                # Update the fixed top chef, not a new one below
                # ======================================

                voice_message = (
                    f"Hello! I am Chef Foodie, your personal food assistant. "
                    f"Our AI detected {detected_food.replace('_', ' ')} "
                    f"with {confidence:.1f} percent confidence. "
                    f"The selected food is {selected_food.replace('_', ' ')}. "
                    f"The quantity is {weight} grams. "
                    f"It contains approximately {calories:.1f} calories, "
                    f"{protein:.1f} grams of protein, "
                    f"{carbs:.1f} grams of carbohydrates, "
                    f"and {fat:.1f} grams of fat. "
                    f"Remember, these are estimated nutrition values. "
                    f"Thank you for using Food AI. Happy eating!"
                )

                announcement_id = (
                    f"{image_id}_{selected_food}_{weight}"
                )

                speak_text(
                    voice_message,
                    announcement_id,
                    chef_slot
                )

                # ======================================
                # SAVE FOOD
                # ======================================

                if st.button(
                    "💾 Save Food to My Dashboard",
                    width="stretch"
                ):

                    save_food(
                        selected_food,
                        weight,
                        calories,
                        protein,
                        carbs,
                        fat
                    )

                    st.success("✅ Your food record has been saved!")
                    st.balloons()

            else:

                st.info(
                    "Nutrition information is not yet available for this food category. "
                    "We will expand the nutrition database in a future update."
                )

                # ======================================
                # CHEF FOODIE: NUTRITION UNAVAILABLE
                # Update the fixed top chef
                # ======================================

                voice_message = (
                    f"Hello! I am Chef Foodie. "
                    f"Food AI has detected {detected_food.replace('_', ' ')} "
                    f"with {confidence:.1f} percent confidence. "
                    f"The selected food is {selected_food.replace('_', ' ')}. "
                    f"Nutrition information is not available yet. "
                    f"We hope to add it soon!"
                )

                announcement_id = (
                    f"{image_id}_{selected_food}_unavailable"
                )

                speak_text(
                    voice_message,
                    announcement_id,
                    chef_slot
                )

            st.caption(
                "Nutrition values are approximate estimates. "
                "Actual nutrition depends on ingredients and preparation."
            )

        except Exception as e:

            st.error(f"Food recognition error: {e}")

    else:

        # Welcome chef is already displayed below the hero banner.
        # Do not create another chef here.

        st.markdown("""
        <div class="info-card">
            <h2>🍕 Ready to discover your food?</h2>
            <p class="small-muted">
                Upload a food image or capture one with your camera.
                FoodAI will identify the most likely food category.
            </p>
        </div>
        """, unsafe_allow_html=True)


# ==========================================
# NUTRITION DASHBOARD
# ==========================================

with dashboard_tab:

    st.markdown(
        "<p class='section-heading'>📊 Your Daily Nutrition Dashboard</p>",
        unsafe_allow_html=True
    )

    st.caption("Your saved food records for today.")

    history = get_food_history()

    today = [
        record for record in history
        if str(record[7])[:10] == date.today().isoformat()
    ]

    if today:

        total_calories = sum(float(row[3]) for row in today)
        total_protein = sum(float(row[4]) for row in today)
        total_carbs = sum(float(row[5]) for row in today)
        total_fat = sum(float(row[6]) for row in today)

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("🔥 Calories", f"{total_calories:.1f} kcal")
        c2.metric("💪 Protein", f"{total_protein:.1f} g")
        c3.metric("🍞 Carbs", f"{total_carbs:.1f} g")
        c4.metric("🥑 Fat", f"{total_fat:.1f} g")

        st.divider()

        st.markdown("#### 🍱 Today's Food History")

        food_data = [
            {
                "Food": row[1].replace("_", " ").title(),
                "Quantity (g)": row[2],
                "Calories": row[3],
                "Protein (g)": row[4],
                "Carbs (g)": row[5],
                "Fat (g)": row[6],
                "Date": row[7]
            }
            for row in today
        ]

        st.dataframe(
            pd.DataFrame(food_data),
            width="stretch",
            hide_index=True
        )

        st.divider()

        chart_left, chart_right = st.columns(2)

        with chart_left:

            st.markdown("#### 📈 Nutrition Breakdown")

            nutrition_data = pd.DataFrame({
                "Nutrient": [
                    "Protein",
                    "Carbohydrates",
                    "Fat"
                ],
                "Amount (g)": [
                    total_protein,
                    total_carbs,
                    total_fat
                ]
            })

            st.bar_chart(
                nutrition_data.set_index("Nutrient")
            )

        with chart_right:

            st.markdown("#### 🔥 Calories by Food")

            calorie_data = pd.DataFrame(food_data)

            st.bar_chart(
                calorie_data.set_index("Food")["Calories"]
            )

    else:

        st.markdown("""
        <div class="info-card">
            <h2>🥗 Your food diary is waiting!</h2>
            <p class="small-muted">
                You have not saved any food records today.
                Scan your first meal to start tracking your nutrition.
            </p>
        </div>
        """, unsafe_allow_html=True)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown("""
<div class="footer">
    <b>🍽️ FoodAI - Smart Food Recognition System</b><br>
    43 Food Categories | TensorFlow | Streamlit | SQLite | Voice Support<br>
    Made with ❤️ for smarter food tracking
</div>
""", unsafe_allow_html=True)
