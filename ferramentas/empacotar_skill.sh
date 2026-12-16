#!/bin/sh
# Gera grifo.skill, o arquivo que se adiciona ao Claude
cd "$(dirname "$0")/../skill" || exit 1
rm -f ../grifo.skill
zip -qr ../grifo.skill grifo -x '*/__pycache__/*' '*.pyc' && echo "Pronto: grifo.skill"
