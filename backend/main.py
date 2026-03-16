"""
Advanced Virtual Herbal Garden - FastAPI Backend
Research-grade AI/ML platform for botanical analysis and traditional medicine
"""

import os
import asyncio
import logging
from contextlib import asynccontextmanager
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime
import json

# FastAPI and async
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

# Pydantic models
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings

# Database
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, DateTime, Text, Float, Integer, Boolean, JSON

# AI/ML imports
import torch
import torch.nn as nn
from transformers import (
    AutoImageProcessor, 
    AutoModelForImageClassification,
    CLIPProcessor, 
    CLIPModel,
    pipeline
)
from ultralytics import YOLO
import cv2
import numpy as np
from PIL import Image
import albumentations as A

# LangChain imports
from langchain.llms import OpenAI
from langchain.embeddings import OpenAIEmbeddings, HuggingFaceEmbeddings
from langchain.vectorstores import Pinecone, Chroma
from langchain.chains import RetrievalQA
from langchain.document_loaders import PyPDFLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

# Vector databases
import pinecone
import chromadb

# Scientific computing
import pandas as pd
import numpy as np
from scipy import spatial
import networkx as nx

# Logging
import structlog

# Configuration
class Settings(BaseSettings):
    # API Settings
    app_name: str = "Virtual Herbal Garden API"
    version: str = "2.0.0"
    debug: bool = False
    
    # Database
    database_url: str = "postgresql+asyncpg://user:password@localhost/herbal_garden"
    mongodb_url: str = "mongodb://localhost:27017"
    
    # AI/ML Models
    huggingface_token: str = ""
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    
    # Vector Database
    pinecone_api_key: str = ""
    pinecone_environment: str = ""
    
    # File Storage
    upload_dir: str = "uploads"
    max_file_size: int = 50 * 1024 * 1024  # 50MB
    
    # Model Paths
    yolo_model_path: str = "models/yolo_plants.pt"
    vit_model_name: str = "microsoft/swin-base-patch4-window7-224"
    clip_model_name: str = "openai/clip-vit-base-patch32"
    
    # Research Database
    research_papers_dir: str = "data/research_papers"
    plant_database_path: str = "data/plant_database.json"
    
    class Config:
        env_file = ".env"

settings = Settings()

# Database Models
class Base(DeclarativeBase):
    pass

class PlantIdentification(Base):
    __tablename__ = "plant_identifications"
    
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id: Mapped[str] = mapped_column(String, index=True)
    image_path: Mapped[str] = mapped_column(String)
    identified_plants: Mapped[Dict[str, Any]] = mapped_column(JSON)
    confidence_scores: Mapped[Dict[str, float]] = mapped_column(JSON)
    processing_time: Mapped[float] = mapped_column(Float)
    model_version: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class PlantData(Base):
    __tablename__ = "plant_data"
    
    id: Mapped[str] = mapped_column(String, primary_key=True)
    scientific_name: Mapped[str] = mapped_column(String, index=True)
    common_names: Mapped[List[str]] = mapped_column(JSON)
    family: Mapped[str] = mapped_column(String)
    ayush_system: Mapped[str] = mapped_column(String, index=True)
    medicinal_properties: Mapped[List[str]] = mapped_column(JSON)
    active_compounds: Mapped[List[str]] = mapped_column(JSON)
    diseases_treated: Mapped[List[str]] = mapped_column(JSON)
    research_papers: Mapped[List[Dict]] = mapped_column(JSON)
    embedding_vector: Mapped[List[float]] = mapped_column(JSON)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

# Pydantic Models
class PlantIdentificationRequest(BaseModel):
    session_id: str
    use_yolo: bool = True
    use_vit: bool = True
    use_clip: bool = False
    confidence_threshold: float = 0.5

class PlantIdentificationResponse(BaseModel):
    id: str
    session_id: str
    plants: List[Dict[str, Any]]
    processing_time: float
    model_versions: Dict[str, str]
    success: bool

class PlantSearchRequest(BaseModel):
    query: str
    ayush_system: Optional[str] = None
    limit: int = 10
    use_semantic_search: bool = True

class ChatRequest(BaseModel):
    message: str
    session_id: str
    context: Optional[List[str]] = None
    include_research: bool = True

