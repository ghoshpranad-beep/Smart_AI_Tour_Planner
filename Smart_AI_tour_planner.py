
import streamlit as st
from google import genai
from datetime import date
import requests

# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="AI Smart Tour Planner",
    page_icon="✈️",
    layout="wide"
)

# =====================================================
# LOAD GEMINI API KEY FROM STREAMLIT SECRETS
# =====================================================
GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]

# =====================================================
# CUSTOM CSS
# =====================================================
st.markdown(
    """
    <style>

    /* Light snowy mountain background */
    .stApp {
        background-image: url("https://images.unsplash.com/photo-1519681393784-d120267933ba?auto=format&fit=crop&w=1600&q=80");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }

    /* Main transparent container */
    .overlay {
        background: rgba(255, 255, 255, 0.20);
        backdrop-filter: blur(10px);
        padding: 2rem;
        border-radius: 25px;
        margin-top: 1rem;
    }

    /* Hero section */
    .hero {
        text-align: center;
        padding: 35px;
        border-radius: 25px;
        background: rgba(255,255,255,0.35);
        backdrop-filter: blur(14px);
        color: #0f172a;
        margin-bottom: 25px;
    }

    .hero h1 {
        font-size: 52px;
        margin-bottom: 10px;
        color: #0f172a;
    }

    .hero p {
        font-size: 20px;
        color: #1e293b;
        font-weight: 600;
    }

    /* Input labels */
    label, .stSelectbox label, .stDateInput label,
    .stTextInput label, .stTextArea label,
    .stNumberInput label {
        color: white !important;
        font-weight: 700 !important;
        font-size: 16px !important;
        text-shadow: 1px 1px 3px rgba(0,0,0,0.8);
    }

    /* Input boxes */
    .stTextInput > div > div > input,
    .stDateInput input,
    .stTextArea textarea,
    .stNumberInput input {
        background-color: rgba(255,255,255,0.92) !important;
        color: #111827 !important;
        border-radius: 12px !important;
    }

    /* Select boxes */
    .stSelectbox > div > div {
        background-color: rgba(255,255,255,0.92) !important;
        color: #111827 !important;
        border-radius: 12px !important;
    }

    /* Result card */
    .result-card {
        background: rgba(255,255,255,0.97);
        padding: 30px;
        border-radius: 22px;
        color: black;
        box-shadow: 0 8px 25px rgba(0,0,0,0.2);
        line-height: 1.7;
    }

    /* Section headings */
    h2, h3 {
        color: white !important;
        text-shadow: 1px 1px 4px rgba(0,0,0,0.8);
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #0f172a;
    }

    section[data-testid="stSidebar"] * {
        color: white !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)
# =====================================================
# MAIN CONTAINER
# =====================================================
st.markdown('<div class="overlay">', unsafe_allow_html=True)

# =====================================================
# HERO SECTION
# =====================================================
st.markdown(
    """
    <div class="hero">
        <h1>🌍 AI Smart Tour Planner</h1>
        <p>Create Beautiful, Budget-Friendly & Personalized Travel Plans with Google Gemini AI ✨</p>
    </div>
    """,
    unsafe_allow_html=True
)

# =====================================================
# SIDEBAR
# =====================================================
st.sidebar.title("⚙️ Trip Information")

weather_api_key = st.sidebar.text_input(
    "OpenWeather API Key (Optional)",
    type="password"
)

# =====================================================
# TRAVEL FORM
# =====================================================
st.markdown("## ✈️ Plan Your Dream Trip")

col1, col2 = st.columns(2)

with col1:

    destination = st.text_input(
        "📍 Destination",
        placeholder="Darjeeling, Sandakphu, Sikkim, Goa, Rishikesh..."
    )

    start_date = st.date_input(
        "🗓️ Start Date",
        value=date.today(),
        min_value=date.today()
    )

    travelers = st.number_input(
        "👥 Number of Travelers",
        min_value=1,
        max_value=20,
        value=2
    )

with col2:

    end_date = st.date_input(
        "🗓️ End Date",
        value=date.today(),
        min_value=date.today()
    )

    travel_category = st.selectbox(
        "🎒 Travel Category",
        [
            "Budget Backpacking",
            "Budget Family",
            "Standard Comfort",
            "Luxury Escape",
            "Adventure Trekking",
            "Photography Tour",
            "Honeymoon Trip"
        ]
    )

    budget = st.selectbox(
        "💰 Total Budget Range",
        [
            "₹5,000 - ₹10,000",
            "₹10,000 - ₹20,000",
            "₹20,000 - ₹40,000",
            "₹40,000 - ₹70,000",
            "₹70,000+"
        ]
    )

transport = st.selectbox(
    "🚆 Preferred Transport",
    ["Train", "Bus", "Flight", "Private Car", "Self Drive"]
)

special_requests = st.text_area(
    "✨ Special Requirements",
    "Include sunrise points, tea gardens, local food, photography spots, hidden viewpoints, and budget-friendly hotel suggestions."
)

# =====================================================
# WEATHER SECTION
# =====================================================
if weather_api_key and destination:

    try:
        weather_url = (
            f"https://api.openweathermap.org/data/2.5/weather?q={destination}&appid={weather_api_key}&units=metric"
        )

        weather_data = requests.get(weather_url).json()

        if weather_data.get("cod") == 200:

            st.markdown("### 🌤️ Current Weather")

            w1, w2, w3 = st.columns(3)

            w1.metric(
                "🌡️ Temperature",
                f"{weather_data['main']['temp']}°C"
            )

            w2.metric(
                "☁️ Condition",
                weather_data['weather'][0]['description'].title()
            )

            w3.metric(
                "💧 Humidity",
                f"{weather_data['main']['humidity']}%"
            )

    except:
        st.warning("Weather information could not be loaded.")

# =====================================================
# GENERATE ITINERARY
# =====================================================
if st.button("🚀 Generate My AI Travel Plan", use_container_width=True):

    if not destination:
        st.error("Please enter a destination.")

    elif end_date < start_date:
        st.error("End date cannot be earlier than start date.")

    else:

        try:

            client = genai.Client(api_key=GEMINI_API_KEY)

            total_days = (end_date - start_date).days + 1

            prompt = f"""
You are an expert Indian travel planner and itinerary designer.

Create a highly detailed, realistic, and visually attractive travel itinerary.

=====================================================
TRIP DETAILS
=====================================================

Destination: {destination}
Start Date: {start_date}
End Date: {end_date}
Total Days: {total_days}
Travelers: {travelers}
Travel Category: {travel_category}
Total Budget: {budget}
Preferred Transport: {transport}
Special Requirements: {special_requests}

=====================================================
INSTRUCTIONS
=====================================================

Create a beautiful Markdown itinerary with the following sections:

# 🌟 Trip Overview
Brief summary of the trip and why it is special.

# 🚆 Best Travel Route
Mention the most practical route from Kolkata if relevant.

# 🏨 Recommended Stay
Suggest hotel / homestay types according to the selected travel category.

# 📅 Day-wise Detailed Itinerary

For EACH DAY include:

## Day 1
- 🌅 Morning activities
- ☀️ Afternoon activities
- 🌙 Evening activities
- 📍 Important sightseeing spots
- 📸 Best photography / Instagram / sunrise / sunset locations
- 💵 Approximate daily expense

Repeat for ALL days.

# 📸 Top Photography Spots
Provide a separate bullet list of the most scenic and important photo locations.

# 🍜 Must-Try Local Food
Mention famous local dishes and where to try them.

# 💰 Detailed Budget Breakdown

Create a Markdown table with:

| Item | Estimated Cost |
|------|----------------|
| Transport | |
| Hotel / Homestay | |
| Food | |
| Local Transport | |
| Sightseeing / Entry Fees | |
| Miscellaneous | |
| Emergency Buffer | |

Then provide:

## ✅ Estimated Total Cost

# 🎒 Packing Suggestions
Mention clothing, shoes, medicines, power bank, rain protection, trekking essentials, etc.

# 💡 Money Saving Tips
Provide 5 practical budget-saving travel tips.

Make the itinerary realistic for Indian travelers and suitable for sharing with friends and travel groups.
            """

            with st.spinner("🤖 Gemini AI is creating your personalized travel plan..."):

                response = client.models.generate_content(
                    model="gemini-3.6-flash",
                    contents=prompt
                )

                itinerary = response.text

            st.markdown("## 📋 Your Personalized AI Travel Plan")

            st.markdown(
                f'<div class="result-card">{itinerary}</div>',
                unsafe_allow_html=True
            )

        except Exception as e:
            st.error(f"❌ Error: {e}")

# =====================================================
# FOOTER
# =====================================================
st.markdown("---")

st.markdown(
    "<p style='text-align:center; color:white; font-size:16px;'>Built with ❤️ using Streamlit + Google Gemini AI</p>",
    unsafe_allow_html=True
)

st.markdown('</div>', unsafe_allow_html=True)

