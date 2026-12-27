FROM python:3.11-slim
WORKDIR /app

RUN groupadd -r aegis && useradd -r -g aegis aegis

COPY ai/requirements.txt ai/requirements.txt
COPY ai/requirements-crossview.txt ai/requirements-crossview.txt
COPY integration/ai_adapter/requirements.txt integration/ai_adapter/requirements.txt

RUN pip install --no-cache-dir \
    -r ai/requirements.txt \
    -r ai/requirements-crossview.txt \
    -r integration/ai_adapter/requirements.txt

COPY ai/ ai/
COPY integration/ integration/

# Model weights are NOT baked into the image. Mount them at runtime:
#   docker run -v /path/to/weights:/app/weights -e AEGIS_YOLO_MODEL=/app/weights/yolo11x.pt ...
# Or set AEGIS_SKIP_MODEL_LOAD=true for adapter-only mode.

USER aegis

ENTRYPOINT ["python", "-m", "integration.ai_adapter.run_video"]
