#!/bin/sh
# Gera docs/index.html: o Grifo pronto para abrir no navegador ou publicar
cd "$(dirname "$0")/.." || exit 1
E=exemplos
python3 skill/grifo/scripts/montar.py $E/plano-de-lancamento.md $E/plataforma-de-pedidos.md -o docs/index.html --titulo Grifo \
  --resumo $E/plano-de-lancamento.resumo.md --arquitetura plataforma-de-pedidos.md=$E/plataforma-de-pedidos.arquitetura.json