# AI Models Manager
class AIModelsManager:
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.models = {}
        self.processors = {}
        
        # Initialize logging
        self.logger = structlog.get_logger(__name__)
        
    async def initialize_models(self):
        """Initialize all AI models"""
        try:
            # YOLO for object detection
            if os.path.exists(settings.yolo_model_path):
                self.models['yolo'] = YOLO(settings.yolo_model_path)
            else:
                # Use pre-trained YOLO for demo
                self.models['yolo'] = YOLO('yolov8n.pt')
            
            # Vision Transformer for classification
            self.processors['vit'] = AutoImageProcessor.from_pretrained(settings.vit_model_name)
            self.models['vit'] = AutoModelForImageClassification.from_pretrained(
                settings.vit_model_name
            ).to(self.device)
            
            # CLIP for multimodal understanding
            self.processors['clip'] = CLIPProcessor.from_pretrained(settings.clip_model_name)
            self.models['clip'] = CLIPModel.from_pretrained(settings.clip_model_name).to(self.device)
            
            # Image preprocessing pipeline
            self.image_transforms = A.Compose([
                A.Resize(224, 224),
                A.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ])
            
            self.logger.info("All AI models initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Error initializing models: {e}")
            raise
    
    async def detect_plants_yolo(self, image_path: str) -> List[Dict]:
        """Detect plants using YOLO"""
        try:
            results = self.models['yolo'](image_path)
            detections = []
            
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        detection = {
                            'bbox': box.xyxy[0].tolist(),
                            'confidence': float(box.conf[0]),
                            'class_id': int(box.cls[0]),
                            'class_name': result.names[int(box.cls[0])]
                        }
                        detections.append(detection)
            
            return detections
            
        except Exception as e:
            self.logger.error(f"YOLO detection error: {e}")
            return []
    
    async def classify_plant_vit(self, image_path: str) -> Dict:
        """Classify plant using Vision Transformer"""
        try:
            image = Image.open(image_path).convert('RGB')
            inputs = self.processors['vit'](images=image, return_tensors="pt").to(self.device)
            
            with torch.no_grad():
                outputs = self.models['vit'](**inputs)
                predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
            
            # Get top 5 predictions
            top_predictions = torch.topk(predictions, 5)
            results = []
            
            for score, idx in zip(top_predictions.values[0], top_predictions.indices[0]):
                results.append({
                    'class_id': int(idx),
                    'confidence': float(score),
                    'label': self.models['vit'].config.id2label[int(idx)]
                })
            
            return {'predictions': results}
            
        except Exception as e:
            self.logger.error(f"ViT classification error: {e}")
            return {'predictions': []}
    
    async def analyze_with_clip(self, image_path: str, text_queries: List[str]) -> Dict:
        """Analyze image with CLIP using text queries"""
        try:
            image = Image.open(image_path).convert('RGB')
            inputs = self.processors['clip'](
                text=text_queries, 
                images=image, 
                return_tensors="pt", 
                padding=True
            ).to(self.device)
            
            with torch.no_grad():
                outputs = self.models['clip'](**inputs)
                logits_per_image = outputs.logits_per_image
                probs = logits_per_image.softmax(dim=1)
            
            results = []
            for i, query in enumerate(text_queries):
                results.append({
                    'query': query,
                    'probability': float(probs[0][i])
                })
            
            return {'text_image_similarities': results}
            
        except Exception as e:
            self.logger.error(f"CLIP analysis error: {e}")
            return {'text_image_similarities': []}

