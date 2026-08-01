# Stage 1: Builder - Install dependencies
FROM python:3.10-slim-buster as builder

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2: Runtime - Create a minimal image with only necessary components
FROM python:3.10-slim

# Install runtime system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Create a non-root user
ARG UID=1000
ARG GID=1000
RUN groupadd -g $GID mountainai && useradd -u $UID -g mountainai -s /bin/sh -m mountainai

WORKDIR /app

# Copy installed Python packages from the builder stage
COPY --from=builder /usr/local/lib/python3.10/site-packages /usr/local/lib/python3.10/site-packages
# Copy the application code
COPY . .

# Ensure the application directory is owned by the non-root user
RUN chown -R mountainai:mountainai /app

# Switch to the non-root user
USER mountainai

# Command to run the application
CMD ["python", "backend/main.py"]
