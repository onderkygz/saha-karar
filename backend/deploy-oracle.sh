#!/usr/bin/env bash
set -euo pipefail

# Oracle Linux / Ubuntu sunucuda alan adi olmadan dogrudan IP:8080 uzerinden kurulum
APP_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$APP_DIR"

python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt

if [ ! -f .env ]; then
  cp .env.example .env
  echo "UYARI: .env olusturuldu. NVIDIA_API_KEY degerini .env icine ekleyin."
fi

echo "Kurulum tamam. Baslatmak icin:"
echo "  $APP_DIR/.venv/bin/uvicorn app:app --host 0.0.0.0 --port 8080"
