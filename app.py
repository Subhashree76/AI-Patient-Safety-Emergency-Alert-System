from flask import (
    Flask, render_template, jsonify, request,
    redirect, url_for, flash, session
)
from functools import wraps
from pathlib import Path
from datetime import datetime
import os
import smtplib
import ssl
from email.message import EmailMessage
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent

try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / ".env", override=True)
except ImportError:
    print("Please install python-dotenv")

print("ENV FILE:", (BASE_DIR / ".env").exists())
print("EMAIL USERNAME:", bool(os.getenv("SMTP_USERNAME")))
print("EMAIL PASSWORD:", bool(os.getenv("SMTP_PASSWORD")))
print("EMAIL TO:", bool(os.getenv("ALERT_EMAIL_TO")))

app = Flask(__name__)
app.secret_key = os.getenv(
    "FLASK_SECRET_KEY",
    "smart-hospital-student-demo"
)

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "smart_hospital_bed_fall_prediction_dataset(1).csv"
MANUAL_FILE = BASE_DIR / "manual_entries.csv"

COLUMNS = [
    "timestamp",
    "bed_id",
    "patient_id",
    "pressure_left_kg",
    "pressure_right_kg",
    "patient_position",
    "movement_level_0_1",
    "heart_rate_bpm_simulated",
    "spo2_percent_simulated",
    "fall_risk_score_0_100",
    "fall_risk_level",
    "bed_exit_attempt",
    "suspected_fall_event",
    "event_label",
    "alert_status",
    "data_source"
]


# Load dataset and manually entered records
def load_data():
    frames = []

    for path in (DATA_FILE, MANUAL_FILE):
        if path.exists():
            try:
                df = pd.read_csv(path)
                df.columns = [str(c).strip() for c in df.columns]

                for col in COLUMNS:
                    if col not in df.columns:
                        df[col] = ""

                frames.append(df[COLUMNS])

            except Exception as exc:
                print(f"Could not read {path.name}: {exc}")

    if not frames:
        return pd.DataFrame(columns=COLUMNS)

    df = pd.concat(frames, ignore_index=True)

    if "timestamp" in df.columns:
        df["_parsed_time"] = pd.to_datetime(
            df["timestamp"],
            dayfirst=True,
            errors="coerce"
        )
        df = df.sort_values(
            "_parsed_time",
            na_position="first"
        )

    return df


# Convert values to numbers safely
def number(value, default=0):
    try:
        if pd.isna(value) or value == "":
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


# Handle empty values
def display_value(value, default="—"):
    if value is None or pd.isna(value):
        return default

    if str(value).strip() == "":
        return default

    return value


# Classify patient alert
def classify_alert(row):
    raw = str(row.get("alert_status", "none")).strip().lower()

    suspected = number(row.get("suspected_fall_event", 0))
    exit_attempt = number(row.get("bed_exit_attempt", 0))
    risk = number(row.get("fall_risk_score_0_100", 0))

    position = str(
        row.get("patient_position", "")
    ).lower()

    if suspected == 1 or raw in {
        "critical", "high_priority", "emergency"
    }:
        return "Emergency"

    if (
        exit_attempt == 1
        or raw == "warning"
        or risk >= 60
        or "edge_of_bed" in position
        or "bed_exit" in position
    ):
        return "Warning"

    return "Normal"


# Create notification message
def notification_message(record, alert):
    return (
        f"SMART HOSPITAL BED {alert.upper()} ALERT\n"
        f"Bed ID: {record['bed_id']}\n"
        f"Patient ID: {record['patient_id']}\n"
        f"Fall risk score: "
        f"{record['fall_risk_score_0_100']}/100\n"
        f"Position: {record['patient_position']}\n"
        f"Heart rate: "
        f"{record['heart_rate_bpm_simulated']} BPM\n"
        f"SpO2: {record['spo2_percent_simulated']}%\n"
        f"Bed exit attempt: {record['bed_exit_attempt']}\n"
        f"Suspected fall: {record['suspected_fall_event']}\n"
        f"Time: {record['timestamp']}\n\n"
        "Student project prototype alert. "
        "Please verify the patient's condition."
    )


