from flask import Flask, render_template, request, jsonify
import numpy as np
import pickle
from PIL import Image
import io
import base64
import sqlite3
from datetime import datetime
import os

# Simple CNN implementation (same as in train.py)
class SimpleCNN:
    def __init__(self):
        self.weights = np.random.randn(10, 224*224*3) * 0.01
        self.bias = np.zeros(10)

    def preprocess_image(self, image):
        img = image.resize((224, 224))
        img_array = np.array(img) / 255.0
        return img_array.flatten()

    def predict(self, image_array):
    
        features = image_array.flatten()
        scores = np.dot(self.weights, features) + self.bias
        probs = 1 / (1 + np.exp(-scores))  # sigmoid
        return np.mean(probs)  # Simple average for binary classification
app = Flask(__name__)

# Load the trained model
try:
    with open('model/drowsiness_model.pkl', 'rb') as f:
        model = pickle.load(f)
except:
    # If loading fails, create a new instance
    model = SimpleCNN()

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

def preprocess_image(image):
    
    image_array = np.array(image, dtype=np.float32) / 255.0
    return image_array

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

        processed_image = preprocess_image(image)
        prediction = model.predict(processed_image)
        confidence = float(prediction)
        state = 'Drowsy' if confidence > 0.5 else 'Alert'

        # Store in database
        conn = sqlite3.connect('drowsiness_history.db')
        c = conn.cursor()
        c.execute("INSERT INTO detections (timestamp, state, confidence) VALUES (?, ?, ?)",
                  (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), state, confidence))
        conn.commit()
        conn.close()

        return jsonify({'state': state, 'confidence': confidence})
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
