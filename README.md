
# 🛡️ CareerShield AI

### AI-Powered Job Scam Risk Detection & Recruitment Safety Platform

> **Check before you trust.**

---

## 🚀 Live Demo

🌐 **Try CareerShield AI:** [Launch Application](https://careershield-ai-vishwajit.streamlit.app/)

Experience AI-powered job scam detection, screenshot OCR, website risk verification, and recruitment safety analysis.

---

CareerShield AI is an explainable AI-assisted web application that helps job seekers identify common recruitment-risk indicators in job offers, emails, WhatsApp messages, screenshots, and recruitment URLs.

The platform combines **Machine Learning, explainable rule-based detection, OCR, URL risk analysis, multilingual starter patterns, and local analysis history** into one recruitment-safety platform.

---

## 👨‍💻 Author

**Vishwajit Deshmukh**

---

## 🎯 Project Overview

Job seekers can encounter recruitment messages containing suspicious requests such as:

- Registration or recruitment fees
- Urgent payment requests
- Guaranteed job selection
- No-interview offers
- WhatsApp or Telegram recruitment communication
- Suspicious links
- Missing or vague company information
- Unusual compensation claims

CareerShield AI analyzes these patterns and provides:

- **Risk Score:** 0–100
- **Risk Level:** LOW / MEDIUM / HIGH
- **Machine Learning Score**
- **Explainable Rule Score**
- **Detected Risk Indicators**
- **Matched Evidence**
- **Safety Recommendation**
- **Analysis History**

> ⚠️ **Important:** CareerShield AI provides an AI-assisted risk assessment based on configured patterns and model predictions. The result is an indicator and is **not proof** that an opportunity is fraudulent or genuine.

---

# ✨ Key Features

## 1. 🤖 Job Message Risk Analysis

Users can paste:

- Job offers
- Recruitment emails
- WhatsApp messages
- Job descriptions
- Recruiter messages

The system analyzes the text and generates a risk assessment with supporting evidence.

---

## 2. 🧠 Hybrid Machine Learning + Explainable Rules

CareerShield AI combines Machine Learning with a transparent rule engine.

```text
                 Job / Recruitment Message
                            │
              ┌─────────────┴─────────────┐
              │                           │
              ▼                           ▼
       Machine Learning             Rule Engine
              │                           │
              ▼                           ▼
          ML Score                    Rule Score
              │                           │
              └─────────────┬─────────────┘
                            ▼
                    Hybrid Risk Score
                            │
                            ▼
                     Risk Assessment
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
         Risk Score      Red Flags   Recommendation
```

### Current scoring architecture

```text
Final Score = 40% ML Score + 60% Rule Score
```

The rule engine makes the result explainable by showing the exact type of risk indicator that was detected.

---

# 🚩 Risk Indicators

CareerShield AI checks for common recruitment-risk patterns.

| Indicator | Example |
|---|---|
| 💳 Payment / Fee Request | "Pay registration fee" |
| ⏰ Urgency / Pressure | "Pay today" / "Act immediately" |
| 💬 Informal Contact | WhatsApp / Telegram |
| 🎯 Guaranteed Selection | "Guaranteed job" |
| 🚫 No Interview | "No interview required" |
| 💰 Unusual Compensation | Easy or unusually high income claims |
| 🔗 Suspicious Link | Shortened or unusual URLs |
| 🏢 Missing Company Information | Employer identity is unclear |
| 🌐 Domain / Email Mismatch | Website and email domains differ |

Each detected indicator can include:

- Severity
- Matched phrase
- Explanation

---

# 📸 Screenshot OCR Analyzer

CareerShield AI can analyze screenshots of recruitment messages.

### OCR workflow

```text
Screenshot
    ↓
Tesseract OCR
    ↓
Extract Text
    ↓
CareerShield Risk Engine
    ↓
ML + Explainable Rules
    ↓
Risk Score
    ↓
Red Flags + Recommendation
```

Users can go to:

**Tools → Screenshot OCR Analyzer → Choose File → Extract & Analyze**

### OCR technology

- Tesseract OCR
- Pytesseract
- Pillow

### Windows requirement

`pytesseract` is the Python wrapper. Windows also requires the Tesseract OCR executable.

Common installation location:

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

---

# 🔗 Website Risk Verification

The Website Verification feature performs transparent URL-level checks and generates a URL risk assessment.

It can check signals such as:

- HTTP instead of HTTPS
- IP-address URLs
- Shortened URLs
- Multiple subdomain levels
- Suspicious URL patterns
- Punycode domains
- Unusually long URLs
- Unusual domain characteristics

Example:

```text
http://192.0.2.10/login/verify
```

> ⚠️ URL analysis is a risk indicator only. A domain using HTTPS does not automatically prove that a company or job offer is genuine.

---

# 🌐 Multilingual Detection

CareerShield AI includes starter rule patterns for:

- 🇬🇧 English
- 🇮🇳 Hindi
- 🇮🇳 Marathi

### Hindi example

```text
बधाई हो! आपको नौकरी के लिए चुना गया है।
चयन की पुष्टि करने के लिए आज ही ₹3000 रजिस्ट्रेशन फीस जमा करें।
बिना इंटरव्यू के नौकरी की गारंटी है।
```

### Marathi example

```text
अभिनंदन! तुमची नोकरीसाठी निवड झाली आहे.
निवड निश्चित करण्यासाठी आजच ₹3000 नोंदणी शुल्क भरा.
कोणतीही मुलाखत न घेता नोकरीची हमी आहे.
```

> The multilingual functionality is currently a starter implementation. A larger multilingual training dataset is recommended before claiming broad language coverage.

---

# 📊 Analysis History

CareerShield AI maintains a local SQLite history of analyses.

The dashboard can display:

- Total analyses
- High-risk analyses
- Medium-risk analyses
- Low-risk analyses
- Risk scores
- Risk levels
- Analysis timestamps
- Detected red flags

---

# 📸 Application Screenshots

Store screenshots inside:

```text
screenshots/
```

Recommended files:

```text
screenshots/
├── 01-home.png
├── 02-risk-analysis.png
├── 03-analysis-overview.png
├── 04-url-verification.png
└── 05-ocr-analysis.png
```

### 🏠 Dashboard

![CareerShield AI Dashboard](screenshots/01-home.png)

### 🤖 AI Risk Analysis

![AI Risk Analysis](screenshots/02-risk-analysis.png)

### 📊 Analysis Overview

![Analysis Overview](screenshots/03-analysis-overview.png)

### 🔗 Website Risk Verification

![Website Risk Verification](screenshots/04-url-verification.png)

### 📸 OCR Risk Analysis

![OCR Risk Analysis](screenshots/05-ocr-analysis.png)

---

# 🏗️ System Architecture

```text
                         ┌──────────────────────┐
                         │        USER          │
                         └──────────┬───────────┘
                                    │
              ┌─────────────────────┼─────────────────────┐
              │                     │                     │
              ▼                     ▼                     ▼
        Job Message            Screenshot             URL
              │                     │                     │
              │                     ▼                     │
              │                Tesseract OCR             │
              │                     │                     │
              └─────────────────────┼─────────────────────┘
                                    ▼
                           Input / Extracted Text
                                    │
                    ┌───────────────┴───────────────┐
                    │                               │
                    ▼                               ▼
             TF-IDF Vectorizer                Rule Engine
                    │                               │
                    ▼                               ▼
            Logistic Regression              Rule Score
                    │                               │
                    ▼                               │
                ML Score                           │
                    │                               │
                    └───────────────┬───────────────┘
                                    ▼
                           Hybrid Risk Score
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
               Risk Level       Red Flags      Recommendation
                                    │
                                    ▼
                              SQLite History
```

---

# 🛠️ Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| Machine Learning | Scikit-learn |
| ML Algorithm | Logistic Regression |
| Feature Extraction | TF-IDF |
| OCR | Tesseract OCR + Pytesseract |
| Image Processing | Pillow |
| Database | SQLite |
| Data Processing | Pandas, NumPy |
| API | Flask REST API |
| CORS | Flask-CORS |
| Development Environment | Visual Studio Code |

---

# 📁 Project Structure

```text
CareerShieldAI/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   └── dataset.csv
│
├── model/
│   ├── model.pkl
│   ├── vectorizer.pkl
│   └── train_model.py
│
├── templates/
│   └── index.html
│
├── static/
│   └── ...
│
└── screenshots/
    ├── 01-home.png
    ├── 02-risk-analysis.png
    ├── 03-analysis-overview.png
    ├── 04-url-verification.png
    └── 05-ocr-analysis.png
```

---

# ⚙️ Installation & Setup

## Prerequisites

Install:

- Python 3.10+
- Git
- Tesseract OCR for screenshot analysis

---

## 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/CareerShield-AI.git
cd CareerShield-AI
```

Replace `Vishwajit3134` with your GitHub username.

---

## 2. Create a Virtual Environment

### Windows PowerShell

```powershell
python -m venv venv
```

Activate:

```powershell
.\venv\Scripts\activate
```

You should see:

```text
(venv)
```

in the terminal.

---

## 3. Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

---

## 4. Run the Application

```powershell
python app.py
```

Open the application:

```text
http://127.0.0.1:5000
```

Health check:

```text
http://127.0.0.1:5000/health
```

---

# 🧪 Example Test Cases

## 🔴 High-Risk Example

Paste:

```text
🚨 Congratulations! You have been selected for the Software Engineer position.
To confirm your appointment, pay a refundable registration fee of ₹3,500 today.
No interview is required and your selection is guaranteed.
```

Possible indicators:

```text
Payment / Fee Request
No Interview / Guaranteed Selection
Urgency / Pressure
```

---

## 🟢 Lower-Risk Example

Paste:

```text
Thank you for applying for the Software Engineer position.
Your application has been shortlisted for a technical interview.
Please select an interview slot through our official careers portal.
There is no recruitment fee associated with this process.
```

> A lower risk result does not guarantee that an opportunity is genuine. Important details should still be independently verified.

---

# 🔗 URL Testing

Use the following documentation/example IP URL to demonstrate URL warnings:

```text
http://192.0.2.10/login/verify
```

Expected signals include:

- HTTP instead of HTTPS
- IP-address URL

---

# 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Main web application |
| `POST` | `/analyze` | Analyze recruitment text |
| `GET` | `/history` | Retrieve analysis history |
| `DELETE` | `/clear-history` | Clear local history |
| `POST` | `/upload` | OCR screenshot analysis |
| `POST` | `/verify` | Website URL risk analysis |
| `GET` | `/health` | Application and ML health status |

### Text Analysis

```http
POST /analyze
Content-Type: application/json
```

```json
{
  "text": "Your recruitment message here"
}
```

### Website Verification

```http
POST /verify
Content-Type: application/json
```

```json
{
  "url": "https://example.com"
}
```

### OCR

```http
POST /upload
Content-Type: multipart/form-data
```

```text
image=<screenshot>
```

---

# 🧠 Machine Learning Pipeline

CareerShield AI uses TF-IDF feature extraction and Logistic Regression for the ML component.

```text
Recruitment Text
       ↓
Text Preprocessing
       ↓
TF-IDF Vectorization
       ↓
Logistic Regression
       ↓
Scam Probability
       ↓
ML Risk Score
```

The ML result is combined with the explainable rule engine.

### Model files

```text
model/
├── model.pkl
└── vectorizer.pkl
```

The application can automatically retrain the model from the dataset when required by the running environment.

> The included dataset is a starter/demo dataset. A stronger production or hackathon submission should use a substantially larger, carefully labelled dataset and report precision, recall, F1-score, confusion matrix, false positives, and false negatives.

---

# 🔐 Responsible AI & Safety

CareerShield AI is a **decision-support tool**.

### Recommended project description

> "CareerShield AI is an explainable AI-assisted recruitment-risk assessment platform that helps users identify suspicious job-offer patterns and verify opportunities before sharing information or making payments."

### The system should not be described as

> "AI proves that a job is a scam."

Users should independently verify:

- Company identity
- Official careers website
- Recruiter identity
- Email domain
- Interview process
- Job offer documents
- Payment requests

---

# 🚀 Future Enhancements

- Larger and more diverse training dataset
- Advanced multilingual NLP
- Additional Indian languages
- Company/domain verification
- Email-domain reputation analysis
- Advanced URL reputation analysis
- Improved OCR preprocessing
- Cloud deployment
- User authentication
- Admin analytics dashboard
- Model evaluation dashboard
- Explainable AI visualizations
- Real-time threat intelligence integration
- Improved false-positive and false-negative analysis

---

# 🏆 Hackathon Demonstration Flow

```text
1. Open CareerShield AI
        ↓
2. Paste a suspicious job message
        ↓
3. Show Risk Score + Red Flags
        ↓
4. Upload a recruitment screenshot
        ↓
5. Demonstrate OCR extraction
        ↓
6. Show OCR Risk Assessment
        ↓
7. Test a suspicious URL
        ↓
8. Show URL Risk Score
        ↓
9. Open Analysis History
        ↓
10. Explain Hybrid ML + Rule Architecture
```

---

# 📌 Project Highlights

```text
✓ AI-assisted job scam risk assessment
✓ Machine Learning
✓ Explainable rule engine
✓ Hybrid ML + Rules scoring
✓ Screenshot OCR
✓ Website URL risk scoring
✓ English, Hindi and Marathi starter patterns
✓ 0–100 risk score
✓ LOW / MEDIUM / HIGH risk classification
✓ Explainable red flags
✓ Safety recommendations
✓ SQLite analysis history
✓ REST API
✓ Flask web application
```

---

# 📄 License

This project is intended for educational, demonstration, and hackathon purposes.

If you want to distribute the project as open source, add an appropriate open-source license such as MIT License.

---

# 👨‍💻 Author

## Vishwajit Deshmukh

**CareerShield AI — AI-Assisted Recruitment Safety Platform**

Built as a project for demonstrating Machine Learning, Explainable AI, OCR, web development, and recruitment-risk analysis.

---

⭐ **If you find CareerShield AI useful, consider starring the repository on GitHub.**