# Knowledge Base Manager
class KnowledgeBaseManager:
    def __init__(self):
        self.vectorstore = None
        self.embeddings = None
        self.qa_chain = None
        self.logger = structlog.get_logger(__name__)
        
    async def initialize_knowledge_base(self):
        """Initialize RAG system with plant knowledge"""
        try:
            # Initialize embeddings
            if settings.openai_api_key:
                self.embeddings = OpenAIEmbeddings(openai_api_key=settings.openai_api_key)
            else:
                self.embeddings = HuggingFaceEmbeddings(
                    model_name="sentence-transformers/all-MiniLM-L6-v2"
                )
            
            # Initialize vector store
            if settings.pinecone_api_key:
                pinecone.init(
                    api_key=settings.pinecone_api_key,
                    environment=settings.pinecone_environment
                )
                self.vectorstore = Pinecone.from_existing_index(
                    "herbal-garden", self.embeddings
                )
            else:
                # Use Chroma as fallback
                self.vectorstore = Chroma(
                    persist_directory="./chroma_db",
                    embedding_function=self.embeddings
                )
            
            # Load plant database
            await self.load_plant_knowledge()
            
            # Initialize QA chain
            if settings.openai_api_key:
                llm = OpenAI(
                    openai_api_key=settings.openai_api_key,
                    temperature=0.1
                )
                self.qa_chain = RetrievalQA.from_chain_type(
                    llm=llm,
                    chain_type="stuff",
                    retriever=self.vectorstore.as_retriever(search_kwargs={"k": 5})
                )
            
            self.logger.info("Knowledge base initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Error initializing knowledge base: {e}")
    
    async def load_plant_knowledge(self):
        """Load plant knowledge into vector store"""
        try:
            # Load research papers
            if os.path.exists(settings.research_papers_dir):
                documents = []
                for filename in os.listdir(settings.research_papers_dir):
                    if filename.endswith('.pdf'):
                        loader = PyPDFLoader(
                            os.path.join(settings.research_papers_dir, filename)
                        )
                        documents.extend(loader.load())
                
                # Split documents
                text_splitter = RecursiveCharacterTextSplitter(
                    chunk_size=1000,
                    chunk_overlap=200
                )
                splits = text_splitter.split_documents(documents)
                
                # Add to vector store
                if splits:
                    self.vectorstore.add_documents(splits)
            
            # Load plant database
            if os.path.exists(settings.plant_database_path):
                with open(settings.plant_database_path, 'r') as f:
                    plant_data = json.load(f)
                
                documents = []
                for plant in plant_data:
                    content = f"""
                    Scientific Name: {plant.get('scientific_name', '')}
                    Common Names: {', '.join(plant.get('common_names', []))}
                    Family: {plant.get('family', '')}
                    AYUSH System: {plant.get('ayush_system', '')}
                    Medicinal Properties: {', '.join(plant.get('medicinal_properties', []))}
                    Active Compounds: {', '.join(plant.get('active_compounds', []))}
                    Diseases Treated: {', '.join(plant.get('diseases_treated', []))}
                    Description: {plant.get('description', '')}
                    """
                    
                    doc = Document(
                        page_content=content,
                        metadata={'plant_id': plant.get('id', ''), 'type': 'plant_profile'}
                    )
                    documents.append(doc)
                
                if documents:
                    self.vectorstore.add_documents(documents)
            
            self.logger.info("Plant knowledge loaded into vector store")
            
        except Exception as e:
            self.logger.error(f"Error loading plant knowledge: {e}")
    
    async def search_knowledge(self, query: str, k: int = 5) -> List[Dict]:
        """Search knowledge base"""
        try:
            if self.vectorstore:
                docs = self.vectorstore.similarity_search(query, k=k)
                return [
                    {
                        'content': doc.page_content,
                        'metadata': doc.metadata
                    } for doc in docs
                ]
            return []
        except Exception as e:
            self.logger.error(f"Knowledge search error: {e}")
            return []
    
    async def get_ai_response(self, query: str) -> str:
        """Get AI response using RAG"""
        try:
            if self.qa_chain:
                response = self.qa_chain.run(query)
                return response
            return "AI response system not available"
        except Exception as e:
            self.logger.error(f"AI response error: {e}")
            return "Error generating AI response"

# Global instances
ai_models = AIModelsManager()
knowledge_base = KnowledgeBaseManager()

# Database setup
engine = create_async_engine(settings.database_url, echo=settings.debug)
async_session = async_sessionmaker(engine, expire_on_commit=False)

async def get_db():
    async with async_session() as session:
        yield session

