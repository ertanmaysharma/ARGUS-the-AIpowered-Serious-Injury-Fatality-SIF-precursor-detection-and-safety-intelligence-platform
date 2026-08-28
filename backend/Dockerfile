FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python -c "from app import create_app; app = create_app(); app.app_context().push(); from app.extensions import db; db.create_all()"

EXPOSE 5000

CMD ["python", "run.py"]
