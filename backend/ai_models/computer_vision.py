"""
Advanced Computer Vision Models for Plant Identification
Implements YOLOv8, Vision Transformers, CLIP, and Segment Anything for botanical analysis
"""

import os
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.transforms as transforms
import torchvision.models as models
import cv2
import numpy as np
from PIL import Image
import albumentations as A
from typing import List, Dict, Any, Tuple, Optional
import json
import asyncio
import logging
from datetime import datetime

# Hugging Face Transformers
from transformers import (
    AutoImageProcessor,
    AutoModelForImageClassification,
    CLIPProcessor,
    CLIPModel,
    ViTImageProcessor,
    ViTForImageClassification,
    SwinTransformer,
    ConvNextModel,
    DETRImageProcessor,
    DETRForObjectDetection
)

# YOLO
from ultralytics import YOLO
import supervision as sv

# Segment Anything
try:
    from segment_anything import SamPredictor, sam_model_registry
    SAM_AVAILABLE = True
except ImportError:
    SAM_AVAILABLE = False
    print("Segment Anything not available")

# Scientific computing
import pandas as pd
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

# Image processing
from skimage import measure, morphology, segmentation
from scipy import ndimage

class PlantSpeciesClassifier(nn.Module):
    """Custom Vision Transformer for plant species classification"""
    
    def __init__(self, num_species: int = 1000, model_name: str = "microsoft/swin-base-patch4-window7-224"):
        super().__init__()
        self.num_species = num_species
        
        # Load pre-trained model
        self.backbone = AutoModelForImageClassification.from_pretrained(model_name)
        self.processor = AutoImageProcessor.from_pretrained(model_name)
        
        # Replace classifier head
        if hasattr(self.backbone, 'classifier'):
            in_features = self.backbone.classifier.in_features
            self.backbone.classifier = nn.Linear(in_features, num_species)
        elif hasattr(self.backbone, 'head'):
            in_features = self.backbone.head.in_features
            self.backbone.head = nn.Linear(in_features, num_species)
        
        # Additional layers for multi-scale features
        self.attention_pool = nn.AdaptiveAvgPool2d((1, 1))
        self.dropout = nn.Dropout(0.3)
        
    def forward(self, x):
        return self.backbone(x)
    
    def extract_features(self, x):
        """Extract feature embeddings"""
        with torch.no_grad():
            if hasattr(self.backbone, 'swin'):
                features = self.backbone.swin(x)
                return features.last_hidden_state.mean(dim=1)
            else:
                return self.backbone.features(x)

class PlantDetectionModel:
    """Advanced plant detection using YOLOv8 with custom training"""
    
    def __init__(self, model_path: str = "yolov8n.pt", device: str = "cpu"):
        self.device = device
        self.model = YOLO(model_path)
        self.confidence_threshold = 0.5
        self.iou_threshold = 0.45
        
        # Plant-specific class mappings
        self.plant_classes = {
            0: "leaf",
            1: "flower", 
            2: "fruit",
            3: "stem",
            4: "root",
            5: "seed",
            6: "bark",
            7: "whole_plant"
        }
    
    def detect_plants(self, image_path: str) -> List[Dict[str, Any]]:
        """Detect plants and plant parts in image"""
        try:
            # Run detection
            results = self.model(image_path, conf=self.confidence_threshold, iou=self.iou_threshold)
            
            detections = []
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for i, box in enumerate(boxes):
                        detection = {
                            'bbox': box.xyxy[0].cpu().numpy().tolist(),
                            'confidence': float(box.conf[0].cpu()),
                            'class_id': int(box.cls[0].cpu()),
                            'class_name': self.plant_classes.get(int(box.cls[0].cpu()), 'unknown'),
                            'area': float((box.xyxy[0][2] - box.xyxy[0][0]) * (box.xyxy[0][3] - box.xyxy[0][1]))
                        }
                        detections.append(detection)
            
            return detections
            
        except Exception as e:
            print(f"Detection error: {e}")
            return []
    
    def segment_plants(self, image_path: str) -> Dict[str, Any]:
        """Segment plant regions using YOLO segmentation"""
        try:
            results = self.model(image_path, task='segment')
            
            segmentation_data = {
                'masks': [],
                'boxes': [],
                'classes': []
            }
            
            for result in results:
                if hasattr(result, 'masks') and result.masks is not None:
                    for mask, box, cls in zip(result.masks.data, result.boxes.xyxy, result.boxes.cls):
                        segmentation_data['masks'].append(mask.cpu().numpy())
                        segmentation_data['boxes'].append(box.cpu().numpy().tolist())
                        segmentation_data['classes'].append(int(cls.cpu()))
            
            return segmentation_data
            
        except Exception as e:
            print(f"Segmentation error: {e}")
            return {'masks': [], 'boxes': [], 'classes': []}

