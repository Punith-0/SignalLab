FROM python:3.13-slim

LABEL org.opencontainers.image.source="https://github.com/Punith-0/SignalLab" \
      org.opencontainers.image.title="SignalLab Dashboard" \
      org.opencontainers.image.description="Compare fixed-time and Q-learning traffic controllers locally." \
      org.opencontainers.image.licenses="MIT"

ENV MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN useradd --create-home --uid 10001 signallab
WORKDIR /app
COPY container_app.py .
RUN python -m pip install --no-cache-dir "signallab-rl[dashboard]==0.2.0" "gunicorn>=23,<24"
USER signallab
EXPOSE 8769
CMD ["gunicorn", "--bind", "0.0.0.0:8769", "--access-logfile", "-", "container_app:app"]