# Send email alert (optional)
def send_email_alert(subject, body):
    host = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
    port = int(os.getenv("SMTP_PORT", "465"))
    username = os.getenv("SMTP_USERNAME", "").strip()
    password = os.getenv("SMTP_PASSWORD", "").replace(" ", "").strip()
    sender = os.getenv("ALERT_EMAIL_FROM", username).strip()
    recipient = os.getenv("ALERT_EMAIL_TO", "").strip()

    
    if not all([username, password, sender, recipient]):
      return False, "Email settings are incomplete. Check your .env file."

    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = sender
        msg["To"] = recipient
        msg.set_content(body)

        with smtplib.SMTP_SSL(host, port, timeout=30, context=ssl.create_default_context()) as server:
          server.set_debuglevel(1)
          print("SMTP username loaded:", bool(username))
          print("SMTP password loaded:", bool(password))
          print("Sender loaded:", bool(sender))
          print("Recipient loaded:", bool(recipient))
          print("Starting Gmail login...")
          server.login(username, password)
          print("Gmail login successful")
          server.send_message(msg)
          print("Email message submitted")

        print("Email sent successfully to:", recipient)
        return True, "Email sent successfully."

    except Exception as exc:
        message = f"Email failed: {exc}"
        print(message)
        return False, message


# Send WhatsApp alert through Twilio (optional)
def send_whatsapp_alert(body):
    account_sid = os.getenv(
        "TWILIO_ACCOUNT_SID", ""
    ).strip()

    auth_token = os.getenv(
        "TWILIO_AUTH_TOKEN", ""
    ).strip()

    sender = os.getenv(
        "TWILIO_WHATSAPP_FROM", ""
    ).strip()

    recipient = os.getenv(
        "ALERT_WHATSAPP_TO", ""
    ).strip()

    if not all([
        account_sid, auth_token, sender, recipient
    ]):
        return False, "WhatsApp is not configured."

    try:
        from urllib.parse import urlencode
        from urllib.request import Request, urlopen
        import base64

        url = (
            "https://api.twilio.com/2010-04-01/"
            f"Accounts/{account_sid}/Messages.json"
        )

        payload = urlencode({
            "From": sender,
            "To": recipient,
            "Body": body
        }).encode()

        auth = base64.b64encode(
            f"{account_sid}:{auth_token}".encode()
        ).decode()

        req = Request(
            url,
            data=payload,
            headers={
                "Authorization": f"Basic {auth}",
                "Content-Type":
                    "application/x-www-form-urlencoded"
            },
            method="POST"
        )

        with urlopen(req, timeout=20) as response:
            if 200 <= response.status < 300:
                return True, "WhatsApp message submitted."

        return False, "WhatsApp message could not be sent."

    except Exception as exc:
        print(f"WhatsApp notification failed: {exc}")
        return False, f"WhatsApp failed: {exc}"


# Send notifications only for Warning or Emergency
def notify_if_needed(record, alert):
    if alert == "Normal":
        return []

    body = notification_message(record, alert)

    subject = (
        f"Smart Hospital Bed {alert} Alert - "
        f"{record['bed_id']}"
    )

    results = []

    if os.getenv(
        "SEND_EMAIL_ALERTS", "false"
    ).lower() == "true":
        results.append((
            "Email",
            *send_email_alert(subject, body)
        ))

    if os.getenv(
        "SEND_WHATSAPP_ALERTS", "false"
    ).lower() == "true":
        results.append((
            "WhatsApp",
            *send_whatsapp_alert(body)
        ))

    if not results:
        results.append((
            "Notifications",
            False,
            "No notification channel is enabled."
        ))

    return results


