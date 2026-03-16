try:
    from pymongo import MongoClient
except ImportError:
    print("Warning: pymongo not installed. Database features will be limited.")
    MongoClient = None
from datetime import datetime
import uuid
from typing import Dict, List, Optional
import os
from dataclasses import dataclass, asdict
import json

# Database configuration
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
DATABASE_NAME = 'virtual_herbal_garden'

class DatabaseManager:
    def __init__(self):
        self.client = MongoClient(MONGO_URI)
        self.db = self.client[DATABASE_NAME]
        self.plants = self.db.plants
        self.users = self.db.users
        self.gardens = self.db.gardens
        self.identifications = self.db.identifications
        self.tours = self.db.tours
        
        # Initialize with default data if collections are empty
        self._initialize_default_data()
    
    def _initialize_default_data(self):
        """Initialize database with default plant data"""
        if self.plants.count_documents({}) == 0:
            self._insert_default_plants()
    
    def _insert_default_plants(self):
        """Insert default plant data into database"""
        default_plants = [
            {
                'plant_id': 'tulsi',
                'scientific_name': 'Ocimum sanctum',
                'common_names': ['Holy Basil', 'Tulsi'],
                'family': 'Lamiaceae',
                'ayush_system': 'Ayurveda',
                'origin': 'India',
                'habitat': 'Tropical and subtropical regions',
                'physical_description': {
                    'height': '30-60 cm',
                    'leaves': 'Oval, serrated, aromatic',
                    'flowers': 'Small, purple or white',
                    'growth_pattern': 'Perennial herb'
                },
                'diseases_treated': [
                    'Respiratory infections', 'Stress', 'Inflammation', 
                    'Digestion', 'Common cold', 'Fever'
                ],
                'anti_aging_effects': 'Antioxidants in Tulsi help fight oxidative stress and inflammation responsible for aging.',
                'biomarkers': 'Reduces oxidative stress biomarkers like malondialdehyde and inflammation biomarkers like CRP and IL-6.',
                'medicinal_properties': [
                    'Adaptogenic', 'Anti-inflammatory', 'Antioxidant', 
                    'Antimicrobial', 'Immunomodulatory'
                ],
                'active_compounds': [
                    'Eugenol', 'Rosmarinic acid', 'Apigenin', 'Luteolin'
                ],
                'preparation_methods': [
                    'Fresh leaves', 'Dried powder', 'Tea/Decoction', 
                    'Essential oil', 'Extract'
                ],
                'dosage': {
                    'tea': '2-3 cups daily',
                    'powder': '300-600mg daily',
                    'fresh_leaves': '5-10 leaves daily'
                },
                'precautions': [
                    'May lower blood sugar levels',
                    'Avoid during pregnancy in large doses',
                    'May enhance anticoagulant effects'
                ],
                'contraindications': [
                    'Severe hypoglycemia',
                    'Before surgery (discontinue 2 weeks prior)'
                ],
                'side_effects': [
                    'Rare: nausea with excessive consumption',
                    'May cause drowsiness in sensitive individuals'
                ],
                'research_studies': [
                    {
                        'title': 'Adaptogenic effects of Ocimum sanctum',
                        'journal': 'Journal of Ethnopharmacology',
                        'year': 2023,
                        'findings': 'Significant stress reduction and cortisol modulation'
                    }
                ],
                'cultivation': {
                    'soil': 'Well-drained, fertile soil',
                    'sunlight': 'Full sun to partial shade',
                    'water': 'Moderate watering',
                    'temperature': '20-35°C optimal',
                    'propagation': 'Seeds or cuttings'
                },
                'image_urls': {
                    'main': 'static/images/tulsi.jpg',
                    'flower': 'static/images/tulsi_flower.jpg',
                    'leaves': 'static/images/tulsi_leaves.jpg'
                },
                'model_3d_url': 'static/models/tulsi.glb',
                'created_at': datetime.now(),
                'updated_at': datetime.now()
            },
            {
                'plant_id': 'neem',
                'scientific_name': 'Azadirachta indica',
                'common_names': ['Neem', 'Indian Lilac', 'Margosa'],
                'family': 'Meliaceae',
                'ayush_system': 'Ayurveda',
                'origin': 'India',
                'habitat': 'Tropical and subtropical regions',
                'physical_description': {
                    'height': '15-20 meters',
                    'leaves': 'Compound, pinnate, dark green',
                    'flowers': 'Small, white, fragrant',
                    'growth_pattern': 'Fast-growing evergreen tree'
                },
                'diseases_treated': [
                    'Acne', 'Eczema', 'Diabetes', 'Bacterial infections',
                    'Fungal infections', 'Malaria', 'Wounds'
                ],
                'anti_aging_effects': 'Antioxidant and anti-inflammatory properties provide protection against premature skin aging.',
                'biomarkers': 'Decreases markers of oxidative stress and inflammatory cytokines while improving collagen levels.',
                'medicinal_properties': [
                    'Antibacterial', 'Antifungal', 'Anti-inflammatory',
                    'Detoxifying', 'Antiviral', 'Immunomodulatory'
                ],
                'active_compounds': [
                    'Azadirachtin', 'Nimbin', 'Nimbidin', 'Quercetin'
                ],
                'preparation_methods': [
                    'Oil extraction', 'Leaf powder', 'Bark decoction',
                    'Fresh juice', 'Capsules'
                ],
                'dosage': {
                    'oil': 'Topical application as needed',
                    'powder': '500mg twice daily',
                    'juice': '10-20ml daily'
                },
                'precautions': [
                    'Avoid during pregnancy',
                    'May lower blood sugar',
                    'Can cause nausea if taken in excess'
                ],
                'contraindications': [
                    'Pregnancy and breastfeeding',
                    'Autoimmune disorders',
                    'Organ transplant recipients'
                ],
                'side_effects': [
                    'Stomach upset with oral consumption',
                    'Skin irritation in sensitive individuals'
                ],
                'research_studies': [
                    {
                        'title': 'Antimicrobial activity of Azadirachta indica',
                        'journal': 'Indian Journal of Medical Research',
                        'year': 2022,
                        'findings': 'Broad-spectrum antimicrobial activity confirmed'
                    }
                ],
                'cultivation': {
                    'soil': 'Well-drained, sandy soil',
                    'sunlight': 'Full sun',
                    'water': 'Drought tolerant once established',
                    'temperature': '21-32°C optimal',
                    'propagation': 'Seeds'
                },
                'image_urls': {
                    'main': 'static/images/neem.jpg',
                    'tree': 'static/images/neem_tree.jpg',
                    'leaves': 'static/images/neem_leaves.jpg'
                },
                'model_3d_url': 'static/models/neem.glb',
                'created_at': datetime.now(),
                'updated_at': datetime.now()
            },
            {
                'plant_id': 'ashwagandha',
                'scientific_name': 'Withania somnifera',
                'common_names': ['Ashwagandha', 'Winter Cherry', 'Indian Ginseng'],
                'family': 'Solanaceae',
                'ayush_system': 'Ayurveda',
                'origin': 'India, Middle East, Africa',
                'habitat': 'Dry regions, rocky soils',
                'physical_description': {
                    'height': '35-75 cm',
                    'leaves': 'Oval, dull green',
                    'flowers': 'Small, green, bell-shaped',
                    'growth_pattern': 'Annual herb with woody base'
                },
                'diseases_treated': [
                    'Stress', 'Anxiety', 'Fatigue', 'Adrenal insufficiency',
                    'Insomnia', 'Arthritis', 'Depression'
                ],
                'anti_aging_effects': 'Lowers oxidative stress and inflammation, improves cognitive function and energy levels.',
                'biomarkers': 'Lowers cortisol levels and inflammatory cytokines like TNF-alpha and IL-6.',
                'medicinal_properties': [
                    'Adaptogenic', 'Anti-stress', 'Immunomodulatory',
                    'Neuroprotective', 'Anti-inflammatory'
                ],
                'active_compounds': [
                    'Withanolides', 'Withanoside', 'Alkaloids', 'Saponins'
                ],
                'preparation_methods': [
                    'Root powder', 'Standardized extract', 'Capsules',
                    'Traditional churna', 'Tincture'
                ],
                'dosage': {
                    'powder': '300-600mg daily',
                    'extract': '250-500mg daily',
                    'traditional': '1-6g daily with milk'
                },
                'precautions': [
                    'May interact with sedatives',
                    'Can lower blood pressure',
                    'May affect blood sugar levels'
                ],
                'contraindications': [
                    'Pregnancy and breastfeeding',
                    'Autoimmune conditions',
                    'Before surgery'
                ],
                'side_effects': [
                    'Drowsiness in high doses',
                    'Stomach upset',
                    'Diarrhea'
                ],
                'research_studies': [
                    {
                        'title': 'Adaptogenic effects of Withania somnifera',
                        'journal': 'Journal of Alternative Medicine',
                        'year': 2023,
                        'findings': 'Significant reduction in stress and cortisol levels'
                    }
                ],
                'cultivation': {
                    'soil': 'Well-drained, sandy loam',
                    'sunlight': 'Full sun',
                    'water': 'Moderate, drought tolerant',
                    'temperature': '20-30°C optimal',
                    'propagation': 'Seeds'
                },
                'image_urls': {
                    'main': 'static/images/ashwagandha.jpg',
                    'root': 'static/images/ashwagandha_root.jpg',
                    'berries': 'static/images/ashwagandha_berries.jpg'
                },
                'model_3d_url': 'static/models/ashwagandha.glb',
                'created_at': datetime.now(),
                'updated_at': datetime.now()
            },
            {
                'plant_id': 'aloe_vera',
                'scientific_name': 'Aloe barbadensis',
                'common_names': ['Aloe Vera', 'True Aloe', 'Barbados Aloe'],
                'family': 'Asphodelaceae',
                'ayush_system': 'Multiple systems',
                'origin': 'Arabian Peninsula',
                'habitat': 'Arid and semi-arid regions',
                'physical_description': {
                    'height': '60-100 cm',
                    'leaves': 'Thick, fleshy, serrated edges',
                    'flowers': 'Tubular, yellow to red',
                    'growth_pattern': 'Perennial succulent'
                },
                'diseases_treated': [
                    'Skin burns', 'Wound healing', 'Digestive issues',
                    'Constipation', 'Psoriasis', 'Eczema'
                ],
                'anti_aging_effects': 'Promotes skin hydration, collagen production, and wound healing.',
                'biomarkers': 'Increases collagen synthesis markers and reduces inflammatory markers in skin.',
                'medicinal_properties': [
                    'Healing', 'Anti-inflammatory', 'Moisturizing',
                    'Antimicrobial', 'Antioxidant'
                ],
                'active_compounds': [
                    'Aloin', 'Acemannan', 'Anthraquinones', 'Vitamins A, C, E'
                ],
                'preparation_methods': [
                    'Fresh gel', 'Juice extraction', 'Dried powder',
                    'Topical application', 'Oral supplements'
                ],
                'dosage': {
                    'gel': 'Topical as needed',
                    'juice': '30-60ml daily',
                    'supplements': '100-200mg daily'
                },
                'precautions': [
                    'May cause digestive upset in large doses',
                    'Laxative effect with whole leaf preparations',
                    'Avoid latex-containing preparations during pregnancy'
                ],
                'contraindications': [
                    'Intestinal obstruction',
                    'Severe kidney disease',
                    'Inflammatory bowel disease'
                ],
                'side_effects': [
                    'Diarrhea with oral use',
                    'Electrolyte imbalance',
                    'Allergic reactions'
                ],
                'research_studies': [
                    {
                        'title': 'Wound healing properties of Aloe vera',
                        'journal': 'Burns Journal',
                        'year': 2022,
                        'findings': 'Accelerated healing and reduced inflammation'
                    }
                ],
                'cultivation': {
                    'soil': 'Well-draining, sandy soil',
                    'sunlight': 'Bright, indirect light',
                    'water': 'Minimal, drought tolerant',
                    'temperature': '18-27°C optimal',
                    'propagation': 'Offsets'
                },
                'image_urls': {
                    'main': 'static/images/aloe_vera.jpg',
                    'gel': 'static/images/aloe_gel.jpg',
                    'flower': 'static/images/aloe_flower.jpg'
                },
                'model_3d_url': 'static/models/aloe_vera.glb',
                'created_at': datetime.now(),
                'updated_at': datetime.now()
            }
        ]
        
        self.plants.insert_many(default_plants)
        print(f"Inserted {len(default_plants)} default plants into database")