class CLIPPlantAnalyzer:
    """CLIP-based multimodal plant analysis"""
    
    def __init__(self, model_name: str = "openai/clip-vit-base-patch32"):
        self.processor = CLIPProcessor.from_pretrained(model_name)
        self.model = CLIPModel.from_pretrained(model_name)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)
        
        # Plant-specific text queries
        self.plant_queries = [
            "a medicinal plant",
            "a flowering plant", 
            "an herb with healing properties",
            "a tree with medicinal bark",
            "a plant with edible leaves",
            "a poisonous plant",
            "a succulent plant",
            "a fern",
            "a moss",
            "a flowering shrub",
            "a climbing vine",
            "a plant with colorful flowers",
            "a plant with large leaves",
            "a plant with small delicate flowers",
            "an aquatic plant",
            "a desert plant",
            "a tropical plant",
            "a temperate climate plant"
        ]
        
        # Ayurvedic categories
        self.ayurvedic_queries = [
            "an ayurvedic herb for digestion",
            "an ayurvedic herb for respiratory health",
            "an ayurvedic herb for skin conditions",
            "an ayurvedic herb for stress relief",
            "an ayurvedic herb for immunity",
            "an ayurvedic herb for joint health",
            "an ayurvedic herb for liver health",
            "an ayurvedic herb for heart health"
        ]
    
    def analyze_image_with_text(self, image_path: str, custom_queries: List[str] = None) -> Dict[str, Any]:
        """Analyze image using text-image similarity"""
        try:
            image = Image.open(image_path).convert('RGB')
            
            # Use custom queries or default plant queries
            text_queries = custom_queries if custom_queries else self.plant_queries + self.ayurvedic_queries
            
            # Process inputs
            inputs = self.processor(
                text=text_queries,
                images=image,
                return_tensors="pt",
                padding=True
            ).to(self.device)
            
            # Get predictions
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits_per_image = outputs.logits_per_image
                probs = logits_per_image.softmax(dim=1)
            
            # Format results
            results = []
            for i, query in enumerate(text_queries):
                results.append({
                    'query': query,
                    'probability': float(probs[0][i]),
                    'category': self._categorize_query(query)
                })
            
            # Sort by probability
            results.sort(key=lambda x: x['probability'], reverse=True)
            
            return {
                'predictions': results,
                'top_prediction': results[0] if results else None,
                'confidence_score': results[0]['probability'] if results else 0.0
            }
            
        except Exception as e:
            print(f"CLIP analysis error: {e}")
            return {'predictions': [], 'top_prediction': None, 'confidence_score': 0.0}
    
    def _categorize_query(self, query: str) -> str:
        """Categorize the query type"""
        if "ayurvedic" in query.lower():
            return "ayurvedic"
        elif any(word in query.lower() for word in ["medicinal", "healing", "herb"]):
            return "medicinal"
        elif any(word in query.lower() for word in ["flower", "bloom", "blossom"]):
            return "botanical"
        else:
            return "general"
    
    def get_image_embeddings(self, image_path: str) -> np.ndarray:
        """Extract image embeddings for similarity search"""
        try:
            image = Image.open(image_path).convert('RGB')
            inputs = self.processor(images=image, return_tensors="pt").to(self.device)
            
            with torch.no_grad():
                image_features = self.model.get_image_features(**inputs)
                embeddings = image_features.cpu().numpy()
            
            return embeddings
            
        except Exception as e:
            print(f"Embedding extraction error: {e}")
            return np.array([])

