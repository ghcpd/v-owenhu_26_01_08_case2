FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY input.py .
COPY input_backup.py .
COPY auto_test.py .

# Set environment variables for security (should be overridden at runtime)
ENV DB_PASSWORD=""
ENV API_KEY=""
ENV SECRET_KEY=""
ENV API_BASE_URL="https://api.example.com"
ENV TEMP_DIR="/tmp/uploads"
ENV UPLOAD_DIR="/app/uploads"
ENV LOG_DIR="/app/logs"

# Create required directories
RUN mkdir -p /app/uploads /app/logs /tmp/uploads

# Run tests by default
CMD ["python", "auto_test.py"]
