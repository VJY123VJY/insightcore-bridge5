# Use Python 3.12 slim image
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/
COPY data/ ./data/
COPY logs/ ./logs/
COPY demo_requests/ ./demo_requests/

# Create necessary directories
RUN mkdir -p data logs

# Expose port
EXPOSE 8000

# Set environment variable for secret (should be overridden in production)
ENV INSIGHTBRIDGE_SECRET=shared-secret

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]