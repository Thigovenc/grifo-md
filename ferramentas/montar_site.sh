#!/bin/sh
# Gera docs/index.html: o Grifo pronto para abrir no navegador ou publicar
cd "$(dirname "$0")/.." || exit 1
python3 skill/grifo/scripts/montar.py exemplos/plano-de-lancamento.md -o docs/index.html --titulo Grifo --resumo exemplos/plano-de-lancamento.resumo.md
