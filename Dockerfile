# Coolify baut dieses Image bei jedem Push auf main.
# Audio, Transkripte und Vektoren sind nicht im Repo: sie werden unter /app/data eingehaengt (siehe README).
FROM python:3.15-slim
WORKDIR /app
COPY server.py api.py ./
COPY web web
COPY data/antworten.json data/witz.json data/tabu.json data/
ENV HOST=0.0.0.0 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER nobody
EXPOSE 8765
HEALTHCHECK --interval=30s --start-period=30s CMD ["python3", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8765/gesund')"]
CMD ["python3", "server.py"]
