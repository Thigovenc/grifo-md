Um template pronto de aplicação web: API em FastAPI com PostgreSQL e painel em React, com login, cadastro, recuperação de senha e administração de usuários. O código é sólido, mas é preciso trocar as senhas padrão e revisar alguns pontos antes de publicar.

- Em produção há um só serviço web: o próprio FastAPI entrega a API e o painel compilado. [ver no texto](<#trecho=o próprio FastAPI serve o frontend compilado>)
- O login devolve um JWT válido por 8 dias, guardado no navegador, sem token de renovação. [ver no texto](<#trecho=um JWT assinado com SECRET_KEY (HS256), válido por 8 dias>)
- A publicação padrão é no FastAPI Cloud, por GitHub Actions, que roda as migrações antes de cada deploy. [ver no texto](<#trecho=aplica as migrações do Alembic no PostgreSQL e cria o primeiro superusuário>)
- O `.env` versionado traz senhas `changethis`; o backend recusa esses valores fora do desenvolvimento. [ver no texto](<#trecho=traz três valores changethis>)
- Com `FASTAPI_ENV=development`, fica ativa uma rota que cria usuários sem login. [ver no texto](<#trecho=cria usuários sem exigir token>)
- Não há limite de tentativas de login nem revogação de tokens no código lido.
