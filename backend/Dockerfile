# Multi-stage Dockerfile for Advanced Virtual Herbal Garden Backend

# Stage 1: Base Python image with system dependencies
FROM python:3.11-slim as base

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgeos-dev \
    libproj-dev \
    gdal-bin \
    libgdal-dev \
    ffmpeg \
    libsm6 \
    libxext6 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Stage 2: Dependencies installation
FROM base as dependencies

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Install PyTorch with CUDA support (if needed)
RUN pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Stage 3: Application
FROM dependencies as application

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Copy application code
COPY . .

# Create directories and set permissions
RUN mkdir -p uploads models data logs && \
    chown -R appuser:appuser /app

# Download base models (can be optimized with model caching)
RUN python -c "
from transformers import AutoImageProcessor, AutoModelForImageClassification
from ultralytics import YOLO
import torch

# Download models to cache them in the image
try:
    AutoImageProcessor.from_pretrained('microsoft/swin-base-patch4-window7-224')
    AutoModelForImageClassification.from_pretrained('microsoft/swin-base-patch4-window7-224')
    YOLO('yolov8n.pt')
    print('Models downloaded successfully')
except Exception as e:
    print(f'Model download error: {e}')
"

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Start command
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]