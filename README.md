# SmartCampus AI
A Flask campus portal with face-recognition attendance.

## Features
- Attendance marked from a webcam using face recognition
- Attendance records and analytics, leave applications
- Upload of notes, assignments and previous papers
- Chatbot page (placeholder)

## Tech
Python, Flask, OpenCV, face_recognition, NumPy, SQLite

## Setup
1. `pip install -r requirements.txt`
2. Add one photo per person to `dataset/`, named after the person.
3. `cd backend` and run `python app.py`

## Limitations
The login is a demo only and does not protect pages. The camera setting is for Windows.
