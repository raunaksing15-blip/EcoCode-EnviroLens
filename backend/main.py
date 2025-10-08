from flask import Flask, request, jsonify
import os
import google.generativeai as genai
from google.cloud import firestore
import uuid

app = Flask(__name__)

# Configure a directory to store uploaded images
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Configure Gemini API
# IMPORTANT: Replace with your actual API key
GEMINI_API_KEY = "api_key"
genai.configure(api_key=GEMINI_API_KEY)

# Initialize Firestore
db = firestore.Client()

@app.route('/analyze', methods=['POST'])
def analyze_image():
    """
    This endpoint will receive an image, save it, 
    and perform analysis using the Gemini API.
    """
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400

    image = request.files['image']

    if image.filename == '':
        return jsonify({'error': 'No image selected'}), 400

    if image:
        # Save the uploaded image
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], image.filename)
        image.save(image_path)

        # Use Gemini to analyze the image
        model = genai.GenerativeModel('gemini-pro-vision')
        with open(image_path, 'rb') as image_file:
            image_parts = [
                {
                    "mime_type": "image/jpeg",
                    "data": image_file.read()
                }
            ]

        prompt = "Analyze this image and identify the plant. Provide details on its characteristics, potential uses, and any ecological impact it might have."

        response = model.generate_content([prompt, {"inline_data": image_parts[0]}])

        # Save analysis to Firestore
        analysis_id = str(uuid.uuid4())
        doc_ref = db.collection(u'analyses').document(analysis_id)
        doc_ref.set({
            u'analysis': response.text,
            u'image_path': image_path
        })
        
        return jsonify({'analysis_id': analysis_id})

@app.route('/analysis/<analysis_id>', methods=['GET'])
def get_analysis(analysis_id):
    """
    Retrieves the analysis for a given ID from Firestore.
    """
    doc_ref = db.collection(u'analyses').document(analysis_id)
    doc = doc_ref.get()
    if doc.exists:
        return jsonify(doc.to_dict())
    else:
        return jsonify({'error': 'Analysis not found'}), 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8081)
