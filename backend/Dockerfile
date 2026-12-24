FROM python:3.12-slim

WORKDIR /srv/saha-karar
COPY backend-oracle/requirements.txt ./backend-oracle/requirements.txt
RUN pip install --no-cache-dir -r ./backend-oracle/requirements.txt

COPY plugin/server ./plugin/server
COPY backend-oracle ./backend-oracle

WORKDIR /srv/saha-karar/backend-oracle
EXPOSE 8080
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
