#!/bin/sh
# Gera dist/grifo.zip, o arquivo que se envia ao Claude
set -e
cd "$(dirname "$0")/../skill"
mkdir -p ../dist; rm -f ../dist/grifo.zip
zip -qrX ../dist/grifo.zip grifo -x '*/__pycache__/*' '*.pyc'
echo "Pronto: dist/grifo.zip"
