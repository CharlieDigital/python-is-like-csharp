FROM python:3.15-slim
WORKDIR /app

# Dependency layer: only rebuilt on new deps
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy over code
COPY app.py ./app.py

ENV UVICORN_HOST=0.0.0.0 UVICORN_PORT=3006
EXPOSE 3006
ENTRYPOINT ["uvicorn", "app:app"]

# From src/python/litestar-app
# docker buildx build -t py/litestar-web-api -f ./Dockerfile .
