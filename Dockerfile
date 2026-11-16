FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --default-timeout=100 --retries=10 -r requirements.txt
COPY src ./src
COPY schema ./schema
ENTRYPOINT ["python", "-m", "src.pipeline"]
