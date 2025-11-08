import os
import numpy as np
from PIL import Image

# Simple CNN implementation without TensorFlow
class SimpleCNN:
    def __init__(self):
        self.weights = np.random.randn(10, 224*224*3) * 0.01
        self.bias = np.zeros(10)

    def preprocess_image(self, image_path):
        img = Image.open(image_path).resize((224, 224))
        img_array = np.array(img) / 255.0
        return img_array.flatten()

    def predict(self, image_path):
        features = self.preprocess_image(image_path)
        scores = np.dot(self.weights, features) + self.bias
        probs = 1 / (1 + np.exp(-scores))  # sigmoid
        return np.mean(probs)  # Simple average for binary classification

# Dataset path
data_dir = 'data/'

# Load dataset
drowsy_images = [os.path.join(data_dir, 'drowsy', f) for f in os.listdir(os.path.join(data_dir, 'drowsy')) if f.endswith('.jpg')]
alert_images = [os.path.join(data_dir, 'alert', f) for f in os.listdir(os.path.join(data_dir, 'alert')) if f.endswith('.jpg')]

print(f"Found {len(drowsy_images)} drowsy images and {len(alert_images)} alert images")

# Simple training (just save a dummy model)
model = SimpleCNN()

# Create model directory
if not os.path.exists('model'):
    os.makedirs('model')

# Save model (dummy implementation)
import pickle
with open('model/drowsiness_model.pkl', 'wb') as f:
    pickle.dump(model, f)

print("Simple model created and saved successfully!")
print("Note: This is a basic implementation. For real drowsiness detection, use TensorFlow/Keras.")
