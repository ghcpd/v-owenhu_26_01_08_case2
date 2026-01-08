FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir -r requirements.txt || true
# Run tests during build to validate
CMD ["/bin/bash", "-lc", "./run_test.sh"]