import os
from PIL import Image, ImageDraw
import random

# Create directories
os.makedirs('data/drowsy', exist_ok=True)
os.makedirs('data/alert', exist_ok=True)

def create_random_image(label, index):
    # Create a random colored image (simulating face)
    width, height = 224, 224
    image = Image.new('RGB', (width, height), color=(random.randint(0,255), random.randint(0,255), random.randint(0,255)))
    draw = ImageDraw.Draw(image)

    # Add some random shapes to simulate facial features
    for _ in range(10):
        x1 = random.randint(0, width)
        y1 = random.randint(0, height)
        x2 = random.randint(x1, width)
        y2 = random.randint(y1, height)
        color = (random.randint(0,255), random.randint(0,255), random.randint(0,255))
        draw.rectangle([x1, y1, x2, y2], fill=color)

    # Save image
    filename = f'data/{label}/{label}_{index}.jpg'
    image.save(filename)
    print(f'Created {filename}')

# Generate demo dataset (50 images per class for training)
for i in range(50):
    create_random_image('drowsy', i)
    create_random_image('alert', i)

print("Demo dataset generated successfully!")
