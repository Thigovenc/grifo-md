#!/bin/sh
# Gera docs/index.html: o Grifo pronto para abrir no navegador ou publicar
cd "$(dirname "$0")/.." || exit 1
E=exemplos
python3 skill/grifo/scripts/montar.py $E/como-funciona-o-spotify.md $E/plano-de-lancamento.md $E/plataforma-de-pedidos.md \
  $E/explorar-full-stack-fastapi-template.md $E/explorar-cadeia-do-cafe.md $E/explorar-wikipedia.md -o docs/index.html --titulo Grifo \
  --resumo $E/como-funciona-o-spotify.resumo.md --arquitetura $E/como-funciona-o-spotify.arquitetura.json \
  --resumo plano-de-lancamento.md=$E/plano-de-lancamento.resumo.md --arquitetura plataforma-de-pedidos.md=$E/plataforma-de-pedidos.arquitetura.json \
  --resumo explorar-full-stack-fastapi-template.md=$E/explorar-full-stack-fastapi-template.resumo.md \
  --arquitetura explorar-full-stack-fastapi-template.md=$E/explorar-full-stack-fastapi-template.arquitetura.json \
  --resumo explorar-cadeia-do-cafe.md=$E/explorar-cadeia-do-cafe.resumo.md \
  --resumo explorar-wikipedia.md=$E/explorar-wikipedia.resumo.md --arquitetura explorar-wikipedia.md=$E/explorar-wikipedia.arquitetura.json
