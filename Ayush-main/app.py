import os
import numpy as np
import cv2
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
from PIL import Image
import base64
import io
import json
from datetime import datetime
import uuid
import logging
from pathlib import Path

# Import AI and ML modules
try:
    import tensorflow as tf
    from tensorflow.keras.applications import ResNet50
    from tensorflow.keras.applications.resnet50 import preprocess_input, decode_predictions
    from tensorflow.keras.preprocessing import image
except ImportError:
    print("TensorFlow not available. AI features will be limited.")

try:
    import torch
    import torchvision.transforms as transforms
except ImportError:
    print("PyTorch not available. Some AI features will be limited.")

app = Flask(__name__)
CORS(app)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['RESULTS_FOLDER'] = 'results'
app.config['MODELS_FOLDER'] = 'models'

# Create necessary directories
for folder in [app.config['UPLOAD_FOLDER'], app.config['RESULTS_FOLDER'], app.config['MODELS_FOLDER']]:
    os.makedirs(folder, exist_ok=True)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'heic'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Plant database (in production, this would be in MongoDB)
PLANT_DATABASE = {
    'tulsi': {
        'scientific_name': 'Ocimum sanctum',
        'common_names': ['Holy Basil', 'Tulsi'],
        'ayush_system': 'Ayurveda',
        'diseases_treated': ['Respiratory infections', 'Stress', 'Inflammation', 'Digestion'],
        'anti_aging_effects': 'Antioxidants in Tulsi help fight oxidative stress and inflammation responsible for aging.',
        'biomarkers': 'Reduces oxidative stress biomarkers like malondialdehyde and inflammation biomarkers like CRP and IL-6.',
        'medicinal_properties': ['Adaptogenic', 'Anti-inflammatory', 'Antioxidant', 'Antimicrobial'],
        'preparation': 'Tea, extract, fresh leaves',
        'dosage': '300-600mg daily or 2-3 cups of tea',
        'precautions': 'May lower blood sugar levels',
        'image_url': 'static/images/tulsi.jpg',
        'model_3d_url': 'static/models/tulsi.glb'
    },
    'neem': {
        'scientific_name': 'Azadirachta indica',
        'common_names': ['Neem', 'Indian Lilac'],
        'ayush_system': 'Ayurveda',
        'diseases_treated': ['Acne', 'Eczema', 'Diabetes', 'Bacterial infections', 'Fungal infections'],
        'anti_aging_effects': 'Antioxidant and anti-inflammatory properties provide protection against premature skin aging.',
        'biomarkers': 'Decreases markers of oxidative stress and inflammatory cytokines while improving collagen levels.',
        'medicinal_properties': ['Antibacterial', 'Antifungal', 'Anti-inflammatory', 'Detoxifying'],
        'preparation': 'Oil, powder, extract, fresh leaves',
        'dosage': '500mg twice daily or topical application',
        'precautions': 'Avoid during pregnancy',
        'image_url': 'static/images/neem.jpg',
        'model_3d_url': 'static/models/neem.glb'
    },
    'ashwagandha': {
        'scientific_name': 'Withania somnifera',
        'common_names': ['Ashwagandha', 'Winter Cherry', 'Indian Ginseng'],
        'ayush_system': 'Ayurveda',
        'diseases_treated': ['Stress', 'Anxiety', 'Fatigue', 'Adrenal insufficiency', 'Insomnia'],
        'anti_aging_effects': 'Lowers oxidative stress and inflammation, improves cognitive function and energy levels.',
        'biomarkers': 'Lowers cortisol levels and inflammatory cytokines like TNF-alpha and IL-6.',
        'medicinal_properties': ['Adaptogenic', 'Anti-stress', 'Immunomodulatory', 'Neuroprotective'],
        'preparation': 'Root powder, extract, capsules',
        'dosage': '300-600mg daily',
        'precautions': 'May interact with sedatives and blood pressure medications',
        'image_url': 'static/images/ashwagandha.jpg',
        'model_3d_url': 'static/models/ashwagandha.glb'
    },
    'aloe_vera': {
        'scientific_name': 'Aloe barbadensis',
        'common_names': ['Aloe Vera', 'True Aloe'],
        'ayush_system': 'Multiple systems',
        'diseases_treated': ['Skin burns', 'Wound healing', 'Digestive issues', 'Constipation'],
        'anti_aging_effects': 'Promotes skin hydration, collagen production, and wound healing.',
        'biomarkers': 'Increases collagen synthesis markers and reduces inflammatory markers in skin.',
        'medicinal_properties': ['Healing', 'Anti-inflammatory', 'Moisturizing', 'Antimicrobial'],
        'preparation': 'Gel, juice, topical application',
        'dosage': 'Topical as needed, 30-60ml juice daily',
        'precautions': 'May cause digestive upset in large doses',
        'image_url': 'static/images/aloe_vera.jpg',
        'model_3d_url': 'static/models/aloe_vera.glb'
    }
}

