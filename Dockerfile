FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends nodejs npm ca-certificates libatomic1 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt

RUN python -m playwright install --with-deps chromium

COPY . ./

ENV PYTHONUNBUFFERED=1 DATA_DIR=/data AUTO_START=false

EXPOSE 8080

CMD ["sh", "-c", "exec gunicorn --workers 1 --threads 8 --timeout 240 --bind 0.0.0.0:${PORT:-8080} server:app"]