@dataclass
class User:
    user_id: str
    email: str
    username: str
    created_at: datetime
    preferences: Dict
    activity_log: List[Dict]

@dataclass
class PlantIdentification:
    identification_id: str
    user_id: Optional[str]
    session_id: str
    image_path: str
    identified_plants: List[Dict]
    confidence_scores: List[float]
    processing_time: float
    created_at: datetime

@dataclass
class Garden3D:
    garden_id: str
    user_id: Optional[str]
    session_id: str
    original_image: str
    garden_data: Dict
    plants_count: int
    created_at: datetime

@dataclass
class VirtualTour:
    tour_id: str
    garden_id: str
    waypoints: List[Dict]
    duration: int
    created_at: datetime

class PlantRepository:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.collection = db_manager.plants
    
    def get_plant_by_id(self, plant_id: str) -> Optional[Dict]:
        """Get plant by ID"""
        return self.collection.find_one({'plant_id': plant_id})
    
    def search_plants(self, query: str, ayush_system: Optional[str] = None) -> List[Dict]:
        """Search plants by text query"""
        search_filter = {
            '$or': [
                {'scientific_name': {'$regex': query, '$options': 'i'}},
                {'common_names': {'$regex': query, '$options': 'i'}},
                {'diseases_treated': {'$regex': query, '$options': 'i'}},
                {'medicinal_properties': {'$regex': query, '$options': 'i'}}
            ]
        }
        
        if ayush_system:
            search_filter['ayush_system'] = ayush_system
        
        return list(self.collection.find(search_filter))
    
    def get_plants_by_system(self, ayush_system: str) -> List[Dict]:
        """Get plants by AYUSH system"""
        return list(self.collection.find({'ayush_system': ayush_system}))
    
    def get_all_plants(self) -> List[Dict]:
        """Get all plants"""
        return list(self.collection.find())
    
    def add_plant(self, plant_data: Dict) -> str:
        """Add new plant to database"""
        plant_data['created_at'] = datetime.now()
        plant_data['updated_at'] = datetime.now()
        result = self.collection.insert_one(plant_data)
        return str(result.inserted_id)
    
    def update_plant(self, plant_id: str, update_data: Dict) -> bool:
        """Update plant information"""
        update_data['updated_at'] = datetime.now()
        result = self.collection.update_one(
            {'plant_id': plant_id},
            {'$set': update_data}
        )
        return result.modified_count > 0