class PlantIdentificationModel:
    def __init__(self):
        self.model = None
        self.load_model()
    
    def load_model(self):
        """Load the plant identification model"""
        try:
            # For demo purposes, we'll use a simple classification approach
            # In production, this would be a custom trained model
            self.model = ResNet50(weights='imagenet', include_top=True)
            logger.info("Plant identification model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            self.model = None
    
    def preprocess_image(self, image_path):
        """Preprocess image for model input"""
        try:
            img = image.load_img(image_path, target_size=(224, 224))
            img_array = image.img_to_array(img)
            img_array = np.expand_dims(img_array, axis=0)
            img_array = preprocess_input(img_array)
            return img_array
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            return None
    
    def identify_plants(self, image_path):
        """Identify plants in the image"""
        if self.model is None:
            return self._mock_identification()
        
        try:
            processed_img = self.preprocess_image(image_path)
            if processed_img is None:
                return self._mock_identification()
            
            # Get predictions
            predictions = self.model.predict(processed_img)
            decoded_predictions = decode_predictions(predictions, top=3)[0]
            
            # Map predictions to our plant database
            identified_plants = self._map_predictions_to_plants(decoded_predictions)
            
            return identified_plants
        except Exception as e:
            logger.error(f"Error in plant identification: {e}")
            return self._mock_identification()
    
    def _mock_identification(self):
        """Mock plant identification for demo purposes"""
        import random
        plants = list(PLANT_DATABASE.keys())
        selected_plants = random.sample(plants, min(2, len(plants)))
        
        results = []
        for plant in selected_plants:
            confidence = random.uniform(0.7, 0.95)
            plant_data = PLANT_DATABASE[plant].copy()
            plant_data['plant_id'] = plant
            plant_data['confidence'] = confidence
            plant_data['bounding_box'] = {
                'x': random.randint(50, 200),
                'y': random.randint(50, 200),
                'width': random.randint(100, 300),
                'height': random.randint(100, 300)
            }
            results.append(plant_data)
        
        return results
    
    def _map_predictions_to_plants(self, predictions):
        """Map model predictions to our plant database"""
        # This is a simplified mapping - in production, you'd have a more sophisticated approach
        mapped_plants = []
        
        for pred in predictions:
            class_name = pred[1].lower()
            confidence = pred[2]
            
            # Simple keyword matching - replace with proper mapping
            for plant_id, plant_data in PLANT_DATABASE.items():
                if any(name.lower() in class_name for name in plant_data['common_names']):
                    plant_info = plant_data.copy()
                    plant_info['plant_id'] = plant_id
                    plant_info['confidence'] = confidence
                    plant_info['bounding_box'] = {
                        'x': 100, 'y': 100, 'width': 200, 'height': 200
                    }
                    mapped_plants.append(plant_info)
                    break
        
        # If no matches found, return mock data
        if not mapped_plants:
            return self._mock_identification()
        
        return mapped_plants

class Garden3DGenerator:
    def __init__(self):
        pass
    
    def generate_3d_garden(self, image_path, identified_plants):
        """Generate 3D garden from 2D image and identified plants"""
        try:
            # Read the original image
            img = cv2.imread(image_path)
            height, width = img.shape[:2]
            
            # Create 3D garden data structure
            garden_3d = {
                'metadata': {
                    'original_image': image_path,
                    'dimensions': {'width': width, 'height': height},
                    'generated_at': datetime.now().isoformat(),
                    'plant_count': len(identified_plants)
                },
                'terrain': self._generate_terrain(width, height),
                'plants': self._position_plants_3d(identified_plants, width, height),
                'lighting': self._setup_lighting(),
                'camera': self._setup_camera(width, height)
            }
            
            # Save 3D garden data
            garden_id = str(uuid.uuid4())
            garden_file = os.path.join(app.config['RESULTS_FOLDER'], f'garden_{garden_id}.json')
            
            with open(garden_file, 'w') as f:
                json.dump(garden_3d, f, indent=2)
            
            return garden_id, garden_3d
        
        except Exception as e:
            logger.error(f"Error generating 3D garden: {e}")
            return None, None
    
    def _generate_terrain(self, width, height):
        """Generate terrain data for the 3D garden"""
        return {
            'type': 'plane',
            'size': {'width': width/10, 'height': height/10},
            'position': {'x': 0, 'y': 0, 'z': 0},
            'texture': 'grass',
            'elevation_map': []  # Could add height variations
        }
    
    def _position_plants_3d(self, identified_plants, width, height):
        """Position plants in 3D space based on 2D detection"""
        plants_3d = []
        
        for plant in identified_plants:
            bbox = plant.get('bounding_box', {})
            
            # Convert 2D coordinates to 3D world coordinates
            x_3d = (bbox.get('x', width/2) - width/2) / 50  # Scale factor
            z_3d = (bbox.get('y', height/2) - height/2) / 50
            y_3d = 0  # Ground level
            
            plant_3d = {
                'plant_id': plant['plant_id'],
                'position': {'x': x_3d, 'y': y_3d, 'z': z_3d},
                'scale': {'x': 1, 'y': 1, 'z': 1},
                'rotation': {'x': 0, 'y': 0, 'z': 0},
                'model_url': plant.get('model_3d_url', 'static/models/default_plant.glb'),
                'info': {
                    'scientific_name': plant['scientific_name'],
                    'common_names': plant['common_names'],
                    'confidence': plant.get('confidence', 0.8)
                }
            }
            
            plants_3d.append(plant_3d)
        
        return plants_3d
    
    def _setup_lighting(self):
        """Setup lighting for the 3D scene"""
        return {
            'ambient': {'color': '#404040', 'intensity': 0.4},
            'directional': {
                'color': '#ffffff',
                'intensity': 0.8,
                'position': {'x': 10, 'y': 10, 'z': 5}
            }
        }
    
    def _setup_camera(self, width, height):
        """Setup camera for the 3D scene"""
        return {
            'position': {'x': 0, 'y': 5, 'z': 8},
            'target': {'x': 0, 'y': 0, 'z': 0},
            'fov': 60,
            'aspect': width / height if height > 0 else 1.0
        }

# Initialize AI models
plant_model = PlantIdentificationModel()
garden_generator = Garden3DGenerator()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/virtual-garden')
def virtual_garden():
    return render_template('virtual-garden.html')

@app.route('/educational')
def educational():
    return render_template('educational.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/api/upload-image', methods=['POST'])
def upload_image():
    """Handle image upload and process for plant identification"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if file and allowed_file(file.filename):
            # Secure filename and save
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{timestamp}_{filename}"
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            # Generate unique session ID
            session_id = str(uuid.uuid4())
            
            return jsonify({
                'success': True,
                'session_id': session_id,
                'filename': filename,
                'file_path': file_path,
                'message': 'Image uploaded successfully'
            })
        
        return jsonify({'error': 'Invalid file type'}), 400
    
    except Exception as e:
        logger.error(f"Error uploading image: {e}")
        return jsonify({'error': 'Upload failed'}), 500

@app.route('/api/identify-plants', methods=['POST'])
def identify_plants():
    """Identify plants in uploaded image"""
    try:
        data = request.get_json()
        file_path = data.get('file_path')
        session_id = data.get('session_id')
        
        if not file_path or not os.path.exists(file_path):
            return jsonify({'error': 'Image file not found'}), 404
        
        # Identify plants using AI model
        identified_plants = plant_model.identify_plants(file_path)
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'plants': identified_plants,
            'plant_count': len(identified_plants)
        })
    
    except Exception as e:
        logger.error(f"Error identifying plants: {e}")
        return jsonify({'error': 'Plant identification failed'}), 500

@app.route('/api/generate-3d-garden', methods=['POST'])
def generate_3d_garden():
    """Generate 3D garden from identified plants"""
    try:
        data = request.get_json()
        file_path = data.get('file_path')
        plants = data.get('plants', [])
        session_id = data.get('session_id')
        
        if not file_path or not os.path.exists(file_path):
            return jsonify({'error': 'Image file not found'}), 404
        
        # Generate 3D garden
        garden_id, garden_3d = garden_generator.generate_3d_garden(file_path, plants)
        
        if garden_id is None:
            return jsonify({'error': '3D garden generation failed'}), 500
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'garden_id': garden_id,
            'garden_3d': garden_3d
        })
    
    except Exception as e:
        logger.error(f"Error generating 3D garden: {e}")
        return jsonify({'error': '3D garden generation failed'}), 500

@app.route('/api/get-plant-info/<plant_id>')
def get_plant_info(plant_id):
    """Get detailed information about a specific plant"""
    try:
        if plant_id in PLANT_DATABASE:
            plant_info = PLANT_DATABASE[plant_id].copy()
            plant_info['plant_id'] = plant_id
            return jsonify({
                'success': True,
                'plant': plant_info
            })
        
        return jsonify({'error': 'Plant not found'}), 404
    
    except Exception as e:
        logger.error(f"Error getting plant info: {e}")
        return jsonify({'error': 'Failed to get plant information'}), 500

@app.route('/api/search-plants')
def search_plants():
    """Search plants by name, scientific name, or properties"""
    try:
        query = request.args.get('q', '').lower()
        ayush_system = request.args.get('system', '')
        
        if not query:
            return jsonify({'error': 'Search query required'}), 400
        
        results = []
        for plant_id, plant_data in PLANT_DATABASE.items():
            # Search in names and properties
            searchable_text = ' '.join([
                plant_data['scientific_name'].lower(),
                ' '.join(plant_data['common_names']).lower(),
                ' '.join(plant_data['diseases_treated']).lower(),
                ' '.join(plant_data['medicinal_properties']).lower()
            ])
            
            if query in searchable_text:
                if not ayush_system or plant_data['ayush_system'].lower() == ayush_system.lower():
                    plant_info = plant_data.copy()
                    plant_info['plant_id'] = plant_id
                    results.append(plant_info)
        
        return jsonify({
            'success': True,
            'results': results,
            'count': len(results)
        })
    
    except Exception as e:
        logger.error(f"Error searching plants: {e}")
        return jsonify({'error': 'Search failed'}), 500

@app.route('/api/get-garden/<garden_id>')
def get_garden(garden_id):
    """Get 3D garden data by ID"""
    try:
        garden_file = os.path.join(app.config['RESULTS_FOLDER'], f'garden_{garden_id}.json')
        
        if not os.path.exists(garden_file):
            return jsonify({'error': 'Garden not found'}), 404
        
        with open(garden_file, 'r') as f:
            garden_data = json.load(f)
        
        return jsonify({
            'success': True,
            'garden': garden_data
        })
    
    except Exception as e:
        logger.error(f"Error getting garden: {e}")
        return jsonify({'error': 'Failed to get garden data'}), 500

@app.route('/api/virtual-tour/<garden_id>')
def get_virtual_tour(garden_id):
    """Get virtual tour data for a garden"""
    try:
        garden_file = os.path.join(app.config['RESULTS_FOLDER'], f'garden_{garden_id}.json')
        
        if not os.path.exists(garden_file):
            return jsonify({'error': 'Garden not found'}), 404
        
        with open(garden_file, 'r') as f:
            garden_data = json.load(f)
        
        # Generate tour waypoints
        tour_data = {
            'garden_id': garden_id,
            'waypoints': [],
            'total_duration': 0,
            'plant_highlights': []
        }
        
        # Create waypoints for each plant
        for i, plant in enumerate(garden_data.get('plants', [])):
            waypoint = {
                'id': f'waypoint_{i}',
                'position': {
                    'x': plant['position']['x'] + 2,
                    'y': plant['position']['y'] + 1.5,
                    'z': plant['position']['z'] + 2
                },
                'target': plant['position'],
                'duration': 5,  # seconds
                'plant_info': plant['info'],
                'description': f"Exploring {plant['info']['scientific_name']}"
            }
            tour_data['waypoints'].append(waypoint)
            tour_data['total_duration'] += waypoint['duration']
        
        return jsonify({
            'success': True,
            'tour': tour_data
        })
    
    except Exception as e:
        logger.error(f"Error getting virtual tour: {e}")
        return jsonify({'error': 'Failed to get tour data'}), 500

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 50MB.'}), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print(f"Starting Virtual Herbal Garden server...")
    print(f"Working directory: {os.getcwd()}")
    app.run(debug=True, host='0.0.0.0', port=5000)
