# AI-Patient-Safety-Emergency-Alert-System
# 🏥 AI-Based Smart Hospital Bed with Early Fall Prediction and Intelligent Emergency Alert System

<p align="center">
  <b>An Intelligent Patient Safety and Monitoring System</b>
</p>

<p align="center">
  A Flask-based healthcare monitoring application designed to monitor patient conditions, identify potential fall risks, and notify healthcare professionals about warning and emergency situations.
</p>

---

## 📌 About the Project

The **AI-Based Smart Hospital Bed with Early Fall Prediction and Intelligent Emergency Alert System** is a healthcare technology project developed to improve patient safety and support hospital staff in monitoring patients.

The system collects and manages patient-related information such as heart rate, SpO₂ level, pressure distribution, body position, movement, and fall-risk scores.

It displays patient information through a centralized dashboard and classifies patient conditions into three alert categories:

- 🟢 **Normal** – No immediate warning condition detected.
- 🟡 **Warning** – A possible risk or unusual patient activity is detected.
- 🔴 **Emergency** – A suspected fall or critical alert condition is identified.

When a warning or emergency condition occurs, the system can send notifications to the configured healthcare professional through Email or WhatsApp.

The main objective is to support early identification of possible patient safety risks and help medical staff respond promptly.

## 🎯 Project Objectives

- Monitor important patient health and movement information.
- Identify possible patient fall-risk situations.
- Display patient information in a centralized dashboard.
- Classify patient conditions into Normal, Warning, and Emergency.
- Generate alerts when warning or emergency conditions are detected.
- Notify doctors or authorized healthcare professionals.
- Maintain patient records using CSV files.
- Support better patient safety and hospital monitoring.

## ✨ Key Features

### 1. Secure Login System
- Separate login access for Admin and Doctor demo roles.
- Login validation.
- Session-based access.

### 2. Patient Monitoring Dashboard
- Displays patient and bed information.
- Shows heart rate and SpO₂ readings.
- Displays left and right pressure values.
- Monitors patient position and movement.
- Shows fall-risk scores and alert status.

### 3. Fall-Risk Monitoring
- Uses patient monitoring records and fall-risk scores.
- Identifies possible bed-exit attempts.
- Considers patient position and suspected fall events.
- Displays risk levels such as Low, Medium, High, and Critical.

### 4. Intelligent Alert Classification

The system classifies patient conditions into three categories:

| Alert | Description |
|---|---|
| 🟢 Normal | No warning condition identified |
| 🟡 Warning | Possible fall risk or bed-exit attempt |
| 🔴 Emergency | Suspected fall or critical condition |

### 5. Emergency Notification System

The system supports optional notifications:

- Email notifications using SMTP/Gmail.
- WhatsApp notifications through the Twilio API.
- Notifications for Warning and Emergency conditions.

### 6. Manual Patient Data Entry

Authorized users can enter patient monitoring information manually.

The entered information is stored in `manual_entries.csv` and included in the dashboard.

### 7. Data Visualization and Monitoring

The dashboard provides:
- Patient monitoring information.
- Alert summaries.
- Fall-risk distribution.
- Heart-rate trends.
- Fall-risk trends.
- Bed-wise patient information.

## 🩺 Patient Monitoring Parameters

| Parameter | Description |
|---|---|
| Heart Rate | Number of heartbeats per minute (BPM) |
| SpO₂ | Peripheral Oxygen Saturation; indicates blood oxygen saturation |
| Left Pressure | Pressure recorded on the left side of the bed |
| Right Pressure | Pressure recorded on the right side of the bed |
| Patient Position | Current patient position on the bed |
| Movement Level | Represents the patient's movement activity |
| Fall-Risk Score | A score between 0 and 100 representing the recorded fall risk |

## ⚙️ How the System Works

1. Patient monitoring records are loaded from the dataset.
2. Users can also enter patient information manually.
3. The application processes the available patient information.
4. The system checks fall-risk scores, patient position, bed-exit attempts, and suspected fall events.
5. Patient conditions are classified as Normal, Warning, or Emergency.
6. The dashboard displays patient details and alert information.
7. If a Warning or Emergency condition is detected, the configured notification channels can send alerts to the doctor.

### System Workflow

```text
       Patient Information
                |
                v
       Patient Data Collection
                |
                v
       Data Processing
                |
                v
       Fall-Risk Assessment
                |
                v
       Alert Classification
                |
        +-------+-------+
        |       |       |
        v       v       v
      Normal Warning Emergency
        |       |       |
        v       v       v
     Dashboard Dashboard Dashboard
                |
                v
       Notification System
                |
                v
        Doctor / Medical Staff
```

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Flask | Backend web application framework |
| Pandas | Dataset processing and management |
| HTML | Dashboard and login page structure |
| CSS | User interface styling |
| JavaScript | Dashboard interactions, where implemented |
| CSV | Patient data storage |
| SMTP / Gmail | Email notifications |
| Twilio API | Optional WhatsApp notifications |
| Visual Studio Code | Development environment |
| Git & GitHub | Version control and project hosting |

