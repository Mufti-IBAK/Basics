
import os
import requests
from PIL import Image

# Create a dummy image
img = Image.new('RGB', (100, 100), color = 'red')
img.save('raw_uploads/test_image.png')

print("1. Dummy image created and placed in raw_uploads.")

# Test get-next-image endpoint
response = requests.get('http://127.0.0.1:5000/get-next-image')
data = response.json()

if data.get('next_image') == 'test_image.png':
    print("2. GET /get-next-image successful: Found the test image.")
else:
    print("2. GET /get-next-image failed: Did not find the test image.")
    exit()

# Simulate saving a label
label_data = {
    'filename': 'test_image.png',
    'x': 10,
    'y': 10,
    'w': 50,
    'h': 50
}
response = requests.post('http://127.0.0.1:5000/save-label', json=label_data)

if response.status_code == 200:
    print("3. POST /save-label successful.")
else:
    print(f"3. POST /save-label failed with status code: {response.status_code}")
    exit()

# Verify file operations
image_moved = os.path.exists('dataset/images/test_image.png')
label_created = os.path.exists('dataset/labels/test_image.txt')

if image_moved:
    print("4. Image successfully moved to dataset/images.")
else:
    print("4. Image was not moved to dataset/images.")

if label_created:
    print("5. Label file successfully created in dataset/labels.")
    # Verify label content
    with open('dataset/labels/test_image.txt', 'r') as f:
        content = f.read().strip()
        expected_content = "0 0.35 0.35 0.5 0.5"
        if content == expected_content:
            print("6. Label file content is correct.")
        else:
            print(f"6. Label file content is incorrect. Expected '{expected_content}', but got '{content}'.")
else:
    print("5. Label file was not created in dataset/labels.")
