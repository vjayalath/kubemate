FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/

# Set Python to unbuffered mode so logs show up immediately in K8s
ENV PYTHONUNBUFFERED=1

CMD ["python", "src/main.py"]