FROM python:3.12-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend /app/backend
COPY src /app/src
COPY research/model_packages/Overall_Selected_Model /app/research/model_packages/Overall_Selected_Model
COPY research/model_packages/Research_Cost_Sensitive_ANN /app/research/model_packages/Research_Cost_Sensitive_ANN
RUN useradd --create-home appuser
USER appuser
ENV MODEL_ROOT=/app/research/model_packages PORT=3000
WORKDIR /app/backend
CMD ["sh", "-c", "exec uvicorn app.main:create_app --factory --host 0.0.0.0 --port ${PORT} --no-access-log"]
