
import streamlit as st
import sqlite3
import json
from datetime import datetime, timezone
from io import BytesIO

import app as backend

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CareerShield AI | Recruitment Safety",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0b1220;
    color: #e5e7eb;
}
[data-testid="stSidebar"] {
    background-color: #111c30;
}
.hero {
    padding: 35px;
    border-radius: 18px;
    background: linear-gradient(120deg, #142b4d, #123c68);
    border: 1px solid #28527c;
    margin-bottom: 24px;
}
.hero h1 {
    color: white;
    font-size: 40px;
}
.hero p {
    color: #cbd5e1;
    font-size: 17px;
}
.feature {
    background: #142238;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #263b56;
    min-height: 145px;
}
.feature h3 {
    color: #60a5fa;
}
.small-note {
    color: #94a3b8;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# DATABASE
# --------------------------------------------------

backend.init_db()

def get_history():
    conn = sqlite3.connect(backend.DB_PATH)
    conn.row_factory = sqlite3.Row

    rows = conn.execute("""
        SELECT id, text, risk_score, risk_level,
               red_flags, created_at
        FROM analysis
        ORDER BY id DESC
    """).fetchall()

    conn.close()
    return [dict(row) for row in rows]


def save_analysis(text, result):
    conn = sqlite3.connect(backend.DB_PATH)

    conn.execute("""
        INSERT INTO analysis
        (text, risk_score, risk_level, red_flags, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        text,
        result["risk_score"],
        result["risk_level"],
        json.dumps(result["red_flags"], ensure_ascii=False),
        datetime.now(timezone.utc).isoformat()
    ))

    conn.commit()
    conn.close()


# --------------------------------------------------
# RESULT DISPLAY
# --------------------------------------------------

def show_result(result):

    score = result["risk_score"]
    level = result["risk_level"]

    st.subheader("Risk Assessment")

    c1, c2, c3 = st.columns(3)

    c1.metric("Overall Risk Score", f"{score}/100")
    c2.metric("Risk Classification", level)

    ml_score = result.get("ml_score")
    c3.metric(
        "Machine Learning Score",
        f"{ml_score}/100" if ml_score is not None else "Unavailable"
    )

    st.progress(score / 100)

    if level == "HIGH":
        st.error("🚨 HIGH RISK – Potential recruitment warning signs detected.")
    elif level == "MEDIUM":
        st.warning("⚠️ MEDIUM RISK – Verify the recruitment details carefully.")
    else:
        st.success("✅ LOW RISK – No strong configured risk indicators detected.")

    st.caption(f"Detection Engine: {result.get('engine', 'N/A')}")

    st.markdown("### Risk Score Breakdown")

    b1, b2 = st.columns(2)
    b1.metric("ML Score", f"{ml_score}%" if ml_score is not None else "N/A")
    b2.metric("Rule Engine Score", f"{result.get('rule_score', 0)}%")

    st.markdown("### 🚩 Detected Risk Indicators")

    flags = result.get("red_flags", [])

    if flags:
        for flag in flags:
            with st.expander(
                f"{flag['severity']} | {flag['label']}"
            ):
                st.write("**Matched Evidence:**", flag["matched"])
                st.write("**Explanation:**", flag["explanation"])
    else:
        st.success("No configured risk indicators were detected.")

    st.markdown("### 💡 Safety Recommendation")
    st.info(result["recommendation"])

    if result.get("ml_inference_error"):
        st.warning("ML inference issue: " + result["ml_inference_error"])

    st.caption(result.get("disclaimer", ""))


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("🛡️ CareerShield AI")
st.sidebar.caption("Recruitment Safety Platform")
st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "AI Risk Analysis",
        "Screenshot OCR Analyzer",
        "Website Risk Verification",
        "Analysis History",
        "About Project"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("### Detection Engine")
st.sidebar.caption(backend.MODEL_STATUS)

st.sidebar.markdown("""
**Technologies**
- Python
- Machine Learning
- Logistic Regression
- TF-IDF
- Explainable Rules
- Tesseract OCR
- Flask
- SQLite
""")

st.sidebar.divider()
st.sidebar.caption("Developed by Vishwajit Deshmukh")


# ==================================================
# 1. DASHBOARD
# ==================================================

if page == "Dashboard":

    history = get_history()

    total = len(history)
    high = sum(x["risk_level"] == "HIGH" for x in history)
    medium = sum(x["risk_level"] == "MEDIUM" for x in history)
    low = sum(x["risk_level"] == "LOW" for x in history)

    st.markdown("""
    <div class="hero">
        <h1>🛡️ CareerShield AI</h1>
        <h3>AI-Powered Job Scam Risk Detection & Recruitment Safety Platform</h3>
        <p>
        Check before you trust. Identify suspicious recruitment patterns,
        analyze job offers, verify websites and protect yourself from
        potential recruitment fraud.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Platform Overview")

    a, b, c, d = st.columns(4)

    a.metric("Total Analyses", total)
    b.metric("High Risk", high)
    c.metric("Medium Risk", medium)
    d.metric("Low Risk", low)

    st.divider()

    st.subheader("Core Platform Modules")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="feature">
        <h3>🤖 AI Risk Analysis</h3>
        Analyze recruitment messages using
        Logistic Regression, TF-IDF and explainable rules.
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature">
        <h3>📸 Screenshot OCR</h3>
        Extract recruitment text from screenshots
        using Tesseract OCR and analyze risk indicators.
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="feature">
        <h3>🌐 Website Verification</h3>
        Identify suspicious URL characteristics,
        domain patterns and website warning signals.
        </div>
        """, unsafe_allow_html=True)

    col4, col5, col6 = st.columns(3)

    with col4:
        st.markdown("""
        <div class="feature">
        <h3>📊 Risk Dashboard</h3>
        View risk scores, classifications
        and analysis statistics.
        </div>
        """, unsafe_allow_html=True)

    with col5:
        st.markdown("""
        <div class="feature">
        <h3>🗂️ Analysis History</h3>
        Review previous message and screenshot
        risk assessments.
        </div>
        """, unsafe_allow_html=True)

    with col6:
        st.markdown("""
        <div class="feature">
        <h3>🌐 Multilingual Detection</h3>
        Starter rule patterns for English,
        Hindi and Marathi recruitment messages.
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.subheader("How CareerShield AI Works")

    st.markdown("""
    **User Input → ML Model + Rule Engine → Hybrid Risk Score
    → Risk Classification → Red Flags → Safety Recommendation**
    """)

    st.info(
        "Hybrid scoring architecture: 40% Machine Learning Score "
        "+ 60% Explainable Rule Score."
    )

    if history:
        st.subheader("Recent Risk Assessments")

        for item in history[:5]:
            st.write(
                f"**{item['risk_level']}** | "
                f"Score: {item['risk_score']}/100 | "
                f"{item['created_at']}"
            )


# ==================================================
# 2. AI RISK ANALYSIS
# ==================================================

elif page == "AI Risk Analysis":

    st.title("🤖 AI-Powered Job Risk Analysis")

    st.write(
        "Analyze job offers, recruitment emails, WhatsApp messages "
        "and job descriptions."
    )

    message = st.text_area(
        "Enter Recruitment Message",
        height=220,
        placeholder="Paste your job offer or recruitment message here..."
    )

    if st.button("Analyze Recruitment Message", type="primary"):

        if not message.strip():
            st.warning("Please enter a recruitment message.")

        elif len(message) > 15000:
            st.warning("Please enter a message under 15,000 characters.")

        else:
            with st.spinner("Running ML and rule-based analysis..."):
                result = backend.analyze_text(message.strip())

            save_analysis(message.strip(), result)
            st.session_state["last_result"] = result

            show_result(result)


# ==================================================
# 3. SCREENSHOT OCR ANALYZER
# ==================================================

elif page == "Screenshot OCR Analyzer":

    st.title("📸 Screenshot OCR Analyzer")

    st.write(
        "Upload screenshots of job offers, WhatsApp conversations "
        "or recruitment emails."
    )

    uploaded = st.file_uploader(
        "Upload Recruitment Screenshot",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded:
        st.image(uploaded, caption="Uploaded Screenshot", width=550)

    if st.button("Extract Text & Analyze", type="primary"):

        if uploaded is None:
            st.warning("Please upload a screenshot first.")

        else:
            try:
                with st.spinner("Extracting text using Tesseract OCR..."):

                    response = backend.app.test_client().post(
                        "/upload",
                        data={
                            "image": (
                                BytesIO(uploaded.getvalue()),
                                uploaded.name
                            )
                        },
                        content_type="multipart/form-data"
                    )

                    result = response.get_json()

                if response.status_code != 200:
                    st.error(result.get("error", "OCR analysis failed."))

                else:
                    st.success("Text extracted and analyzed successfully.")

                    st.subheader("Extracted Recruitment Text")
                    st.text_area(
                        "OCR Output",
                        result.get("extracted_text", ""),
                        height=160
                    )

                    show_result(result)

            except Exception as e:
                st.error(f"OCR Error: {e}")


# ==================================================
# 4. WEBSITE RISK VERIFICATION
# ==================================================

elif page == "Website Risk Verification":

    st.title("🌐 Website Risk Verification")

    st.write(
        "Inspect recruitment website URLs for suspicious "
        "formatting and domain characteristics."
    )

    url = st.text_input(
        "Enter Recruitment Website URL",
        placeholder="https://example.com"
    )

    if st.button("Verify Website", type="primary"):

        if not url.strip():
            st.warning("Please enter a website URL.")

        else:
            try:
                with st.spinner("Checking website URL..."):

                    response = backend.app.test_client().post(
                        "/verify",
                        json={"url": url.strip()}
                    )

                    result = response.get_json()

                if response.status_code != 200:
                    st.error(result.get("error", "URL verification failed."))

                else:
                    st.subheader("Website Risk Assessment")

                    c1, c2 = st.columns(2)
                    c1.metric("Risk Score", f"{result['risk_score']}/100")
                    c2.metric("Risk Level", result["risk_level"])

                    st.progress(result["risk_score"] / 100)

                    if result["risk_level"] == "HIGH":
                        st.error("🚨 High Risk Website Indicators")
                    elif result["risk_level"] == "MEDIUM":
                        st.warning("⚠️ Medium Risk Website Indicators")
                    else:
                        st.success("✅ Low Risk URL Indicators")

                    st.write("**Domain:**", result["domain"])

                    st.subheader("Detected URL Signals")

                    for signal in result["signals"]:
                        st.write(
                            f"**{signal['severity']}** — "
                            f"{signal['message']}"
                        )

                    st.info(result["recommendation"])
                    st.caption(result["note"])

            except Exception as e:
                st.error(f"Verification error: {e}")


# ==================================================
# 5. ANALYSIS HISTORY
# ==================================================

elif page == "Analysis History":

    st.title("📊 Analysis History")

    history = get_history()

    if not history:
        st.info("No analysis records available yet.")

    else:

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total", len(history))
        c2.metric(
            "High Risk",
            sum(x["risk_level"] == "HIGH" for x in history)
        )
        c3.metric(
            "Medium Risk",
            sum(x["risk_level"] == "MEDIUM" for x in history)
        )
        c4.metric(
            "Low Risk",
            sum(x["risk_level"] == "LOW" for x in history)
        )

        st.divider()

        import pandas as pd

        df = pd.DataFrame(history)

        st.dataframe(
            df[[
                "id", "text", "risk_score",
                "risk_level", "created_at"
            ]],
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Risk Distribution")

        counts = df["risk_level"].value_counts()

        st.bar_chart(counts)

        selected_id = st.selectbox(
            "Select an analysis to view its details",
            df["id"].tolist()
        )

        selected = next(
            x for x in history if x["id"] == selected_id
        )

        with st.expander("View Selected Analysis", expanded=True):
            st.write("**Message:**", selected["text"])
            st.write("**Risk Score:**", selected["risk_score"])
            st.write("**Risk Level:**", selected["risk_level"])

            flags = selected["red_flags"]

            if flags:
                try:
                    flags = json.loads(flags)
                    for flag in flags:
                        st.write(
                            f"- {flag['severity']}: {flag['label']}"
                        )
                except (ValueError, TypeError):
                    st.write(flags)

        if st.button("Clear Analysis History"):
            conn = sqlite3.connect(backend.DB_PATH)
            conn.execute("DELETE FROM analysis")
            conn.commit()
            conn.close()

            st.success("Analysis history cleared.")
            st.rerun()


# ==================================================
# 6. ABOUT PROJECT
# ==================================================

elif page == "About Project":

    st.title("ℹ️ About CareerShield AI")

    st.markdown("""
    ### AI-Powered Job Scam Risk Detection & Recruitment Safety Platform

    CareerShield AI is an explainable AI-assisted platform designed
    to help job seekers identify common recruitment-risk indicators
    in job offers, emails, WhatsApp messages, screenshots and URLs.

    ### Project Objectives

    - Identify suspicious recruitment messages.
    - Detect payment requests and guaranteed-selection claims.
    - Provide explainable risk assessments.
    - Analyze recruitment screenshots using OCR.
    - Verify suspicious website URL characteristics.
    - Maintain local analysis history.

    ### Machine Learning Architecture

    | Component | Technology |
    |---|---|
    | Algorithm | Logistic Regression |
    | Feature Extraction | TF-IDF |
    | Rule Engine | Explainable Pattern Detection |
    | Hybrid Scoring | 40% ML + 60% Rules |
    | Classification | LOW / MEDIUM / HIGH |

    ### Technology Stack

    - Python
    - Flask
    - Streamlit
    - Scikit-learn
    - Pandas and NumPy
    - Tesseract OCR
    - Pytesseract
    - Pillow
    - SQLite
    - HTML, CSS and JavaScript

    ### Supported Starter Languages

    - English
    - Hindi
    - Marathi

    ### Developer

    **Vishwajit Deshmukh**

    CareerShield AI — AI-Assisted Recruitment Safety Platform
    """)

    st.info(
        "This application provides risk indicators, not proof that "
        "a job opportunity or website is fraudulent or genuine. "
        "Always independently verify the employer."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    "<center><p class='small-note'>"
    "🛡️ CareerShield AI | Check Before You Trust"
    "<br>Developed by Vishwajit Deshmukh"
    "</p></center>",
    unsafe_allow_html=True
)