class IdentificationRepository:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.collection = db_manager.identifications
    
    def save_identification(self, identification: PlantIdentification) -> str:
        """Save plant identification result"""
        identification_dict = asdict(identification)
        result = self.collection.insert_one(identification_dict)
        return str(result.inserted_id)
    
    def get_identification(self, identification_id: str) -> Optional[Dict]:
        """Get identification by ID"""
        return self.collection.find_one({'identification_id': identification_id})
    
    def get_user_identifications(self, user_id: str) -> List[Dict]:
        """Get all identifications for a user"""
        return list(self.collection.find({'user_id': user_id}).sort('created_at', -1))

class GardenRepository:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.collection = db_manager.gardens
    
    def save_garden(self, garden: Garden3D) -> str:
        """Save 3D garden"""
        garden_dict = asdict(garden)
        result = self.collection.insert_one(garden_dict)
        return str(result.inserted_id)
    
    def get_garden(self, garden_id: str) -> Optional[Dict]:
        """Get garden by ID"""
        return self.collection.find_one({'garden_id': garden_id})
    
    def get_user_gardens(self, user_id: str) -> List[Dict]:
        """Get all gardens for a user"""
        return list(self.collection.find({'user_id': user_id}).sort('created_at', -1))

class TourRepository:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.collection = db_manager.tours
    
    def save_tour(self, tour: VirtualTour) -> str:
        """Save virtual tour"""
        tour_dict = asdict(tour)
        result = self.collection.insert_one(tour_dict)
        return str(result.inserted_id)
    
    def get_tour(self, tour_id: str) -> Optional[Dict]:
        """Get tour by ID"""
        return self.collection.find_one({'tour_id': tour_id})
    
    def get_garden_tours(self, garden_id: str) -> List[Dict]:
        """Get all tours for a garden"""
        return list(self.collection.find({'garden_id': garden_id}).sort('created_at', -1))

# Initialize database and repositories
db_manager = DatabaseManager()
plant_repo = PlantRepository(db_manager)
identification_repo = IdentificationRepository(db_manager)
garden_repo = GardenRepository(db_manager)
tour_repo = TourRepository(db_manager)