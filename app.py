import os
import re
import json
import pickle
import sqlite3
from datetime import datetime, timezone
from urllib.parse import urlparse

from flask import Flask, request, jsonify, render_template, g
from flask_cors import CORS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "careershield.db")
MODEL_PATH = os.path.join(BASE_DIR, "model", "model.pkl")
VEC_PATH = os.path.join(BASE_DIR, "model", "vectorizer.pkl")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
CORS(app)

ml_model = None
vectorizer = None
MODEL_STATUS = "Not loaded"
MODEL_LOAD_ERROR = ""
ML_INFERENCE_ERROR = ""

def train_model_automatically():
    """Train a fresh model from data/dataset.csv if the saved pickle is missing or incompatible."""
    global ml_model, vectorizer, MODEL_STATUS, MODEL_LOAD_ERROR, ML_INFERENCE_ERROR
    try:
        import pandas as pd
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression

        data_path = os.path.join(BASE_DIR, "data", "dataset.csv")
        df = pd.read_csv(data_path).dropna()
        df["label"] = df["label"].astype(str).str.lower().str.strip()
        df["text"] = df["text"].astype(str)

        vectorizer = TfidfVectorizer(ngram_range=(1, 2), lowercase=True, sublinear_tf=True)
        X = vectorizer.fit_transform(df["text"])
        ml_model = LogisticRegression(max_iter=1000, class_weight="balanced")
        ml_model.fit(X, df["label"])

        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        with open(MODEL_PATH, "wb") as f:
            pickle.dump(ml_model, f)
        with open(VEC_PATH, "wb") as f:
            pickle.dump(vectorizer, f)

        MODEL_STATUS = "ML model loaded (auto-trained)"
        MODEL_LOAD_ERROR = ""
        ML_INFERENCE_ERROR = ""
        print("[CareerShield] Saved fresh model.pkl and vectorizer.pkl")
        return True
    except Exception as e:
        ml_model = None
        vectorizer = None
        MODEL_STATUS = "Rules-only mode"
        MODEL_LOAD_ERROR = repr(e)
        print("[CareerShield] AUTO-TRAIN ERROR:", repr(e))
        return False


def load_model():
    global ml_model, vectorizer, MODEL_STATUS, MODEL_LOAD_ERROR, ML_INFERENCE_ERROR
    if not (os.path.exists(MODEL_PATH) and os.path.exists(VEC_PATH)):
        print("[CareerShield] Model files missing. Training automatically...")
        return train_model_automatically()
    try:
        with open(MODEL_PATH, "rb") as f:
            ml_model = pickle.load(f)
        with open(VEC_PATH, "rb") as f:
            vectorizer = pickle.load(f)
        MODEL_STATUS = "ML model loaded"
        MODEL_LOAD_ERROR = ""
        ML_INFERENCE_ERROR = ""
        print("[CareerShield] ML MODEL LOADED SUCCESSFULLY")
        print("[CareerShield] Model:", MODEL_PATH)
        print("[CareerShield] Vectorizer:", VEC_PATH)
        return True
    except Exception as e:
        print("[CareerShield] MODEL LOAD ERROR:", repr(e))
        print("[CareerShield] Retraining model automatically...")
        return train_model_automatically()


load_model()
print("[CareerShield] MODEL EXISTS:", os.path.exists(MODEL_PATH))
print("[CareerShield] VECTORIZER EXISTS:", os.path.exists(VEC_PATH))
print("[CareerShield] STATUS:", MODEL_STATUS)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            risk_score INTEGER NOT NULL,
            risk_level TEXT NOT NULL,
            red_flags TEXT,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


