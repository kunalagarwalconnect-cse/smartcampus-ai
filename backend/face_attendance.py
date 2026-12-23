import cv2
import face_recognition
import os
import sqlite3
from datetime import datetime


# -------------------------
# LOAD DATASET
# -------------------------

dataset_path = "../dataset"

known_encodings = []
known_names = []

for file in os.listdir(dataset_path):

    path = os.path.join(dataset_path, file)

    image = face_recognition.load_image_file(path)
    encodings = face_recognition.face_encodings(image)

    if len(encodings) > 0:
        known_encodings.append(encodings[0])
        known_names.append(file.split(".")[0])


# -------------------------
# MARK ATTENDANCE
# -------------------------

def mark_attendance(name):

    conn = sqlite3.connect("../database/attendance.db")
    cursor = conn.cursor()

    today = datetime.now().strftime("%Y-%m-%d")
    time = datetime.now().strftime("%H:%M:%S")

    # prevent duplicate attendance in same day
    cursor.execute(
        "SELECT * FROM attendance WHERE name=? AND date=?",
        (name, today)
    )

    data = cursor.fetchone()

    if data is None:

        cursor.execute(
            "INSERT INTO attendance (name,date,time) VALUES (?,?,?)",
            (name, today, time)
        )

        conn.commit()

    conn.close()


# -------------------------
# START CAMERA
# -------------------------

def start_camera():

    camera = cv2.VideoCapture(0)

    while True:

        ret, frame = camera.read()

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        faces = face_recognition.face_locations(rgb_frame)
        encodings = face_recognition.face_encodings(rgb_frame, faces)

        for encoding, face in zip(encodings, faces):

            matches = face_recognition.compare_faces(
                known_encodings,
                encoding
            )

            name = "Unknown"

            if True in matches:
                index = matches.index(True)
                name = known_names[index]
                mark_attendance(name)

            top, right, bottom, left = face

            cv2.rectangle(frame,(left,top),(right,bottom),(0,255,0),2)

            cv2.putText(
                frame,
                name,
                (left,top-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0,255,0),
                2
            )

        cv2.imshow("SmartCampus AI Attendance", frame)

        if cv2.waitKey(1) == 13:
            break

    camera.release()
    cv2.destroyAllWindows()