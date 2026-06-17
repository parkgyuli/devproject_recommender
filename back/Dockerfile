FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

# 0.0.0.0 으로 띄워야 컨테이너 밖에서 접근 가능
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
