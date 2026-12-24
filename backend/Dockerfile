FROM python:3.12-slim

WORKDIR /srv/saha-karar
COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r ./backend/requirements.txt

COPY engine ./engine
COPY backend ./backend

WORKDIR /srv/saha-karar/backend
EXPOSE 8080
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
