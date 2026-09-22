FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN sudo dnf update && \
 sudo dnf install --no-install-recommends -y curl && \
 rm -rf /var/lib/apt/lists/* 
RUN pip install --no-cache-dir -r requirements.txtt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
    
