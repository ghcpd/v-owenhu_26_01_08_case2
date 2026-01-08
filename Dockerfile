FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN python -m pip install --upgrade pip && \
    pip install -r requirements.txt
# Run the auto-test on build (keeps container useful for CI)
CMD ["python", "auto_test.py"]
