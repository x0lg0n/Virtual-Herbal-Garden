# 3D HerbVision — FastAPI backend container.
# CPU-only image (no CUDA). Install COLMAP yourself for the reconstruction stage.

FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install system deps needed by Open3D / trimesh / opencv at runtime
RUN apt-get update && apt-get install -y --no-install-recommends \
        libgl1 \
        libglib2.0-0 \
        libgomp1 \
        ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Install Python deps (CPU-only torch from the default index)
COPY requirements.txt .
RUN pip install --upgrade pip \
    && pip install -r requirements.txt

# Copy the application
COPY backend ./backend
COPY detection ./detection
COPY reconstruction ./reconstruction
COPY configs ./configs
COPY viewer ./viewer
COPY tests ./tests
COPY requirements.txt ./

# The trained weights are gitignored; mount them at runtime:
#   docker run -v $(pwd)/models:/app/models ...
RUN mkdir -p /app/models/yolo /app/data

EXPOSE 8000

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]