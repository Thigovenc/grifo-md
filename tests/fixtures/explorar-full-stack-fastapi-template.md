# Full Stack FastAPI Template por dentro

O Full Stack FastAPI Template é um ponto de partida para aplicações web: um backend em FastAPI com PostgreSQL e um painel em React, já com login por JWT, cadastro, recuperação de senha por e-mail, administração de usuários e um CRUD de exemplo ("items"). Desde julho de 2026, o próprio FastAPI serve o frontend compilado, então em produção há um único serviço web, mais o banco. A publicação padrão é no FastAPI Cloud por GitHub Actions, com Docker Compose e Traefik como alternativa em servidor próprio. O ponto que mais merece atenção é o arquivo `.env` versionado, que traz senhas padrão `changethis`: o backend se recusa a subir com elas fora do modo de desenvolvimento, mas é preciso trocá-las antes de publicar.

> Explorado em 30/12/2026, no commit `7578e89` (21/12/2026) de [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template). Fontes: o código e a documentação do repositório.

## Contexto

- **Para quem:** times que querem começar um produto web sem montar do zero autenticação, banco, painel e deploy. ([README.md](https://github.com/fastapi/full-stack-fastapi-template/blob/master/README.md))
- **Como se usa:** com o botão "Use this template" do GitHub, que cria um repositório novo a partir deste. (`README.md`)
- **O que já vem pronto:** login, cadastro, troca e recuperação de senha, painel de administração de usuários, CRUD de itens, tema escuro, e-mails com React Email e testes de ponta a ponta com Playwright. (`README.md`)
- **Fora do escopo:** regras de negócio. O CRUD de "items" existe para ser trocado pelo domínio de cada projeto. (inferido: o modelo `Item` só tem título e descrição, em `backend/app/models.py`)
- **Licença:** MIT. (`LICENSE`)

## Visão geral

O navegador fala com um único serviço, o backend, que entrega tanto a API em `/api/v1` quanto as páginas do painel. O backend grava no PostgreSQL e envia e-mails por SMTP. Em servidor próprio, o Traefik fica na frente, termina o HTTPS e encaminha para o backend e para o Adminer.

```mermaid
flowchart LR
  N[Navegador] -->|HTTPS| T[Traefik]
  T --> B[Backend FastAPI<br/>API + painel React]
  T --> A[Adminer]
  B --> P[(PostgreSQL)]
  A --> P
  B -->|SMTP| E[Servidor de e-mail]
  B -.->|erros| S[Sentry]
```

## Componentes

### Aplicação

- **Backend (FastAPI, Python 3.14):** expõe a API em `/api/v1` e serve o frontend compilado na raiz `/`. Roda com `fastapi run --workers 4`. (`backend/app/main.py`, `backend/Dockerfile`)
- **Painel (React, TypeScript, Vite):** usa TanStack Router e TanStack Query, Tailwind CSS e shadcn/ui. Guarda o token de acesso no `localStorage` e, a cada resposta 401 ou 403, apaga o token e volta para `/login`. (`frontend/src/main.tsx`)
- **Cliente da API gerado:** o comando `generate-client` usa o `openapi-ts` para gerar o cliente TypeScript a partir do OpenAPI do backend. Por isso, cada rota recebe um id único no formato `<tag>-<nome>`. (`frontend/package.json`, `backend/app/main.py`)
- **Modelos de e-mail (React Email):** ficam em `packages/react-email` e são exportados como HTML para `backend/app/email-templates`. (`packages/react-email/package.json`)

### Dados e serviços de apoio

- **PostgreSQL 18:** o banco da aplicação, acessado pelo SQLModel (por cima do SQLAlchemy) com o driver `psycopg`. As tabelas são criadas pelas migrações do Alembic, não pelo código. (`compose.yml`, `backend/app/core/config.py`, `backend/app/core/db.py`)
- **Adminer:** interface web para inspecionar o banco, publicada no subdomínio `adminer.`. (`compose.yml`)
- **Mailpit (só no desenvolvimento):** captura os e-mails enviados, em vez de entregá-los, e os mostra em `localhost:8025`. (`compose.override.yml`, `development.md`)
- **Sentry (opcional):** recebe os erros quando `SENTRY_DSN` está definido e o ambiente não é de desenvolvimento. (`backend/app/main.py`)

### Infraestrutura

- **Traefik 3.7:** proxy reverso que lê as etiquetas dos contêineres no Docker. No deploy próprio, redireciona HTTP para HTTPS e obtém certificados do Let's Encrypt. (`compose.yml`, `compose.deploy.yml`)
- **GitHub Actions:** testes do backend, testes com Docker Compose, Playwright, pre-commit e o deploy. (`.github/workflows/`)
- **FastAPI Cloud:** destino padrão de publicação, com o banco no Neon ou no Supabase. ([deployment.md](https://github.com/fastapi/full-stack-fastapi-template/blob/master/deployment.md))

## Rotas da API

Todas ficam sob `/api/v1`. As rotas de `private` só existem quando `FASTAPI_ENV` é `development`. (`backend/app/api/main.py`)

| Grupo | Rotas | Quem pode |
|---|---|---|
| Login | `POST /login/access-token`, `POST /login/test-token`, `POST /password-recovery/{email}`, `POST /reset-password/` | público, exceto `test-token` |
| Usuários | `GET`, `POST /users/`; `GET`, `PATCH`, `DELETE /users/me`; `PATCH /users/me/password`; `POST /users/signup`; `GET`, `PATCH`, `DELETE /users/{user_id}` | listar, criar, alterar e apagar outros: só superusuário; `signup`: público |
| Itens | `GET`, `POST /items/`; `GET`, `PUT`, `DELETE /items/{id}` | o dono do item, ou um superusuário |
| Utilidades | `GET /utils/health-check/`, `POST /utils/test-email/` | público; o e-mail de teste só para superusuário |
| Privadas | `POST /private/users/` | qualquer um, sem login, mas só existe no desenvolvimento |

(`backend/app/api/routes/`)

## Fluxos

### Entrar no painel

1. O painel envia e-mail e senha ao backend em `POST /api/v1/login/access-token`, como formulário OAuth2. (`backend/app/api/routes/login.py`)
2. O backend procura o usuário no PostgreSQL pelo e-mail. (`backend/app/crud.py`)
3. O backend confere a senha com Argon2, aceitando também hashes antigos em bcrypt. Se o hash estiver num formato antigo, grava a versão nova. Quando o e-mail não existe, ele faz a mesma verificação com um hash falso, para a resposta demorar o mesmo e não revelar quais e-mails existem. (`backend/app/crud.py`, `backend/app/core/security.py`)
4. O backend devolve ao painel um JWT assinado com `SECRET_KEY` (HS256), válido por 8 dias. (`backend/app/core/config.py`, `backend/app/core/security.py`)
5. O painel guarda o token no `localStorage` e o envia em cada chamada seguinte. (`frontend/src/main.tsx`)
6. Em cada rota protegida, o backend decodifica o token, busca o usuário no banco e recusa usuários inativos. (`backend/app/api/deps.py`)

### Criar um item

1. O painel envia título e descrição ao backend em `POST /api/v1/items/`, com o token. (`backend/app/api/routes/items.py`)
2. O backend identifica o usuário pelo token e o define como dono do item. (`backend/app/api/routes/items.py`)
3. O backend grava o item no PostgreSQL e devolve ao painel o item criado. (`backend/app/api/routes/items.py`)

Quem não é superusuário só lista e altera os próprios itens. Ao apagar um usuário, os itens dele são apagados juntos, em cascata. (`backend/app/models.py`)

### Recuperar a senha

1. O painel pede ao backend a recuperação em `POST /api/v1/password-recovery/{email}`. (`backend/app/api/routes/login.py`)
2. Se o e-mail existir, o backend gera um token de redefinição e envia o link por SMTP. O token é um JWT com o e-mail, assinado com `SECRET_KEY` e válido por 48 horas. A resposta é sempre a mesma, exista ou não o e-mail. (`backend/app/api/routes/login.py`, `backend/app/utils.py`)
3. A pessoa abre o link e o painel envia o token e a senha nova ao backend em `POST /api/v1/reset-password/`. (`backend/app/api/routes/login.py`)

### Publicar no FastAPI Cloud

1. Um push na branch `master` dispara o workflow `deploy.yml` no GitHub Actions. (`deployment.md`)
2. O workflow compila o frontend para dentro de `backend/app/frontend`. (`.github/workflows/deploy.yml`)
3. O workflow roda `scripts/prestart.sh`, que aplica as migrações do Alembic no PostgreSQL e cria o primeiro superusuário. (`backend/scripts/prestart.sh`)
4. O workflow publica com `fastapi deploy`. (`.github/workflows/deploy.yml`)

## Dados

São duas tabelas: `user` e `item`. Cada item tem um dono, e os ids são UUID. Trecho real de `backend/app/models.py`:

```python
class User(UserBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    created_at: datetime | None = Field(default_factory=get_datetime_utc)
    items: list[Item] = Relationship(back_populates="owner", cascade_delete=True)

class Item(ItemBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)
    owner_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
```

- **user:** e-mail único, nome, senha com hash, `is_active`, `is_superuser` e data de criação.
- **item:** título (até 255 caracteres), descrição opcional, dono e data de criação.
- **Migrações:** 6 arquivos em `backend/app/alembic/versions/`, por exemplo a troca de ids inteiros por UUID e a exclusão em cascata. (`backend/app/alembic/versions/`)

## Como rodar e configurar

Para desenvolver, o banco e o Mailpit rodam no Docker, e o backend e o Vite rodam direto na máquina (`development.md`):

```bash
docker compose up -d db mailpit
cd backend && uv sync && uv run bash scripts/prestart.sh && uv run fastapi dev
# em outro terminal, na raiz
bun install && bun run dev
```

Endereços locais: painel em `localhost:5173`, API em `localhost:8000`, documentação interativa em `localhost:8000/docs` e Mailpit em `localhost:8025`. Também dá para subir tudo com `docker compose watch`. (`development.md`)

Trecho de `compose.yml`, com o backend esperando o banco ficar saudável:

```yaml
services:
  db:
    image: postgres:18
  adminer:
    image: adminer
    depends_on:
      - db
  backend:
    image: backend:latest
    depends_on:
      db:
        condition: service_healthy
```

Variáveis obrigatórias (só os nomes): `PROJECT_NAME`, `SECRET_KEY`, `FIRST_SUPERUSER`, `FIRST_SUPERUSER_PASSWORD` e `DATABASE_URL`. As de e-mail (`SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD`, `EMAILS_FROM_EMAIL`) e o `SENTRY_DSN` são opcionais. O envio de e-mail só funciona com `SMTP_HOST` e `EMAILS_FROM_EMAIL` definidos. (`backend/app/core/config.py`, `deployment.md`)

## Decisões de arquitetura

| Decisão | Motivo | Contrapartida |
|---|---|---|
| FastAPI serve o frontend compilado | Um só serviço e um só domínio, sem CORS em produção (`README.md`, `backend/app/main.py`) | Cada mudança no frontend exige nova compilação e novo deploy do backend |
| JWT no `localStorage` | Simples, sem sessão no servidor (`frontend/src/main.tsx`) | Um script injetado na página consegue ler o token (inferido: é o risco conhecido de `localStorage`) |
| Token de acesso por 8 dias, sem token de renovação | Menos idas ao login (`backend/app/core/config.py`) | Um token vazado vale por até 8 dias (inferido: não há rota de revogação nas rotas listadas) |
| Argon2 com bcrypt aceito e migrado no login | Senhas antigas continuam valendo e são atualizadas aos poucos (`backend/app/core/security.py`, `backend/app/crud.py`) | Duas bibliotecas de hash para manter |
| Tabelas só por migração do Alembic | Histórico de mudanças do banco versionado (`backend/app/core/db.py`) | É preciso rodar `prestart.sh` antes de cada deploy |

## O que está mudando

- Em seis meses, os arquivos mais alterados são as notas de versão, os arquivos de dependências (`uv.lock`, `bun.lock`), `compose.yml` e os workflows. Ou seja, o trabalho recente é de manutenção e deploy, e não de novas funções. (histórico do git)
- A mudança mais recente de comportamento corrige erros 502 intermitentes quando o Traefik reaproveita conexões ociosas: o backend agora mantém a conexão aberta por 100 segundos, acima dos 90 do Traefik. (commit de 22/12/2026; `FASTAPI_TIMEOUT_KEEP_ALIVE` em `compose.yml`)
- Em agosto de 2026, o CORS foi simplificado e o modo de desenvolvimento passou a ser indicado por `FASTAPI_ENV`. Em julho, o frontend passou a ser servido pelo FastAPI. (histórico de `backend/app/main.py`)

## Riscos

- **Senhas padrão versionadas:** o `.env` do repositório traz três valores `changethis`. O backend levanta erro com eles fora do desenvolvimento, mas, com `FASTAPI_ENV=development`, só avisa. (`.env`, `backend/app/core/config.py`)
- **Rota privada sem login:** `POST /private/users/` cria usuários sem exigir token e fica ativa sempre que `FASTAPI_ENV` é `development`. Um ambiente publicado com esse valor deixaria qualquer um criar contas. (`backend/app/api/main.py`, `backend/app/api/routes/private.py`)
- **Link de redefinição reutilizável:** o token de redefinição não guarda estado, então o mesmo link funciona até expirar, mesmo depois de usado. (inferido: `verify_password_reset_token` só confere assinatura e validade, em `backend/app/utils.py`)
- **Sem limite de tentativas de login:** nenhuma rota ou middleware no backend limita tentativas. (busca por "rate" e "limit" no código Python; o Traefik pode ser configurado para isso, mas não está nos arquivos lidos)
- **Banco acessível pelo CI:** o deploy roda as migrações a partir do GitHub Actions, então o PostgreSQL precisa aceitar conexões dos runners do GitHub. (`deployment.md`)
- **Adminer publicado:** no deploy com Docker Compose, o Adminer fica num subdomínio público, protegido só pela senha do banco. (`compose.deploy.yml`; não há autenticação extra nas etiquetas lidas)

## Perguntas em aberto

- Os times que usam o template costumam acrescentar limite de tentativas de login e revogação de tokens? A documentação não trata disso. Vale olhar as issues do repositório.
- O FastAPI Cloud aplica limites de requisição por conta própria? Não está na documentação do repositório; ver a documentação do FastAPI Cloud.
- Qual é a cobertura dos testes? Existem 21 arquivos de teste, entre Pytest e Playwright, e um workflow de cobertura, mas o número não aparece no repositório. (`.github/workflows/coverage-status.yml`)

## Glossário

- **JWT:** token assinado que prova quem é o usuário, enviado a cada chamada.
- **SQLModel:** biblioteca que junta os modelos do banco (SQLAlchemy) e os de validação (Pydantic) numa mesma classe.
- **Alembic:** ferramenta de migrações do banco para Python.
- **Superusuário:** conta com permissão de administrar outros usuários e ver todos os itens.
- **Traefik:** proxy reverso que descobre os serviços pelas etiquetas do Docker.

## Fontes

1. Repositório [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template), commit `7578e89`, consultado em 30/12/2026.
2. [README.md](https://github.com/fastapi/full-stack-fastapi-template/blob/master/README.md): tecnologias e funções.
3. [development.md](https://github.com/fastapi/full-stack-fastapi-template/blob/master/development.md): ambiente local, Compose e `.env`.
4. [deployment.md](https://github.com/fastapi/full-stack-fastapi-template/blob/master/deployment.md): publicação no FastAPI Cloud e variáveis.
5. Código lido: `backend/app/main.py`, `backend/app/api/main.py`, `backend/app/api/deps.py`, `backend/app/api/routes/login.py`, `backend/app/api/routes/items.py`, `backend/app/api/routes/users.py`, `backend/app/models.py`, `backend/app/crud.py`, `backend/app/core/config.py`, `backend/app/core/security.py`, `backend/app/core/db.py`, `backend/app/utils.py`, `backend/app/api/routes/utils.py`, `backend/app/api/routes/private.py`, `backend/Dockerfile`, `backend/scripts/prestart.sh`, `frontend/src/main.tsx`.
6. Infraestrutura lida: `compose.yml`, `compose.override.yml`, `compose.deploy.yml`, `.github/workflows/deploy.yml`.
7. Histórico do git: `git log` dos últimos 6 meses e de `backend/app/main.py`.