## 📂 Project Structure

```text
AI-Patient-Safety-Emergency-Alert-System/
│
├── app.py
│
├── templates/
│   ├── index.html
│   └── login.html
│
├── static/
│   └── style.css
│
├── smart_hospital_bed_fall_prediction_dataset(1).csv
│
├── manual_entries.csv
│
├── requirements.txt
│
├── .env
│
├── .gitignore
│
└── README.md
```

**Note:** Flask uses the `templates` directory for HTML files and the `static` directory for CSS and other static assets. Organize the existing HTML and CSS files accordingly, keeping their references consistent with `app.py`.

## 💻 Installation and Setup

Follow these steps to run the project on your local computer.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Subhashree76/AI-Patient-Safety-Emergency-Alert-System.git
```

### Step 2: Open the Project Folder

```bash
cd AI-Patient-Safety-Emergency-Alert-System
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment.

**For Windows:**

```bash
venv\Scripts\activate
```

### Step 4: Install Required Libraries

```bash
pip install -r requirements.txt
```

For environment-variable configuration, also install:

```bash
pip install python-dotenv
```

### Step 5: Configure Environment Variables

Create a `.env` file in the project directory.

Add your own configuration:

```env
FLASK_SECRET_KEY=your_secret_key

SMTP_HOST=smtp.gmail.com
SMTP_PORT=465
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_email_app_password
ALERT_EMAIL_FROM=your_email@gmail.com
ALERT_EMAIL_TO=doctor_email@gmail.com

SEND_EMAIL_ALERTS=false
SEND_WHATSAPP_ALERTS=false
```

For WhatsApp notifications, configure the required Twilio credentials separately.

**Important:** Never upload real email passwords, app passwords, Twilio tokens, or other private credentials to GitHub.

### Step 6: Run the Application

```bash
python app.py
```

### Step 7: Open the Application

Open your browser and visit:

```text
http://127.0.0.1:5000/login
```

## 🔐 Demo Login Credentials

The current project contains demo login accounts.

| Role | Username | Password |
|---|---|---|
| Admin | admin | Admin@123 |
| Doctor | doctor | Doctor@123 |

**Note:** These are demonstration credentials from the current source code. They are not suitable for production use. Change them before any real deployment.

## 📊 Dataset Information

The project uses a CSV dataset containing patient monitoring records.

Important dataset features include:

- Timestamp
- Bed ID
- Patient ID
- Left and right pressure
- Patient position
- Movement level
- Heart rate
- SpO₂ percentage
- Fall-risk score
- Fall-risk level
- Bed-exit attempt
- Suspected fall event
- Event label
- Alert status
- Data source

The system also supports additional manually entered records through `manual_entries.csv`.

## 🔔 Alert Classification Logic

The application uses patient record information to classify alerts.

**Normal:**
- No suspected fall event.
- No bed-exit attempt.
- No warning or emergency status.

**Warning:**
- A bed-exit attempt is recorded.
- The fall-risk score reaches the warning threshold.
- The patient is recorded near the edge of the bed.
- A warning status is present.

**Emergency:**
- A suspected fall event is recorded.
- A critical or emergency alert status is present.

## 🚀 Future Enhancements

The following features can be considered for future development:

- Integration with real-time IoT sensors.
- Integration of a trained machine-learning model for fall-risk prediction.
- Real-time patient monitoring.
- Improved notification and alert management.
- Mobile application for doctors and nurses.
- Patient history and report generation.
- Database integration for long-term patient record management.
- Improved authentication and role-based access control.

## ⚠️ Project Limitations

- This version primarily uses CSV-based patient records and manual data entry.
- Heart-rate and SpO₂ fields are identified as simulated in the current dataset.
- The current alert classification uses rule-based conditions and recorded fall-risk scores; it should not be interpreted as a validated clinical AI prediction model.
- Actual hardware sensor integration is not included in this software version.
- The project is an academic prototype and is not intended to replace professional medical monitoring or clinical decisions.

## 🎓 Project Information

**Project Title:** AI-Based Smart Hospital Bed with Early Fall Prediction and Intelligent Emergency Alert System

**Project Type:** Academic Minor Project

**Domain:** Artificial Intelligence | Healthcare Technology | Patient Safety

**Developer:** Subhashree Panda

**GitHub Repository:**  
https://github.com/Subhashree76/AI-Patient-Safety-Emergency-Alert-System

## 👩‍💻 Author

**Subhashree Panda**

Computer Science Engineering

GitHub: [@Subhashree76](https://github.com/Subhashree76)

---

<p align="center">
  <b>Improving Patient Safety Through Intelligent Monitoring and Emergency Alerting.</b>
</p>

⭐ If you find this project interesting, consider giving the repository a star!
