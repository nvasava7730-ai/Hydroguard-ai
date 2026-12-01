import streamlit as st
import streamlit.components.v1 as components
import random, io, wave, struct, math
import numpy as np
import matplotlib.pyplot as plt
import folium
from twilio.rest import Client

# =========================================================
# 1. પેજ સેટિંગ્સ
# =========================================================
st.set_page_config(
    page_title="હાઇડ્રોગાર્ડ AI - વિજ્ઞાન મેળો",
    page_icon="🌊",
    layout="wide"
)

# =========================================================
# 2. શાળા, વિજ્ઞાન મેળો અને TWILIO SMS ની વિગતો
# =========================================================
SCHOOL_NAME = "પ્રાથમિક કન્યા શાળા નેત્રંગ, પી. એમ. શ્રી ગુજરાત"
SCIENCE_FAIR_INFO = "📍 BRC કક્ષાનો વિજ્ઞાન-ગણિત-પર્યાવરણ મેળો - ૨૦૨૬"
PROJECT_TEAM = "👨‍💻 ડેવલપર્સ: ધોરણ-7 (ટીમ હાઇડ્રોગાર્ડ) 1- Sabar Aanshi Manojbhai 2. Sain Riddhi Bhanwarlal"

TWILIO_ACCOUNT_SID = "ACbd26ed8cea1deb81dad72462b59d4762"
TWILIO_AUTH_TOKEN = "4c78a044b8b390f76b6340dcdf2c4a88"
TWILIO_PHONE_NUMBER = "+17372212163"      # તમારો Twilio SMS નંબર
YOUR_PERSONAL_NUMBER = "+919879472657"    # તમારો મોબાઈલ નંબર

# =========================================================
# 3. બઝર/સાયરન સાઉન્ડ (WAV) બનાવવાનું ફંક્શન
# =========================================================
def make_buzzer():
    sample_rate = 22050
    duration = 4.0  # 4 સેકન્ડ સુધી સાયરન વાગશે
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(int(sample_rate * duration)):
            t = i / sample_rate
            if (t % 0.5) < 0.35:
                freq = 900 if int(t / 0.5) % 2 == 0 else 650
                val = int(28000 * math.sin(2 * math.pi * freq * t))
            else:
                val = 0
            frames.extend(struct.pack('<h', val))
        wf.writeframes(bytes(frames))
    return buf.getvalue()

# =========================================================
# 4. એનિમેટેડ બેકગ્રાઉન્ડ અને વરસાદના ટીપાં (Pure CSS)
# =========================================================
drops_html = ""
for _ in range(55):
    left = random.randint(0, 100)
    duration = round(random.uniform(0.6, 1.3), 2)
    delay = round(random.uniform(0, 2), 2)
    drops_html += f'<div class="rain-drop" style="left:{left}vw; animation-duration:{duration}s; animation-delay:{delay}s;"></div>'

st.markdown(f"""
<style>
.stApp, [data-testid="stAppViewContainer"] {{
    background: linear-gradient(-45deg, #d8f3dc, #bde0fe, #caf0f8, #e0fbfc) !important;
    background-size: 400% 400% !important;
    animation: bgWave 8s ease infinite !important;
}}

@keyframes bgWave {{
    0% {{ background-position: 0% 50%; }}
    50% {{ background-position: 100% 50%; }}
    100% {{ background-position: 0% 50%; }}
}}

.rain-drop {{
    position: fixed;
    top: -60px;
    width: 2px;
    height: 45px;
    background: linear-gradient(transparent, #0077b6);
    pointer-events: none;
    z-index: 9999;
    animation: rainFall linear infinite;
}}

@keyframes rainFall {{
    0% {{ transform: translateY(0vh); opacity: 0.8; }}
    100% {{ transform: translateY(110vh); opacity: 0.2; }}
}}
</style>
{drops_html}
""", unsafe_allow_html=True)

