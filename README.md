# Safe Steer AI

A Driver Drowsiness Detection System using AI to monitor driver alertness in real-time.

## Features

- Real-time drowsiness detection using webcam
- Interactive web dashboard with live statistics
- Sound alerts for drowsiness (Web Audio API)
- Prediction history storage with SQLite database
- Session tracking (alert/drowsy counts, session time)
- History analytics and summary statistics
- Clean, modern, responsive UI
- Refresh and clear history functionality

## Tech Stack

- Backend: Python Flask
- Frontend: HTML, CSS, JavaScript
- ML: TensorFlow/Keras CNN model
- Database: SQLite

## Dataset

For demo purposes, we've included a script to generate sample images. For real training, download the dataset from Kaggle: [Driver Drowsiness Detection Dataset](https://www.kaggle.com/datasets/ankushpanday1/drowsy-driver-dataset)

## Setup Instructions

1. **Clone or download the project:**
   ```
   git clone <repository-url>
   cd safe_steer_ai
   ```

2. **Install Python dependencies:**
   ```
   pip install -r requirements.txt
   ```

3. **Generate demo dataset (optional for testing):**
   ```
   python generate_demo_dataset.py
   ```
   This creates sample images for testing the application.

4. **Download and prepare the real dataset (recommended for training):**
   - Download the dataset from the Kaggle link above
   - Extract the dataset to a `data/` directory in the project root
   - The dataset should have subdirectories for 'drowsy' and 'alert' classes

5. **Train the model:**
   ```
   python train.py
   ```
   This will train the CNN model and save it to the `model/` directory.

6. **Run the Flask application:**
   ```
   python app.py
   ```

7. **Open your browser and navigate to:**
   ```
   http://localhost:5000
   ```

8. **Usage:**
   - Click "Start Detection" on the home page
   - Allow camera access when prompted
   - The system will start monitoring in real-time
   - View detection history on the History page

## Project Structure

```
safe_steer_ai/
├── app.py                 # Flask backend
├── train.py               # Model training script
├── requirements.txt       # Python dependencies
├── README.md              # This file
├── drowsiness_history.db  # SQLite database (created automatically)
├── data/                  # Dataset directory (download from Kaggle)
├── model/                 # Trained model directory
├── templates/             # HTML templates
│   ├── index.html
│   ├── detect.html
│   └── history.html
└── static/                # Static files
    ├── css/
    │   └── style.css
    ├── js/
    │   └── script.js
    └── audio/
        └── alert.mp3      # Alert sound file (add your own MP3 file here)
```

## Notes

- Ensure your webcam is accessible and not blocked by browser settings
- The model training may take some time depending on your hardware
- For production use, consider using a more robust database like PostgreSQL
- This is a basic implementation for educational purposes
- The demo dataset generator creates simple colored rectangles for testing
- For real drowsiness detection, use the Kaggle dataset and TensorFlow/Keras


