#!/usr/bin/env bash
set -euo pipefail

echo "== Instalando dependências Python =="
pip install --no-cache-dir -r requirements.txt

echo "== Instalando Firefox =="
sudo apt-get update
sudo apt-get install -y firefox-esr

echo "== Instalando geckodriver =="
GECKODRIVER_VERSION="0.35.0"
ARCH="linux64"
curl -L -o /tmp/geckodriver.tar.gz \
  "https://github.com/mozilla/geckodriver/releases/download/v${GECKODRIVER_VERSION}/geckodriver-v${GECKODRIVER_VERSION}-${ARCH}.tar.gz"
sudo tar -xzf /tmp/geckodriver.tar.gz -C /usr/local/bin
sudo chmod +x /usr/local/bin/geckodriver
rm /tmp/geckodriver.tar.gz

echo "== Pronto =="
geckodriver --version
firefox --version || true