# =========================================================
# 5. આકર્ષક મોટા ફોન્ટ્સ વાળું હેડર
# =========================================================
st.markdown(f"""
    <div style="background-color:#0f52ba; padding:20px; border-radius:15px; text-align:center; margin-bottom:25px; box-shadow: 0px 4px 10px rgba(0,0,0,0.15);">
        <h1 style="color:white; font-size: 40px; font-family:'Helvetica Neue', Arial, sans-serif; margin:0; text-shadow: 2px 2px 4px #000000;">
            🏢 {SCHOOL_NAME}
        </h1>
        <h3 style="color:#e0e0e0; font-size: 22px; font-weight: normal; margin-top:10px; margin-bottom:5px;">
            {SCIENCE_FAIR_INFO}
        </h3>
        <p style="color:#00ffff; font-size: 16px; margin:0; font-weight: bold;">
            {PROJECT_TEAM}
        </p>
    </div>
""", unsafe_allow_html=True)

st.title("🌊 હાઇડ્રોગાર્ડ AI: ધ્વનિ તરંગો આધારિત પૂર પૂર્વાનુમાન સિસ્ટમ")
st.markdown("નદી કે કેનાલના **ધ્વનિ ફ્રીક્વન્સી તરંગો (Acoustic Frequencies)** નું લાઈવ વિશ્લેષણ કરી પૂરની આગાહી કરતી આર્ટિફિશિયલ ઇન્ટેલિજન્સ સિસ્ટમ.")

# =========================================================
# 6. ટેસ્ટ ડેટા એન્જિન
# =========================================================
def generate_mock_hydro_acoustic_wave(condition):
    duration = 3.0
    sr = 22050
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)
    if condition == "સામાન્ય પ્રવાહ (Normal Flow)":
        wave = 0.5 * np.sin(2 * np.pi * 50 * t) + 0.2 * np.sin(2 * np.pi * 100 * t)
    elif condition == "વધતો પ્રવાહ (Elevated Flow)":
        wave = 0.6 * np.sin(2 * np.pi * 350 * t) + 0.4 * np.sin(2 * np.pi * 550 * t)
    else:
        noise = np.random.normal(0, 0.3, len(t))
        wave = 0.7 * np.sin(2 * np.pi * 1800 * t) + 0.5 * np.sin(2 * np.pi * 2800 * t) + noise
    return wave, sr

