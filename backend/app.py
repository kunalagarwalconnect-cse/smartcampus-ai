from flask import Flask, render_template, request, redirect, url_for, jsonify, Response
import sqlite3
import os
import cv2
import face_recognition
import numpy as np
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)

# ==============================
# GLOBALS
# ==============================

attendance_buffer = {}
last_marked_time = {}

# ==============================
# PATHS
# ==============================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, "../database/attendance.db")

UPLOAD_FOLDER = os.path.join(BASE_DIR, "../uploads")
NOTES_FOLDER = os.path.join(UPLOAD_FOLDER, "notes")
ASSIGN_FOLDER = os.path.join(UPLOAD_FOLDER, "assignments")
PYQ_FOLDER = os.path.join(UPLOAD_FOLDER, "pyq")

DATASET_PATH = os.path.join(BASE_DIR, "../dataset")

os.makedirs(NOTES_FOLDER, exist_ok=True)
os.makedirs(ASSIGN_FOLDER, exist_ok=True)
os.makedirs(PYQ_FOLDER, exist_ok=True)

# ==============================
# DATABASE
# ==============================

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        date TEXT,
        time TEXT
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS leave_applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        reason TEXT,
        date TEXT,
        status TEXT
    )
    ''')

    conn.commit()
    conn.close()


init_db()
print("DB PATH:", DB_PATH)

# ==============================
# LOAD FACE DATA
# ==============================

known_encodings = []
known_names = []

for file in os.listdir(DATASET_PATH):

    path = os.path.join(DATASET_PATH, file)

    try:
        image = face_recognition.load_image_file(path)
        encodings = face_recognition.face_encodings(image)

        if len(encodings) > 0:
            known_encodings.append(encodings[0])
            known_names.append(file.split(".")[0])

    except:
        print("Skipping invalid image:", file)

# ==============================
# ATTENDANCE FUNCTION
# ==============================

def mark_attendance(name):
    global last_marked_time

    now = datetime.now()

    # ⛔ prevent spam (only allow every 20 sec per person)
    if name in last_marked_time:
        diff = (now - last_marked_time[name]).seconds
        if diff < 20:
            return

    conn = get_db()
    cursor = conn.cursor()

    date = now.strftime("%Y-%m-%d")
    time_now = now.strftime("%H:%M:%S")

    # ✅ ALWAYS insert (no duplicate check)
    cursor.execute(
        "INSERT INTO attendance (name,date,time) VALUES (?,?,?)",
        (name, date, time_now)
    )

    conn.commit()
    conn.close()

    last_marked_time[name] = now

# ==============================
# CAMERA (FIXED VERSION)
# ==============================

def generate_frames():
    print("Camera started...")

    video = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not video.isOpened():
        print("❌ Camera not opening")
        return

    video.set(3, 640)
    video.set(4, 480)

    while video.isOpened():

        success, frame = video.read()

        if not success:
            print("❌ Frame not captured")
            break

        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small)
        face_encodings = face_recognition.face_encodings(rgb_small, face_locations)

        for encoding, face in zip(face_encodings, face_locations):

            distances = face_recognition.face_distance(known_encodings, encoding)
            name = "Unknown"

            if len(distances) > 0:
                best_match_index = np.argmin(distances)

                if distances[best_match_index] < 0.6:
                    name = known_names[best_match_index]

                    if name != "Unknown":

                        if name not in attendance_buffer:
                            attendance_buffer[name] = 1
                        else:
                            attendance_buffer[name] += 1

                        if attendance_buffer[name] >= 5:
                            mark_attendance(name)
                            attendance_buffer[name] = 0

            # draw box
            top, right, bottom, left = face

            top *= 4
            right *= 4
            bottom *= 4
            left *= 4

            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.putText(
                frame,
                name,
                (left, top - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


@app.route("/video_feed")
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')
    # ==============================
# LANDING + LOGIN
# ==============================

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if username == "kunal" and password == "123":
            return redirect(url_for("home"))

    return render_template("login.html")


# ==============================
# DASHBOARD
# ==============================

@app.route("/home")
def home():

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(DISTINCT name) FROM attendance")
    total_students = cursor.fetchone()[0] or 0

    today = datetime.now().strftime("%Y-%m-%d")

    cursor.execute("SELECT COUNT(*) FROM attendance WHERE date=?", (today,))
    attendance_today = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM leave_applications WHERE status='Pending'")
    pending_leaves = cursor.fetchone()[0] or 0

    notices = 4

    conn.close()

    return render_template(
        "home.html",
        total_students=total_students,
        attendance_today=attendance_today,
        pending_leaves=pending_leaves,
        notices=notices
    )


# ==============================
# ATTENDANCE PAGE
# ==============================

@app.route("/attendance")
def attendance():

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM attendance ORDER BY id DESC")
    records = cursor.fetchall()

    conn.close()

    return render_template("attendance.html", records=records)


@app.route("/get_attendance")
def get_attendance():

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM attendance ORDER BY id DESC")
    data = cursor.fetchall()

    conn.close()

    result = []

    for row in data:
        result.append({
            "name": row["name"],
            "date": row["date"],
            "time": row["time"]
        })

    return jsonify(result)


# ==============================
# LEARNING HUB
# ==============================

@app.route("/learning")
def learning():

    notes = os.listdir(NOTES_FOLDER)
    assignments = os.listdir(ASSIGN_FOLDER)
    pyq = os.listdir(PYQ_FOLDER)

    return render_template(
        "learning.html",
        notes=notes,
        assignments=assignments,
        pyq=pyq
    )


@app.route("/upload_notes", methods=["POST"])
def upload_notes():
    file = request.files["file"]
    file.save(os.path.join(NOTES_FOLDER, secure_filename(file.filename)))
    return redirect(url_for("learning"))


@app.route("/upload_assignment", methods=["POST"])
def upload_assignment():
    file = request.files["file"]
    file.save(os.path.join(ASSIGN_FOLDER, secure_filename(file.filename)))
    return redirect(url_for("learning"))


@app.route("/upload_pyq", methods=["POST"])
def upload_pyq():
    file = request.files["file"]
    file.save(os.path.join(PYQ_FOLDER, secure_filename(file.filename)))
    return redirect(url_for("learning"))


# ==============================
# LEAVE APPLICATION
# ==============================

@app.route("/leave", methods=["GET", "POST"])
def leave():

    conn = get_db()
    cursor = conn.cursor()

    if request.method == "POST":

        name = request.form.get("name")
        reason = request.form.get("reason")
        date = request.form.get("date")

        cursor.execute(
            "INSERT INTO leave_applications (name,reason,date,status) VALUES (?,?,?,?)",
            (name, reason, date, "Pending")
        )

        conn.commit()

    cursor.execute("SELECT * FROM leave_applications ORDER BY id DESC")
    leaves = cursor.fetchall()

    conn.close()

    return render_template("leave.html", leaves=leaves)


# ==============================
# NOTICES
# ==============================

@app.route("/notices")
def notices():
    return render_template("notices.html")


# ==============================
# AI CHATBOT
# ==============================

@app.route("/chatbot")
def chatbot():
    return render_template("chatbot.html")


@app.route("/ask_ai", methods=["POST"])
def ask_ai():

    data = request.get_json()
    question = data.get("question")

    answer = f"SmartCampus AI: You asked '{question}'. I can help with academics, attendance, and learning resources."

    return jsonify({"answer": answer})


# ==============================
# ANALYTICS
# ==============================

@app.route("/analytics")
def analytics():

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name, COUNT(*) 
        FROM attendance
        GROUP BY name
    """)

    data = cursor.fetchall()

    names = []
    counts = []

    for row in data:
        names.append(row[0])
        counts.append(row[1])

    conn.close()

    return render_template(
        "analytics.html",
        names=names,
        counts=counts
    )
    
@app.route("/misc")
def misc():
    return render_template("misc.html")


# ==============================
# RUN APP
# ==============================

if __name__ == "__main__":
    app.run(debug=False)