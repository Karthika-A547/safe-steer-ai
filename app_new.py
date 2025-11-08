from flask import Flask, render_template, request, jsonify
import cv2
import numpy as np
import mediapipe as mp
from scipy.spatial import distance as dist
import imutils
from PIL import Image
import io
import base64
import sqlite3
from datetime import datetime
import threading
import time

app = Flask(__name__)

# Initialize MediaPipe Face Mesh
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True,
                                  min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Eye landmarks indices for EAR calculation
LEFT_EYE = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
RIGHT_EYE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]

# EAR threshold and consecutive frames
EAR_THRESH = 0.25
EAR_CONSEC_FRAMES = 20

# Global variables for drowsiness detection
counter = 0
alarm_on = False

def eye_aspect_ratio(eye):
    # Vertical eye landmarks
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    # Horizontal eye landmark
    C = dist.euclidean(eye[0], eye[3])
    # EAR calculation
    ear = (A + B) / (2.0 * C)
    return ear

def detect_drowsiness(frame):
    global counter, alarm_on

    # Convert to RGB for MediaPipe
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb_frame)

    if results.multi_face_landmarks:
        for face_landmarks in results.multi_face_landmarks:
            # Extract eye coordinates
            left_eye = np.array([(face_landmarks.landmark[i].x * frame.shape[1],
                                  face_landmarks.landmark[i].y * frame.shape[0]) for i in LEFT_EYE], dtype=np.int32)
            right_eye = np.array([(face_landmarks.landmark[i].x * frame.shape[1],
                                   face_landmarks.landmark[i].y * frame.shape[0]) for i in RIGHT_EYE], dtype=np.int32)

            # Calculate EAR for both eyes
            left_ear = eye_aspect_ratio(left_eye)
            right_ear = eye_aspect_ratio(right_eye)
            ear = (left_ear + right_ear) / 2.0

            # Check if EAR is below threshold
            if ear < EAR_THRESH:
                counter += 1
                if counter >= EAR_CONSEC_FRAMES:
                    alarm_on = True
                    return "Drowsy", ear
            else:
                counter = 0
                alarm_on = False
                return "Alert", ear

    return "No Face Detected", 0.0

# Database setup
def init_db():
    conn = sqlite3.connect('drowsiness_history.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS detections
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  timestamp TEXT,
                  state TEXT,
                  confidence REAL)''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/detect')
def detect():
    return render_template('detect.html')

@app.route('/history')
def history():
    return render_template('history.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        image_data = data['image']
        image_data = image_data.split(',')[1]  # Remove data:image/jpeg;base64,
        image = Image.open(io.BytesIO(base64.b64decode(image_data)))

        # Convert PIL to OpenCV format
        frame = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # Detect drowsiness using EAR
        state, ear = detect_drowsiness(frame)

        # Store in database
        conn = sqlite3.connect('drowsiness_history.db')
        c = conn.cursor()
        c.execute("INSERT INTO detections (timestamp, state, confidence) VALUES (?, ?, ?)",
                  (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), state, ear))
        conn.commit()
        conn.close()

        return jsonify({'state': state, 'confidence': ear})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/history_data')
def history_data():
    conn = sqlite3.connect('drowsiness_history.db')
    c = conn.cursor()
    c.execute("SELECT timestamp, state, confidence FROM detections ORDER BY timestamp DESC")
    rows = c.fetchall()
    conn.close()

    history = [{'timestamp': row[0], 'state': row[1], 'confidence': row[2]} for row in rows]
    return jsonify(history)

@app.route('/clear_history', methods=['POST'])
def clear_history():
    try:
        conn = sqlite3.connect('drowsiness_history.db')
        c = conn.cursor()
        c.execute("DELETE FROM detections")
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