class SegmentAnythingPlants:
    """Segment Anything Model adapted for plant segmentation"""
    
    def __init__(self, checkpoint_path: str = "sam_vit_h_4b8939.pth"):
        if not SAM_AVAILABLE:
            print("Segment Anything not available")
            return
            
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.sam = sam_model_registry["vit_h"](checkpoint=checkpoint_path)
        self.sam.to(device=self.device)
        self.predictor = SamPredictor(self.sam)
    
    def segment_plant_parts(self, image_path: str, points: List[Tuple[int, int]] = None) -> Dict[str, Any]:
        """Segment plant parts using point prompts"""
        if not SAM_AVAILABLE:
            return {}
            
        try:
            # Read image
            image = cv2.imread(image_path)
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Set image for predictor
            self.predictor.set_image(image_rgb)
            
            # If no points provided, use automatic point generation
            if points is None:
                points = self._generate_plant_points(image_rgb)
            
            # Convert points to numpy array
            input_points = np.array(points)
            input_labels = np.ones(len(points))  # All positive points
            
            # Predict masks
            masks, scores, logits = self.predictor.predict(
                point_coords=input_points,
                point_labels=input_labels,
                multimask_output=True,
            )
            
            # Process results
            segmentation_results = []
            for i, (mask, score) in enumerate(zip(masks, scores)):
                segmentation_results.append({
                    'mask': mask.astype(bool),
                    'score': float(score),
                    'area': int(np.sum(mask)),
                    'bbox': self._mask_to_bbox(mask)
                })
            
            return {
                'segments': segmentation_results,
                'input_points': points,
                'image_shape': image_rgb.shape[:2]
            }
            
        except Exception as e:
            print(f"SAM segmentation error: {e}")
            return {}
    
    def _generate_plant_points(self, image: np.ndarray) -> List[Tuple[int, int]]:
        """Generate automatic points for plant segmentation"""
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Apply Gaussian blur
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Edge detection
        edges = cv2.Canny(blurred, 50, 150)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Generate points from contour centers
        points = []
        for contour in contours:
            if cv2.contourArea(contour) > 100:  # Filter small contours
                M = cv2.moments(contour)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    points.append((cx, cy))
        
        # If no contours found, use grid sampling
        if not points:
            h, w = image.shape[:2]
            for y in range(h//4, h, h//4):
                for x in range(w//4, w, w//4):
                    points.append((x, y))
        
        return points[:10]  # Limit to 10 points
    
    def _mask_to_bbox(self, mask: np.ndarray) -> List[int]:
        """Convert mask to bounding box"""
        y_indices, x_indices = np.where(mask)
        if len(y_indices) == 0:
            return [0, 0, 0, 0]
        
        x_min, x_max = x_indices.min(), x_indices.max()
        y_min, y_max = y_indices.min(), y_indices.max()
        
        return [int(x_min), int(y_min), int(x_max), int(y_max)]

class PlantFeatureExtractor:
    """Extract botanical features from plant images"""
    
    def __init__(self):
        self.color_categories = {
            'green': [(0, 100, 0), (0, 255, 0)],
            'red': [(100, 0, 0), (255, 0, 0)],
            'yellow': [(100, 100, 0), (255, 255, 0)],
            'blue': [(0, 0, 100), (0, 0, 255)],
            'purple': [(100, 0, 100), (255, 0, 255)],
            'white': [(200, 200, 200), (255, 255, 255)],
            'brown': [(50, 25, 0), (150, 100, 50)]
        }
    
    def extract_botanical_features(self, image_path: str, mask: np.ndarray = None) -> Dict[str, Any]:
        """Extract botanical features from plant image"""
        try:
            image = cv2.imread(image_path)
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Apply mask if provided
            if mask is not None:
                image_rgb = image_rgb * mask[:, :, np.newaxis]
            
            features = {}
            
            # Color analysis
            features['color_distribution'] = self._analyze_colors(image_rgb)
            
            # Texture analysis
            features['texture_features'] = self._analyze_texture(image_rgb)
            
            # Shape analysis
            features['shape_features'] = self._analyze_shape(image_rgb)
            
            # Size estimation
            features['size_features'] = self._estimate_size(image_rgb)
            
            return features
            
        except Exception as e:
            print(f"Feature extraction error: {e}")
            return {}
    
    def _analyze_colors(self, image: np.ndarray) -> Dict[str, float]:
        """Analyze color distribution in the image"""
        # Convert to HSV for better color analysis
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        
        color_percentages = {}
        total_pixels = image.shape[0] * image.shape[1]
        
        for color_name, (lower, upper) in self.color_categories.items():
            # Create mask for this color range
            lower_bound = np.array(lower)
            upper_bound = np.array(upper)
            
            # Convert RGB bounds to HSV
            lower_hsv = cv2.cvtColor(np.uint8([[lower_bound]]), cv2.COLOR_RGB2HSV)[0][0]
            upper_hsv = cv2.cvtColor(np.uint8([[upper_bound]]), cv2.COLOR_RGB2HSV)[0][0]
            
            mask = cv2.inRange(hsv, lower_hsv, upper_hsv)
            color_pixels = np.sum(mask > 0)
            color_percentages[color_name] = float(color_pixels / total_pixels)
        
        # Dominant color
        dominant_color = max(color_percentages.items(), key=lambda x: x[1])
        
        return {
            'color_distribution': color_percentages,
            'dominant_color': dominant_color[0],
            'dominant_color_percentage': dominant_color[1]
        }
    
    def _analyze_texture(self, image: np.ndarray) -> Dict[str, float]:
        """Analyze texture features using statistical methods"""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Calculate texture features
        features = {}
        
        # Standard deviation (roughness indicator)
        features['roughness'] = float(np.std(gray))
        
        # Local Binary Pattern approximation
        kernel = np.array([[-1, -1, -1], [-1, 8, -1], [-1, -1, -1]])
        lbp_response = cv2.filter2D(gray, cv2.CV_32F, kernel)
        features['pattern_complexity'] = float(np.std(lbp_response))
        
        # Edge density
        edges = cv2.Canny(gray, 50, 150)
        features['edge_density'] = float(np.sum(edges > 0) / (edges.shape[0] * edges.shape[1]))
        
        return features
    
    def _analyze_shape(self, image: np.ndarray) -> Dict[str, Any]:
        """Analyze shape characteristics"""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Threshold to get binary image
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return {}
        
        # Get largest contour
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Calculate shape features
        area = cv2.contourArea(largest_contour)
        perimeter = cv2.arcLength(largest_contour, True)
        
        if perimeter > 0:
            circularity = 4 * np.pi * area / (perimeter * perimeter)
        else:
            circularity = 0
        
        # Bounding rectangle
        x, y, w, h = cv2.boundingRect(largest_contour)
        aspect_ratio = float(w) / h if h > 0 else 0
        
        # Convex hull
        hull = cv2.convexHull(largest_contour)
        hull_area = cv2.contourArea(hull)
        solidity = float(area) / hull_area if hull_area > 0 else 0
        
        return {
            'area': float(area),
            'perimeter': float(perimeter),
            'circularity': float(circularity),
            'aspect_ratio': float(aspect_ratio),
            'solidity': float(solidity),
            'bounding_box': {'x': int(x), 'y': int(y), 'width': int(w), 'height': int(h)}
        }
    
    def _estimate_size(self, image: np.ndarray) -> Dict[str, Any]:
        """Estimate relative size features"""
        h, w = image.shape[:2]
        
        return {
            'image_dimensions': {'width': w, 'height': h},
            'aspect_ratio': float(w) / h,
            'total_pixels': w * h
        }

class AdvancedPlantVision:
    """Main class combining all computer vision models"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.logger = logging.getLogger(__name__)
        
        # Initialize models
        self.yolo_detector = None
        self.clip_analyzer = None
        self.sam_segmenter = None
        self.feature_extractor = PlantFeatureExtractor()
        self.species_classifier = None
        
    async def initialize_models(self):
        """Initialize all computer vision models"""
        try:
            # Initialize YOLO
            self.yolo_detector = PlantDetectionModel(
                model_path=self.config.get('yolo_model_path', 'yolov8n.pt'),
                device=self.device
            )
            
            # Initialize CLIP
            self.clip_analyzer = CLIPPlantAnalyzer(
                model_name=self.config.get('clip_model_name', 'openai/clip-vit-base-patch32')
            )
            
            # Initialize SAM if available
            if SAM_AVAILABLE and self.config.get('sam_checkpoint_path'):
                self.sam_segmenter = SegmentAnythingPlants(
                    checkpoint_path=self.config['sam_checkpoint_path']
                )
            
            # Initialize species classifier
            self.species_classifier = PlantSpeciesClassifier(
                num_species=self.config.get('num_species', 1000),
                model_name=self.config.get('vit_model_name', 'microsoft/swin-base-patch4-window7-224')
            )
            
            self.logger.info("All computer vision models initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Error initializing CV models: {e}")
            raise
    
    async def comprehensive_plant_analysis(self, image_path: str) -> Dict[str, Any]:
        """Run comprehensive plant analysis using all models"""
        analysis_start = datetime.utcnow()
        
        try:
            results = {
                'image_path': image_path,
                'analysis_timestamp': analysis_start.isoformat(),
                'models_used': [],
                'processing_times': {}
            }
            
            # YOLO Detection
            if self.yolo_detector:
                yolo_start = datetime.utcnow()
                results['yolo_detection'] = self.yolo_detector.detect_plants(image_path)
                results['yolo_segmentation'] = self.yolo_detector.segment_plants(image_path)
                results['processing_times']['yolo'] = (datetime.utcnow() - yolo_start).total_seconds()
                results['models_used'].append('yolo')
            
            # CLIP Analysis
            if self.clip_analyzer:
                clip_start = datetime.utcnow()
                results['clip_analysis'] = self.clip_analyzer.analyze_image_with_text(image_path)
                results['image_embeddings'] = self.clip_analyzer.get_image_embeddings(image_path).tolist()
                results['processing_times']['clip'] = (datetime.utcnow() - clip_start).total_seconds()
                results['models_used'].append('clip')
            
            # SAM Segmentation
            if self.sam_segmenter:
                sam_start = datetime.utcnow()
                results['sam_segmentation'] = self.sam_segmenter.segment_plant_parts(image_path)
                results['processing_times']['sam'] = (datetime.utcnow() - sam_start).total_seconds()
                results['models_used'].append('sam')
            
            # Feature Extraction
            feature_start = datetime.utcnow()
            results['botanical_features'] = self.feature_extractor.extract_botanical_features(image_path)
            results['processing_times']['features'] = (datetime.utcnow() - feature_start).total_seconds()
            
            # Calculate total processing time
            results['total_processing_time'] = (datetime.utcnow() - analysis_start).total_seconds()
            
            # Generate summary
            results['analysis_summary'] = self._generate_analysis_summary(results)
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error in comprehensive analysis: {e}")
            return {'error': str(e)}
    
    def _generate_analysis_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate analysis summary from all model outputs"""
        summary = {
            'confidence_score': 0.0,
            'plant_detected': False,
            'dominant_features': {},
            'recommendations': []
        }
        
        try:
            # Combine confidences from different models
            confidences = []
            
            if 'clip_analysis' in results and results['clip_analysis'].get('confidence_score'):
                confidences.append(results['clip_analysis']['confidence_score'])
                summary['plant_detected'] = True
            
            if 'yolo_detection' in results and results['yolo_detection']:
                avg_yolo_conf = np.mean([det['confidence'] for det in results['yolo_detection']])
                confidences.append(avg_yolo_conf)
                summary['plant_detected'] = True
            
            # Calculate overall confidence
            if confidences:
                summary['confidence_score'] = float(np.mean(confidences))
            
            # Extract dominant features
            if 'botanical_features' in results:
                features = results['botanical_features']
                if 'color_distribution' in features:
                    summary['dominant_features']['color'] = features['color_distribution']['dominant_color']
                
                if 'shape_features' in features:
                    shape = features['shape_features']
                    summary['dominant_features']['shape'] = {
                        'circularity': shape.get('circularity', 0),
                        'aspect_ratio': shape.get('aspect_ratio', 0)
                    }
            
            # Generate recommendations
            if summary['confidence_score'] > 0.7:
                summary['recommendations'].append("High confidence plant identification")
            elif summary['confidence_score'] > 0.4:
                summary['recommendations'].append("Moderate confidence - consider additional analysis")
            else:
                summary['recommendations'].append("Low confidence - may need different image or additional context")
            
            if 'yolo_detection' in results and len(results['yolo_detection']) > 1:
                summary['recommendations'].append("Multiple plant parts detected - detailed analysis available")
            
        except Exception as e:
            self.logger.error(f"Error generating summary: {e}")
        
        return summary