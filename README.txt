SMART HOSPITAL BED DASHBOARD - RUN GUIDE

1. Extract this ZIP file.
2. Open the extracted smart_hospital_webapp folder in VS Code.
3. Open Terminal > New Terminal.
4. (Recommended) Create a virtual environment:
   Windows:
     py -m venv .venv
     .venv\Scripts\activate
5. Install dependencies:
     python -m pip install -r requirements.txt
6. Start the app:
     python app.py
7. Open this address in your browser:
     http://127.0.0.1:5000

FILES
- app.py: Flask backend and CSV processing
- templates/index.html: dashboard page
- static/style.css: dashboard design and responsive layout
- smart_hospital_bed_fall_prediction_dataset(1).csv: provided dataset
- requirements.txt: Python packages

NOTES
- The dashboard uses the most recent record per bed from the included CSV.
- The included CSV contains simulated data, not real patient measurements.
- Chart.js and Google Fonts use online CDNs; charts/fonts may not load without internet.
- This is a student project prototype, not a medical device. It does not send real alerts.
- Alert classification rules are simple demo logic and must be validated before real-world use.

MANUAL DATA ENTRY UPDATE
- Open the dashboard and scroll to "Enter Patient Data Manually".
- Fill in Bed ID, Patient ID and the available sensor/event fields.
- Click "Save Patient Record".
- A new manual_entries.csv file is created automatically and the dashboard shows the latest record for that bed.
- The original dataset file is not overwritten.