# Build dashboard data
def build_dashboard():
    df = load_data()

    if df.empty:
        return {
            "error": (
                "No dataset records found. "
                "Enter a patient record below."
            ),
            "total_rows": 0,
            "total_beds": 0,
            "total_patients": 0,
            "warnings": 0,
            "emergencies": 0,
            "patients": [],
            "alerts": [],
            "trend": [],
            "risk_distribution": {
                "Low": 0,
                "Medium": 0,
                "High": 0,
                "Critical": 0
            },
            "alert_counts": {
                "Normal": 0,
                "Warning": 0,
                "Emergency": 0
            }
        }

    if "bed_id" in df.columns:
        latest = df.drop_duplicates(
            subset=["bed_id"],
            keep="last"
        )
    else:
        latest = df.tail(10)

    patients = []

    for _, row in latest.iterrows():
        risk = int(
            number(row.get("fall_risk_score_0_100", 0))
        )

        alert = classify_alert(row)

        patients.append({
            "bed_id": str(
                display_value(row.get("bed_id"), "Unknown")
            ),
            "patient_id": str(
                display_value(row.get("patient_id"), "—")
            ),
            "heart_rate": int(
                number(row.get("heart_rate_bpm_simulated", 0))
            ),
            "spo2": round(
                number(row.get("spo2_percent_simulated", 0)), 1
            ),
            "pressure_left": round(
                number(row.get("pressure_left_kg", 0)), 1
            ),
            "pressure_right": round(
                number(row.get("pressure_right_kg", 0)), 1
            ),
            "movement": round(
                number(row.get("movement_level_0_1", 0)), 2
            ),
            "position": str(
                display_value(
                    row.get("patient_position"), "Unknown"
                )
            ).replace("_", " ").title(),
            "risk": risk,
            "risk_level": str(
                display_value(
                    row.get("fall_risk_level"), "unknown"
                )
            ).title(),
            "exit_attempt": int(
                number(row.get("bed_exit_attempt", 0))
            ),
            "suspected_fall": int(
                number(row.get("suspected_fall_event", 0))
            ),
            "event": str(
                display_value(row.get("event_label"), "normal")
            ).replace("_", " ").title(),
            "alert": alert,
            "timestamp": str(
                display_value(row.get("timestamp"), "—")
            )
        })

    patients.sort(
        key=lambda p: (
            {
                "Emergency": 0,
                "Warning": 1,
                "Normal": 2
            }.get(p["alert"], 3),
            -p["risk"]
        )
    )

    alert_counts = {
        name: sum(
            p["alert"] == name for p in patients
        )
        for name in ["Normal", "Warning", "Emergency"]
    }

    alerts = [
        {
            "bed_id": p["bed_id"],
            "alert": p["alert"],
            "risk": p["risk"],
            "position": p["position"],
            "event": p["event"],
            "timestamp": p["timestamp"]
        }
        for p in patients
        if p["alert"] != "Normal"
    ][:8]

    risk_distribution = {
        "Low": 0,
        "Medium": 0,
        "High": 0,
        "Critical": 0
    }

    for p in patients:
        key = p["risk_level"]

        if key not in risk_distribution:
            if p["risk"] < 30:
                key = "Low"
            elif p["risk"] < 60:
                key = "Medium"
            elif p["risk"] < 80:
                key = "High"
            else:
                key = "Critical"

        risk_distribution[key] += 1

    trend = []

    if (
        "bed_id" in df.columns
        and "heart_rate_bpm_simulated" in df.columns
        and patients
    ):
        chosen_bed = patients[0]["bed_id"]

        source = df[
            df["bed_id"].astype(str) == chosen_bed
        ].tail(20)

        for _, row in source.iterrows():
            trend.append({
                "label": str(
                    row.get("timestamp", "")
                )[-5:],
                "heart_rate": number(
                    row.get("heart_rate_bpm_simulated", 0)
                ),
                "risk": number(
                    row.get("fall_risk_score_0_100", 0)
                )
            })

    return {
        "error": None,
        "total_rows": len(df),
        "total_beds": (
            int(df["bed_id"].nunique())
            if "bed_id" in df.columns
            else len(patients)
        ),
        "total_patients": len(patients),
        "warnings": alert_counts["Warning"],
        "emergencies": alert_counts["Emergency"],
        "patients": patients,
        "alerts": alerts,
        "trend": trend,
        "risk_distribution": risk_distribution,
        "alert_counts": alert_counts
    }


# Main dashboard page
# Demo accounts for the project
DEMO_USERS = {
    "admin": {
        "password": "Admin@123",
        "role": "Admin"
    },
    "doctor": {
        "password": "Doctor@123",
        "role": "Doctor"
    }
}


# Login page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = DEMO_USERS.get(username)

        if user and user["password"] == password:
            session["username"] = username
            session["role"] = user["role"]
            return redirect(url_for("index"))

        return render_template(
            "login.html",
            error="Invalid username or password."
        )

    return render_template("login.html")