RULES = [
    {
        "label": "Payment / fee request", "severity": "HIGH", "weight": 30,
        "patterns": [
            r"\bpay\b.{0,45}\b(?:fee|fees|registration|deposit|security|money|charge)\b",
            r"\b(?:fee|fees|registration|deposit|security|charge)\b.{0,45}\b(?:pay|payment|transfer)\b",
            r"\brs\.?\s?\d[\d,]*\b.{0,35}\b(?:registration|fee|pay|deposit)\b",
            r"\b(?:upi|bank account|account number)\b.{0,40}\b(?:pay|payment|transfer|send)\b",
            r"(?:पंजीकरण शुल्क|नोंदणी शुल्क|फी|रक्कम).{0,45}(?:भरा|द्या|पाठवा|pay)",
            r"(?:registration fee|fee).{0,45}(?:भर|द्या|pay)"
        ]
    },
    {
        "label": "Urgency / pressure language", "severity": "MEDIUM", "weight": 15,
        "patterns": [
            r"\b(?:immediately|urgent|urgently|today only|act now|last chance|do not delay)\b",
            r"\bwithin\s+\d+\s+(?:hours?|minutes?)\b",
            r"(?:ताबडतोब|त्वरित|आजच|आत्ताच|लगेच|उशीर करू नका)",
            r"(?:तुरंत|जल्दी|अभी|आज ही|देरी न करें)"
        ]
    },
    {
        "label": "Suspicious / informal contact channel", "severity": "MEDIUM", "weight": 12,
        "patterns": [
            r"\b(?:whatsapp|telegram)\b",
            r"\b(?:dm|direct message)\s+(?:me|us)\b",
            r"(?:व्हॉट्सअॅप|व्हाट्सएप|टेलिग्राम)"
        ]
    },
    {
        "label": "No-interview / guaranteed selection claim", "severity": "HIGH", "weight": 20,
        "patterns": [
            r"\bselected\b.{0,60}\bwithout\s+(?:an?\s+)?interview\b",
            r"\bno interview\b",
            r"\bguaranteed\s+(?:job|selection|placement)\b",
            r"\b100%\s+(?:job|placement|selection)\b",
            r"(?:मुलाखत न देता|इंटरव्ह्यू शिवाय|नोकरी हमी|१००% नोकरी)",
            r"(?:बिना इंटरव्यू|गारंटीड नौकरी|100% नौकरी)"
        ]
    },
    {
        "label": "Unrealistic salary / reward claim", "severity": "MEDIUM", "weight": 10,
        "patterns": [
            r"\b(?:guaranteed|instant|easy)\s+(?:income|salary|job)\b",
            r"\b(?:earn|salary|package).{0,30}\b\d{2,3}\s?(?:lpa|lakhs?|lakh)\b",
            r"(?:हमखास|सोपे पैसे|ताबडतोब उत्पन्न|गारंटीड उत्पन्न)"
        ]
    },
    {
        "label": "Suspicious link / generic contact", "severity": "MEDIUM", "weight": 8,
        "patterns": [
            r"\bbit\.ly\b|\btinyurl\.com\b|\bgoo\.gl\b",
            r"\b(?:click here|click immediately|open this link)\b",
            r"(?:लिंकवर क्लिक|ताबडतोब लिंक उघडा)"
        ]
    },
]


def has_company_info(text):
    return bool(re.search(
        r"\b(?:pvt\.?\s*ltd|private limited|ltd\.?|limited|inc\.?|corp\.?|company|technologies|solutions|systems|careers|infosys|tcs|wipro|accenture|google|microsoft|amazon)\b",
        text.lower()
    ))


