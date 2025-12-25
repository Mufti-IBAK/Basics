from flask import Flask, render_template, request, jsonify, send_from_directory
import os
from werkzeug.utils import secure_filename
import cv2

app = Flask(__name__, static_folder='static', template_folder='templates')

UPLOAD_FOLDER = 'raw_uploads'
DATASET_FOLDER = 'dataset'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['DATASET_FOLDER'] = DATASET_FOLDER

def get_next_image_data():
    files = os.listdir(app.config['UPLOAD_FOLDER'])
    images = [f for f in files if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    if not images:
        return {'next_image': None, 'remaining': 0}

    next_image = images[0]
    remaining = len(images)

    img_path = os.path.join(app.config['UPLOAD_FOLDER'], next_image)
    img = cv2.imread(img_path)
    height, width, _ = img.shape

    return {'next_image': next_image, 'remaining': remaining, 'width': width, 'height': height}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_files():
    if 'files' not in request.files:
        return jsonify({'error': 'No file part'})
    files = request.files.getlist('files')
    for file in files:
        if file.filename == '':
            continue
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    return jsonify({'message': 'Files uploaded successfully'})

@app.route('/get-next-image')
def get_next_image_route():
    return jsonify(get_next_image_data())

@app.route('/raw_uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/save-label', methods=['POST'])
def save_label():
    data = request.json
    filename = data['filename']
    x = float(data['x'])
    y = float(data['y'])
    w = float(data['w'])
    h = float(data['h'])

    img_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    img = cv2.imread(img_path)
    img_height, img_width, _ = img.shape

    x_center = (x + w / 2) / img_width
    y_center = (y + h / 2) / img_height
    yolo_w = w / img_width
    yolo_h = h / img_height

    label_filename = os.path.splitext(filename)[0] + '.txt'
    label_path = os.path.join(app.config['DATASET_FOLDER'], 'labels', label_filename)
    with open(label_path, 'w') as f:
        f.write(f"0 {x_center} {y_center} {yolo_w} {yolo_h}")

    new_img_path = os.path.join(app.config['DATASET_FOLDER'], 'images', filename)
    os.rename(img_path, new_img_path)

    return jsonify(get_next_image_data())

def setup_directories():
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(os.path.join(DATASET_FOLDER, 'images'), exist_ok=True)
    os.makedirs(os.path.join(DATASET_FOLDER, 'labels'), exist_ok=True)

if __name__ == '__main__':
    setup_directories()
    app.run(debug=True)
