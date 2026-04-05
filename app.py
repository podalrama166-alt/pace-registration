from flask import Flask, render_template, request
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import qrcode
import os
import smtplib
import json

app = Flask(__name__)

# ---------------- GOOGLE SHEETS SETUP ---------------- #

scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

# For Render (Environment Variable)
creds_dict = json.loads(os.environ['GOOGLE_CREDENTIALS'])
creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
client = gspread.authorize(creds)

sheet = client.open("PACE STUDENTS").sheet1

# ---------------- EMAIL SETUP ---------------- #

EMAIL = "podalrama166@gmail.com"
PASSWORD = "Pace2026"

# ---------------- ROUTES ---------------- #

@app.route('/')
def home():
    return render_template('form.html')

@app.route('/submit', methods=['POST'])
def submit():
    name = request.form['name']
    father = request.form['father']
    course = request.form['course']
    phone = request.form['phone']
    address = request.form['address']

    # Generate Student ID
    total = len(sheet.get_all_records()) + 1
    student_id = "PACE" + str(total).zfill(4)

    # Save to Google Sheet
    sheet.append_row([student_id, name, father, course, phone, address])

    # Generate QR Code
    qr_data = f"ID: {student_id}\nName: {name}\nCourse: {course}"
    img = qrcode.make(qr_data)

    # Ensure static folder exists
    if not os.path.exists("static"):
        os.makedirs("static")

    qr_path = f"static/{student_id}.png"
    img.save(qr_path)

    # Send Email
    try:
        message = f"""
        NEW STUDENT REGISTRATION

        ID: {student_id}
        Name: {name}
        Father Name: {father}
        Course: {course}
        Phone: {phone}
        Address: {address}
        """

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(EMAIL, PASSWORD)
        server.sendmail(EMAIL, EMAIL, message)
        server.quit()

    except Exception as e:
        print("Email Error:", e)

    return render_template('success.html', student_id=student_id, qr=qr_path)

# ---------------- RUN APP ---------------- #

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)