def run_rules(text):
    lower = text.lower()
    flags, score = [], 0

    for rule in RULES:
        matched = None
        for pattern in rule["patterns"]:
            m = re.search(pattern, lower, flags=re.I | re.S)
            if m:
                matched = m.group(0).strip()
                break
        if matched:
            explanations = {
                "Payment / fee request": "The message appears to ask the candidate to send money or pay a recruitment-related charge.",
                "Urgency / pressure language": "Pressure or time-limited wording can discourage independent verification.",
                "Suspicious / informal contact channel": "The message relies on an informal messaging channel for recruitment communication.",
                "No-interview / guaranteed selection claim": "Guaranteed selection or selection without a normal interview is a recruitment-risk indicator.",
                "Unrealistic salary / reward claim": "The wording contains a potentially unrealistic or unusually easy compensation claim.",
                "Suspicious link / generic contact": "Shortened links or generic click-now instructions deserve additional verification."
            }
            flags.append({
                "label": rule["label"],
                "severity": rule["severity"],
                "matched": matched[:120],
                "explanation": explanations[rule["label"]]
            })
            score += rule["weight"]

    if not has_company_info(text):
        flags.append({
            "label": "Missing / vague company information",
            "severity": "LOW",
            "matched": "No clear employer identity detected",
            "explanation": "The text does not clearly identify an employer that can be independently verified."
        })
        score += 8

    # URL/email mismatch is a useful extra explainable signal.
    urls = re.findall(r"https?://[^\s<>()]+", text)
    emails = re.findall(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", text)
    if urls and emails:
        domains = {urlparse(u.rstrip(".,)")).netloc.lower().replace("www.", "") for u in urls}
        email_domains = {e.split("@", 1)[1].lower() for e in emails}
        if domains and email_domains and not any(d == e or d.endswith("." + e) or e.endswith("." + d) for d in domains for e in email_domains):
            flags.append({
                "label": "Website / email domain mismatch",
                "severity": "MEDIUM",
                "matched": f"Website domain: {next(iter(domains))}; email: {next(iter(email_domains))}",
                "explanation": "The supplied website and email domains do not appear to match. Verify both independently."
            })
            score += 12

    return flags, min(score, 100)


def _predict_with_current_model(text):
    """Run one ML prediction using the currently loaded model/vectorizer."""
    x = vectorizer.transform([text])
    probs = ml_model.predict_proba(x)[0]
    classes = list(ml_model.classes_)

    if "scam" in classes:
        scam_index = classes.index("scam")
        return round(float(probs[scam_index]) * 100)

    # Fallback only if the trained labels do not contain the expected "scam" label.
    if len(probs) == 1:
        return round(float(probs[0]) * 100)

    return round(float(probs[-1]) * 100)


def ml_risk(text):
    """
    Predict scam risk.
    If an old/incompatible pickle fails during inference, automatically
    retrain the model from data/dataset.csv using the current environment
    and retry once. This prevents silent rules-only fallback.
    """
    global ML_INFERENCE_ERROR

    ML_INFERENCE_ERROR = ""

    if ml_model is None or vectorizer is None:
        ML_INFERENCE_ERROR = "ML model or vectorizer is not available."
        return None

    try:
        return _predict_with_current_model(text)

    except Exception as first_error:
        first_error_text = repr(first_error)
        print("[CareerShield] ML INFERENCE ERROR:", first_error_text)
        print("[CareerShield] Current model could not predict. Retraining automatically...")

        # Rebuild the model with the exact scikit-learn version/environment
        # currently running the Flask application.
        if train_model_automatically():
            try:
                result = _predict_with_current_model(text)
                ML_INFERENCE_ERROR = ""
                print("[CareerShield] ML prediction succeeded after automatic retraining.")
                return result
            except Exception as second_error:
                ML_INFERENCE_ERROR = (
                    "Prediction failed after automatic retraining: "
                    + repr(second_error)
                )
                print("[CareerShield] ML RETRY ERROR:", repr(second_error))
                return None

        ML_INFERENCE_ERROR = (
            "Prediction failed and automatic retraining also failed. "
            "Original inference error: " + first_error_text
        )
        return None


def analyze_text(text):
    flags, rule_score = run_rules(text)
    ml_score = ml_risk(text)

    if ml_score is None:
        final_score = rule_score
        engine = "Explainable Rules"
    else:
        final_score = round(0.4 * ml_score + 0.6 * rule_score)
        engine = "Hybrid ML + Explainable Rules"

    final_score = max(0, min(final_score, 100))
    if final_score >= 60:
        level = "HIGH"
        recommendation = "Pause before responding. Do not send money or sensitive documents. Verify the employer independently through an official website or known contact channel."
    elif final_score >= 30:
        level = "MEDIUM"
        recommendation = "Proceed carefully. Verify the recruiter, employer, job domain and interview process before sharing personal information or making payments."
    else:
        level = "LOW"
        recommendation = "No strong risk indicators were detected. Still verify important details through official company channels before taking action."

    return {
        "risk_score": final_score,
        "risk_level": level,
        "ml_score": ml_score,
        "rule_score": rule_score,
        "red_flags": flags,
        "recommendation": recommendation,
        "engine": engine,
        "ml_inference_error": ML_INFERENCE_ERROR,
        "disclaimer": "AI-assisted risk assessment based on common patterns. It is not proof that an opportunity is fraudulent or genuine."
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    test_score = ml_risk(
        "Software Engineer interview through official careers portal"
    )

    return jsonify({
        "status": "ok",
        "ml_model_loaded": bool(ml_model is not None and vectorizer is not None),
        "model_status": MODEL_STATUS,
        "model_file_exists": os.path.exists(MODEL_PATH),
        "vectorizer_file_exists": os.path.exists(VEC_PATH),
        "model_load_error": MODEL_LOAD_ERROR,
        "ml_inference_test": test_score,
        "ml_inference_error": ML_INFERENCE_ERROR,
    })


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    if len(text) < 10:
        return jsonify({"error": "Please enter at least 10 characters."}), 400
    if len(text) > 15000:
        return jsonify({"error": "Please keep the message under 15,000 characters."}), 400

    result = analyze_text(text)
    db = get_db()
    db.execute(
        "INSERT INTO analysis (text, risk_score, risk_level, red_flags, created_at) VALUES (?, ?, ?, ?, ?)",
        (text, result["risk_score"], result["risk_level"],
         json.dumps(result["red_flags"], ensure_ascii=False),
         datetime.now(timezone.utc).isoformat())
    )
    db.commit()
    return jsonify(result)


@app.route("/history")
def history():
    db = get_db()
    rows = db.execute(
        "SELECT id,text,risk_score,risk_level,red_flags,created_at FROM analysis ORDER BY id DESC LIMIT 50"
    ).fetchall()
    items = [{
        "id": r["id"],
        "text": r["text"][:150] + ("..." if len(r["text"]) > 150 else ""),
        "risk_score": r["risk_score"],
        "risk_level": r["risk_level"],
        "red_flags": r["red_flags"],
        "created_at": r["created_at"]
    } for r in rows]
    return jsonify({
        "items": items,
        "summary": {
            "total": len(items),
            "high": sum(x["risk_level"] == "HIGH" for x in items),
            "medium": sum(x["risk_level"] == "MEDIUM" for x in items),
            "low": sum(x["risk_level"] == "LOW" for x in items)
        }
    })


@app.route("/clear-history", methods=["DELETE"])
def clear_history():
    db = get_db()
    db.execute("DELETE FROM analysis")
    db.commit()
    return jsonify({"success": True})


@app.route("/verify", methods=["POST"])
def verify():
    data = request.get_json(silent=True) or {}
    raw = str(data.get("url", "")).strip()
    if not raw:
        return jsonify({"error": "Enter a website URL."}), 400

    if not re.match(r"^https?://", raw, re.I):
        raw = "https://" + raw

    parsed = urlparse(raw)
    domain = parsed.netloc.lower().replace("www.", "")
    if not domain:
        return jsonify({"error": "Invalid website URL."}), 400

    # Transparent URL-risk scoring. This is a format/signal assessment only;
    # it does not prove that a domain is fraudulent or genuine.
    score = 0
    signals = []

    def add_signal(severity, points, message):
        nonlocal score
        score += points
        signals.append({"severity": severity, "points": points, "message": message})

    if parsed.scheme != "https":
        add_signal("HIGH", 30, "Website does not use HTTPS.")

    hostname = parsed.hostname or ""
    if re.match(r"^\d+(?:\.\d+){3}$", hostname):
        add_signal("HIGH", 30, "The URL uses an IP address instead of a normal domain name.")

    short_domains = ("bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "cutt.ly")
    if hostname in short_domains or any(hostname.endswith("." + x) for x in short_domains):
        add_signal("MEDIUM", 25, "The URL appears to use a shortened-link service, which hides the final destination.")

    labels = [x for x in hostname.split(".") if x]
    if len(labels) >= 4:
        add_signal("LOW", 10, "The domain has several subdomain levels; verify the exact employer domain.")

    if "@" in parsed.netloc or "\\" in raw:
        add_signal("HIGH", 25, "The URL contains an unusual user-info or backslash pattern that deserves careful inspection.")

    if len(raw) > 140:
        add_signal("LOW", 8, "The URL is unusually long; inspect the destination and query parameters carefully.")

    if hostname.startswith("xn--") or ".xn--" in hostname:
        add_signal("MEDIUM", 18, "The domain uses internationalized/punycode labels; verify the exact spelling of the employer domain.")

    # Common deceptive-looking patterns. These are signals, not proof of fraud.
    suspicious_terms = re.findall(r"(?:login|verify|account|secure|update|claim|reward|bonus|career|careers|recruit|job|offer|payment|registration)", hostname)
    if len(suspicious_terms) >= 2:
        add_signal("MEDIUM", 12, "The hostname contains multiple recruitment/account-action keywords; independently verify the employer domain.")

    if hostname.count("-") >= 2:
        add_signal("LOW", 8, "The hostname contains several hyphens; check the spelling against the employer's known official domain.")

    # Suspicious high-risk TLDs are not inherently fraudulent, so keep this low-weight.
    if re.search(r"\.(?:top|xyz|click|site|online|icu|work)(?:\.|$)", hostname):
        add_signal("LOW", 8, "The domain uses a TLD that can also be used by many unrelated sites; verify ownership independently.")

    score = min(score, 100)
    if score >= 60:
        level = "HIGH"
        recommendation = "Pause and verify the domain through the employer's known official website before signing in, paying, or sharing personal information."
    elif score >= 30:
        level = "MEDIUM"
        recommendation = "Proceed carefully. Compare the domain character-for-character with the employer's known official careers website."
    else:
        level = "LOW"
        recommendation = "No strong URL-format risk signals were detected. HTTPS and normal-looking formatting do not prove that a website is genuine."

    if not signals:
        signals.append({
            "severity": "INFO",
            "points": 0,
            "message": "No configured URL-format risk signals were detected."
        })

    return jsonify({
        "url": raw,
        "domain": domain,
        "risk_score": score,
        "risk_level": level,
        "signals": signals,
        "recommendation": recommendation,
        "note": "Basic transparent URL inspection only. Domain format, HTTPS, and these signals cannot prove that a company or job offer is genuine."
    })


def configure_tesseract(pytesseract):
    """Configure the Windows Tesseract executable without requiring PATH."""
    # First prefer an executable already available on PATH.
    try:
        if pytesseract.get_tesseract_version():
            return None
    except Exception:
        pass

    # Common Windows installation locations.
    candidates = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe"),
    ]
    for exe in candidates:
        if os.path.isfile(exe):
            pytesseract.pytesseract.tesseract_cmd = exe
            return exe

    return None


@app.route("/upload", methods=["POST"])
def upload():
    try:
        import pytesseract
        from PIL import Image, ImageEnhance, ImageFilter, ImageOps
    except ImportError:
        return jsonify({"error": "OCR packages are not installed. Run: pip install pytesseract Pillow"}), 500

    if "image" not in request.files:
        return jsonify({"error": "Please upload an image."}), 400

    file = request.files["image"]
    if not file.filename:
        return jsonify({"error": "No image selected."}), 400

    configured_path = configure_tesseract(pytesseract)
    try:
        # Verify the executable before opening the image so the UI gets a clear message.
        version = pytesseract.get_tesseract_version()
    except Exception:
        return jsonify({
            "error": (
                "Tesseract OCR is not installed or cannot be found. "
                "Install Tesseract OCR for Windows, then restart VS Code. "
                "Expected path: C:\\Program Files\\Tesseract-OCR\\tesseract.exe"
            )
        }), 400

    try:
        image = Image.open(file.stream).convert("RGB")

        # Improve OCR on chat screenshots and small text: upscale, grayscale,
        # autocontrast and light sharpening while keeping the original image intact.
        scale = 2 if max(image.size) < 2200 else 1
        if scale > 1:
            image = image.resize((image.width * scale, image.height * scale))
        gray = ImageOps.grayscale(image)
        gray = ImageOps.autocontrast(gray)
        gray = ImageEnhance.Sharpness(gray).enhance(1.6)
        gray = gray.filter(ImageFilter.SHARPEN)

        # psm 6 works well for screenshots containing several text blocks.
        extracted = pytesseract.image_to_string(gray, config="--psm 6").strip()
    except Exception as exc:
        return jsonify({"error": f"OCR failed: {exc}"}), 400

    if not extracted:
        return jsonify({"error": "No readable text was detected in the image."}), 400

    result = analyze_text(extracted)
    result["extracted_text"] = extracted
    result["ocr_engine"] = "Tesseract OCR"
    result["ocr_tesseract_version"] = str(version).splitlines()[0] if str(version).strip() else "unknown"

    # OCR analyses are stored in the same local history as typed analyses.
    db = get_db()
    db.execute(
        "INSERT INTO analysis (text, risk_score, risk_level, red_flags, created_at) VALUES (?, ?, ?, ?, ?)",
        (extracted, result["risk_score"], result["risk_level"],
         json.dumps(result["red_flags"], ensure_ascii=False),
         datetime.now(timezone.utc).isoformat())
    )
    db.commit()
    return jsonify(result)


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="127.0.0.1", port=5000)
