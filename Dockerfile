FROM python:3.11-slim

WORKDIR /app

# Copy repository files
COPY . /app

# Install runtime dependencies
RUN python -m pip install --upgrade pip \
    && python -m pip install -r requirements.txt || true

# Make setup executable and run bootstrap steps
RUN chmod +x ./setup.sh && ./setup.sh

# Default behavior: run the auto_test harness
ENTRYPOINT ["python", "auto_test.py"]