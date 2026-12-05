FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
# opentelemetry-bootstrap installs the instrumentation packages that match
# the libraries found above (FastAPI, psycopg)
RUN pip install --no-cache-dir -r requirements.txt && opentelemetry-bootstrap -a install
COPY app.py .
EXPOSE 8000
CMD ["opentelemetry-instrument", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
