#!/bin/sh
# Builds dist/grifo.zip, the file you upload to Claude
set -e
cd "$(dirname "$0")/../skill"
mkdir -p ../dist; rm -f ../dist/grifo.zip
zip -qrX ../dist/grifo.zip grifo -x '*/__pycache__/*' '*.pyc'
echo "Done: dist/grifo.zip"
