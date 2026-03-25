# =============================================================================
# DeepVision – Dockerfile
# =============================================================================
# Multi-stage build:
#   Stage 1 (builder) – install Python deps into a venv
#   Stage 2 (runtime) – lean final image with only what's needed at runtime
# =============================================================================

# ---------------------------------------------------------------------------
# Stage 1 – builder
# ---------------------------------------------------------------------------
FROM python:3.13-slim AS builder

# System packages needed to build native wheels (OpenCV, pyrealsense2, Pillow)
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        cmake \
        libusb-1.0-0-dev \
        libgl1-mesa-glx \
        libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build

# Copy dependency manifest first (layer-cache friendly)
COPY requirements.txt .

# Create a virtual environment and install all deps into it
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

RUN pip install --upgrade pip wheel setuptools \
 && pip install --no-cache-dir -r requirements.txt

# ---------------------------------------------------------------------------
# Stage 2 – runtime
# ---------------------------------------------------------------------------
FROM python:3.13-slim AS runtime

LABEL maintainer="DeepVision Team"
LABEL description="DeepVision – wound imaging and ROI annotation application"
LABEL version="1.0"

# Runtime system libraries
#   - libusb          → Intel RealSense USB access
#   - libgl1-mesa-glx → OpenCV imshow / GUI
#   - tk / tcl        → Tkinter
#   - libglib2.0-0    → GLib (OpenCV dependency)
#   - x11-apps        → optional, useful for xdpyinfo debugging
RUN apt-get update && apt-get install -y --no-install-recommends \
        libusb-1.0-0 \
        libgl1-mesa-glx \
        libglib2.0-0 \
        python3-tk \
        tk-dev \
        tcl-dev \
        libxext6 \
        libx11-6 \
    && rm -rf /var/lib/apt/lists/*

# Copy the venv built in Stage 1
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Allow Tkinter / OpenCV to connect to the host X server
ENV DISPLAY=:0
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Non-root user for security
RUN useradd --create-home --shell /bin/bash deepvision
USER deepvision
WORKDIR /home/deepvision/app

# Copy application source
COPY --chown=deepvision:deepvision . .

# Health-check: verify the package can be imported without a display
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD python -c "import biovision; print('ok')" || exit 1

# Default command
CMD ["python", "main.py"]