@app.route("/")
def index():
    return render_template(
        "index.html",
        dashboard=build_dashboard()
    )


# THIS ROUTE FIXES YOUR BUILDERROR
@app.route("/add_patient", methods=["POST"])
def add_patient():
    bed_id = request.form.get(
        "bed_id", ""
    ).strip().upper()

    patient_id = request.form.get(
        "patient_id", ""
    ).strip().upper()

    if not bed_id or not patient_id:
        flash(
            "Please enter both Bed ID and Patient ID.",
            "error"
        )
        return redirect(
            url_for("index") + "#manual-entry"
        )

    def form_number(name, default=0):
        try:
            return float(
                request.form.get(name, default)
            )
        except (TypeError, ValueError):
            return float(default)

    risk = max(
        0,
        min(
            100,
            int(form_number("fall_risk_score_0_100"))
        )
    )

    movement = max(
        0,
        min(1, form_number("movement_level_0_1"))
    )

    exit_attempt = int(
        form_number("bed_exit_attempt")
    )

    suspected_fall = int(
        form_number("suspected_fall_event")
    )

    position = request.form.get(
        "patient_position", "lying_center"
    )

    risk_level = (
        "low" if risk < 30
        else "medium" if risk < 60
        else "high" if risk < 80
        else "critical"
    )

    if suspected_fall == 1:
        alert_status = "critical"
    elif (
        exit_attempt == 1
        or risk >= 60
        or position in {"edge_of_bed", "bed_exit"}
    ):
        alert_status = "warning"
    else:
        alert_status = "none"

    record = {
        "timestamp": datetime.now().strftime(
            "%d-%m-%Y %H:%M"
        ),
        "bed_id": bed_id,
        "patient_id": patient_id,
        "pressure_left_kg": form_number(
            "pressure_left_kg"
        ),
        "pressure_right_kg": form_number(
            "pressure_right_kg"
        ),
        "patient_position": position,
        "movement_level_0_1": round(movement, 3),
        "heart_rate_bpm_simulated": int(
            form_number("heart_rate_bpm_simulated")
        ),
        "spo2_percent_simulated": round(
            form_number("spo2_percent_simulated"), 1
        ),
        "fall_risk_score_0_100": risk,
        "fall_risk_level": risk_level,
        "bed_exit_attempt": exit_attempt,
        "suspected_fall_event": suspected_fall,
        "event_label": request.form.get(
            "event_label", "normal"
        ),
        "alert_status": alert_status,
        "data_source": "manual_entry"
    }

    new_df = pd.DataFrame(
        [record],
        columns=COLUMNS
    )

    if MANUAL_FILE.exists():
        new_df.to_csv(
            MANUAL_FILE,
            mode="a",
            header=False,
            index=False
        )
    else:
        new_df.to_csv(
            MANUAL_FILE,
            index=False
        )

    alert = classify_alert(record)
    notification_results = notify_if_needed(
        record, alert
    )

    if alert == "Normal":
        flash(
            f"Record for {bed_id} saved. "
            "No notification sent because status is Normal.",
            "success"
        )
    else:
        sent = [
            channel
            for channel, ok, _ in notification_results
            if ok
        ]

        details = "; ".join(
            f"{channel}: {message}"
            for channel, _, message in notification_results
        )

        if sent:
            flash(
                f"{alert} saved for {bed_id}. "
                f"Notification submitted via {', '.join(sent)}. "
                f"{details}",
                "success"
            )
        else:
            flash(
                f"{alert} saved for {bed_id}, "
                f"but no notification was sent. {details}",
                "error"
            )

    return redirect(
        url_for("index") + "#patients"
    )


# Dashboard API
@app.route("/api/dashboard")
def dashboard_api():
    return jsonify(build_dashboard())


# Individual bed/patient API
@app.route("/api/patient/<bed_id>")
def patient_api(bed_id):
    data = build_dashboard()

    patient = next(
        (
            p for p in data.get("patients", [])
            if p["bed_id"] == bed_id
        ),
        None
    )

    if not patient:
        return jsonify({
            "error": "Bed not found"
        }), 404

    return jsonify(patient)


if __name__ == "__main__":
    print("Smart Hospital Bed Application Started")
    print("Login Page: http://127.0.0.1:5000/login")
    app.run(debug=True)