# Lifespan manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        # Initialize AI models
        await ai_models.initialize_models()
        
        # Initialize knowledge base
        await knowledge_base.initialize_knowledge_base()
        
        # Create tables
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        print("🌿 Virtual Herbal Garden API started successfully!")
        
    except Exception as e:
        print(f"❌ Startup error: {e}")
        raise
    
    yield
    
    # Shutdown
    print("🔄 Shutting down Virtual Herbal Garden API...")

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="Advanced AI-powered botanical research platform",
    lifespan=lifespan
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Static files
os.makedirs(settings.upload_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")

# API Routes
@app.get("/")
async def root():
    return {
        "message": "🌿 Virtual Herbal Garden - Advanced AI Research Platform",
        "version": settings.version,
        "status": "running",
        "features": [
            "YOLOv8 Plant Detection",
            "Vision Transformer Classification", 
            "CLIP Multimodal Analysis",
            "LangChain RAG System",
            "Research Paper Integration",
            "AYUSH Knowledge Base"
        ]
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "models_loaded": {
            "yolo": "yolo" in ai_models.models,
            "vit": "vit" in ai_models.models,
            "clip": "clip" in ai_models.models
        }
    }

@app.post("/api/v2/identify-plants", response_model=PlantIdentificationResponse)
async def identify_plants_advanced(
    file: UploadFile = File(...),
    request_data: PlantIdentificationRequest = Depends(),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: AsyncSession = Depends(get_db)
):
    """Advanced plant identification using multiple AI models"""
    start_time = datetime.utcnow()
    
    try:
        # Save uploaded file
        file_id = str(uuid.uuid4())
        file_extension = file.filename.split('.')[-1] if file.filename else 'jpg'
        file_path = os.path.join(settings.upload_dir, f"{file_id}.{file_extension}")
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Run multiple AI models
        results = {}
        model_versions = {}
        
        if request_data.use_yolo:
            yolo_results = await ai_models.detect_plants_yolo(file_path)
            results['yolo_detections'] = yolo_results
            model_versions['yolo'] = 'YOLOv8n'
        
        if request_data.use_vit:
            vit_results = await ai_models.classify_plant_vit(file_path)
            results['vit_classification'] = vit_results
            model_versions['vit'] = settings.vit_model_name
        
        if request_data.use_clip:
            # Common plant-related queries
            plant_queries = [
                "a medicinal plant",
                "a flowering plant", 
                "a herb",
                "a tree",
                "leaves",
                "roots"
            ]
            clip_results = await ai_models.analyze_with_clip(file_path, plant_queries)
            results['clip_analysis'] = clip_results
            model_versions['clip'] = settings.clip_model_name
        
        # Process and combine results
        combined_plants = await process_multi_model_results(results, request_data.confidence_threshold)
        
        # Calculate processing time
        processing_time = (datetime.utcnow() - start_time).total_seconds()
        
        # Save to database
        identification = PlantIdentification(
            session_id=request_data.session_id,
            image_path=file_path,
            identified_plants=combined_plants,
            confidence_scores={},
            processing_time=processing_time,
            model_version=json.dumps(model_versions)
        )
        
        db.add(identification)
        await db.commit()
        
        return PlantIdentificationResponse(
            id=identification.id,
            session_id=request_data.session_id,
            plants=combined_plants,
            processing_time=processing_time,
            model_versions=model_versions,
            success=True
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Plant identification failed: {str(e)}")

async def process_multi_model_results(results: Dict, confidence_threshold: float) -> List[Dict]:
    """Process and combine results from multiple AI models"""
    combined_plants = []
    
    # This is a simplified combination strategy
    # In production, you'd use more sophisticated fusion techniques
    
    if 'vit_classification' in results:
        for pred in results['vit_classification'].get('predictions', []):
            if pred['confidence'] >= confidence_threshold:
                plant = {
                    'model': 'vision_transformer',
                    'scientific_name': pred['label'],
                    'confidence': pred['confidence'],
                    'detection_method': 'classification',
                    'bounding_box': None
                }
                combined_plants.append(plant)
    
    if 'yolo_detections' in results:
        for detection in results['yolo_detections']:
            if detection['confidence'] >= confidence_threshold:
                plant = {
                    'model': 'yolo',
                    'class_name': detection['class_name'],
                    'confidence': detection['confidence'],
                    'detection_method': 'object_detection',
                    'bounding_box': detection['bbox']
                }
                combined_plants.append(plant)
    
    return combined_plants

@app.post("/api/v2/chat")
async def chat_with_ai(request: ChatRequest):
    """Chat with AI about plants using RAG"""
    try:
        # Search knowledge base for relevant context
        context_docs = await knowledge_base.search_knowledge(request.message)
        
        # Get AI response
        ai_response = await knowledge_base.get_ai_response(request.message)
        
        return {
            "response": ai_response,
            "context": context_docs[:3],  # Top 3 relevant documents
            "session_id": request.session_id,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

@app.post("/api/v2/search-plants")
async def search_plants_advanced(request: PlantSearchRequest):
    """Advanced plant search with semantic understanding"""
    try:
        if request.use_semantic_search:
            # Use vector similarity search
            results = await knowledge_base.search_knowledge(request.query, k=request.limit)
        else:
            # Use traditional text search (implement database query here)
            results = []
        
        return {
            "query": request.query,
            "results": results,
            "total": len(results),
            "search_type": "semantic" if request.use_semantic_search else "text"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")

@app.get("/api/v2/models/status")
async def get_models_status():
    """Get status of all AI models"""
    return {
        "models": {
            "yolo": {
                "loaded": "yolo" in ai_models.models,
                "version": "YOLOv8",
                "device": str(ai_models.device)
            },
            "vision_transformer": {
                "loaded": "vit" in ai_models.models,
                "model_name": settings.vit_model_name,
                "device": str(ai_models.device)
            },
            "clip": {
                "loaded": "clip" in ai_models.models,
                "model_name": settings.clip_model_name,
                "device": str(ai_models.device)
            }
        },
        "knowledge_base": {
            "vectorstore_ready": knowledge_base.vectorstore is not None,
            "qa_chain_ready": knowledge_base.qa_chain is not None
        },
        "system": {
            "cuda_available": torch.cuda.is_available(),
            "device": str(ai_models.device)
        }
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        workers=1 if settings.debug else 4
    )