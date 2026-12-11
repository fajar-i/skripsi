FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LOGITRACE_BANK=voip \
    LOGITRACE_LLM_PROVIDER=deepseek \
    LOGITRACE_HINT_MODE=pregenerated \
    LOGITRACE_RTE=on \
    LOGITRACE_CONSENT=on \
    LOGITRACE_CLASS_SIZE=39 \
    LOGITRACE_COOKIE_SAMESITE=none \
    LOGITRACE_COOKIE_SECURE=1 \
    DEMO_DB_PATH=/tmp/demo_validator.db \
    PORT=7860

RUN useradd -m -u 1000 user

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=user:user backend ./backend
COPY --chown=user:user frontend ./frontend
COPY --chown=user:user data ./data
COPY --chown=user:user docs ./docs
COPY --chown=user:user tools ./tools

RUN chown -R user:user /app

USER user

EXPOSE 7860

CMD ["python", "tools/start_demo.py"]