# =========================================================
# 7. કંટ્રોલ પેનલ (SIDEBAR)
# =========================================================
st.sidebar.header("🔬 પ્રયોગશાળા કંટ્રોલ પેનલ")
sim_state = st.sidebar.selectbox(
    "નદીના પાણીના પ્રવાહની સ્થિતિ પસંદ કરો:",
    [
        "સામાન્ય પ્રવાહ (Normal Flow)",
        "વધતો પ્રવાહ (Elevated Flow)",
        "કટોકટી પૂર્વ સંકેત (Flash Flood Precursor)"
    ]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 સ્ટાન્ડર્ડ SMS એલર્ટ")
send_sms_btn = st.sidebar.button("🚨 નોર્મલ SMS એલર્ટ મોકલો")

lat, lon = 21.6442, 73.3267

# =========================================================
# 8. AI પ્રોસેસિંગ, RED ALERT બ્લિંક, બઝર અને ઓટોમેટિક SMS
# =========================================================
audio_wave, sampling_rate = generate_mock_hydro_acoustic_wave(sim_state)

if "કટોકટી" in sim_state:
    risk_status = "🔴 અત્યંત જોખમ (CRITICAL)"
    alert_color = "red"
    msg = "🚨 તાત્કાલિક ચેતવણી: નદીના પ્રવાહમાં ભારે અવાજ અને પૂરના સંકેત મળ્યા છે!"
    velocity = "7.8 મીટર/સેકન્ડ"
    sms_template = "sms_internal_alerts"  # Twilio Trial માટે માન્ય એલર્ટ ટેમ્પલેટ

    st.markdown("""
    <style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        animation: fullScreenRedBlink 0.5s infinite alternate !important;
    }

    @keyframes fullScreenRedBlink {
        0% { background-color: #ff0000 !important; }
        100% { background-color: #ffe5e5 !important; }
    }

    [data-testid="stSidebar"] {
        animation: sidebarRedBlink 0.5s infinite alternate !important;
    }

    @keyframes sidebarRedBlink {
        0% { background-color: #ffcccc !important; }
        100% { background-color: #ff6666 !important; }
    }

    .red-alert-box {
        background-color: #990000;
        color: #ffffff;
        padding: 18px;
        border-radius: 12px;
        text-align: center;
        font-size: 24px;
        font-weight: bold;
        border: 4px solid #ffffff;
        box-shadow: 0 0 25px rgba(0, 0, 0, 0.5);
        margin-bottom: 20px;
    }
    </style>

    <div class="red-alert-box">
        🚨 RED ALERT: કટોકટી પૂર્વ સંકેત — નદીમાં પૂરનું અત્યંત જોખમ! 🚨
    </div>
    """, unsafe_allow_html=True)

    # ઓટોમેટિક બઝર સાઉન્ડ
    st.audio(make_buzzer(), format="audio/wav", autoplay=True)

    # ઓટોમેટિક સાદો SMS મોકલવાનું લોજિક
    if not st.session_state.get("auto_sms_sent", False):
        try:
            client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
            message = client.messages.create(
                body=sms_template,
                from_=TWILIO_PHONE_NUMBER,
                to=YOUR_PERSONAL_NUMBER
            )
            st.session_state["auto_sms_sent"] = True
            st.toast("✅ ઓટોમેટિક RED ALERT SMS મોકલાઈ ગયો છે!", icon="📲")
            st.sidebar.success(f"📲 ઓટોમેટિક SMS મોકલાઈ ગયો! (SID: {message.sid[:8]}...)")
        except Exception as e:
            st.sidebar.error(f"❌ ઓટો SMS ભૂલ: {e}")

elif sim_state == "વધતો પ્રવાહ (Elevated Flow)":
    st.session_state["auto_sms_sent"] = False
    risk_status = "⚠️ મધ્યમ ચેતવણી (WARNING)"
    alert_color = "orange"
    msg = "⚠️ સાવચેતી: નદીમાં ધ્વનિ તરંગોની તીવ્રતા વધી રહી છે. સિસ્ટમ સતત સ્કેનિંગ મોડમાં કાર્યરત છે."
    velocity = "3.2 મીટર/સેકન્ડ"
    sms_template = "sms_account_alerts"

else:
    st.session_state["auto_sms_sent"] = False
    risk_status = "🟢 સુરક્ષિત સ્થિતિ (SAFE)"
    alert_color = "green"
    msg = "🟢 ચિંતામુક્ત: પાણીનો પ્રવાહ એકદમ સામાન્ય છે. કોઈ જોખમના સંકેત નથી."
    velocity = "0.9 મીટર/સેકન્ડ"
    sms_template = "sms_event_notifications"

# =========================================================
# 9. મેન્યુઅલ બટનથી સાદો SMS મોકલવાનું લોજિક
# =========================================================
if send_sms_btn:
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        message = client.messages.create(
            body=sms_template,
            from_=TWILIO_PHONE_NUMBER,
            to=YOUR_PERSONAL_NUMBER
        )
        st.sidebar.success(f"✅ SMS એલર્ટ સફળતાપૂર્વક મોકલાઈ ગયો! (SID: {message.sid[:8]}...)")
    except Exception as e:
        st.sidebar.error(f"❌ SMS ભૂલ: {e}")

# =========================================================
# 10. મુખ્ય ડેશબોર્ડ મેટ્રિક્સ
# =========================================================
col1, col2, col3 = st.columns(3)
# =========================================================
# 11. ધ્વનિ તરંગોનો ગ્રાફ અને લાઈવ લોકેશન નકશો
# =========================================================
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("📈 લાઈવ હાઇડ્રો-એકોસ્ટિક ધ્વનિ તરંગો")
    fig, ax = plt.subplots(figsize=(6, 3.8))
    ax.plot(audio_wave[:1000], color=alert_color, linewidth=1.2)
    ax.set_title("Acoustic Frequency Waveform (Time Domain)")
    ax.set_xlabel("Samples")
    ax.set_ylabel("Amplitude")
    ax.grid(True, alpha=0.3)
    st.pyplot(fig)

with right_col:
    st.subheader("🗺️ સેન્સર લોકેશન અને જોખમ વિસ્તાર")
    m = folium.Map(location=[lat, lon], zoom_start=13)
    folium.Circle(
        location=[lat, lon],
        radius=1200,
        color=alert_color,
        fill=True,
        fill_color=alert_color,
        fill_opacity=0.35
    ).add_to(m)
    folium.Marker(
        [lat, lon],
        popup=f"હાઇડ્રોગાર્ડ AI સ્ટેશન: {risk_status}",
        icon=folium.Icon(color=alert_color, icon="info-sign")
    ).add_to(m)
    
    components.html(m._repr_html_(), height=380)
