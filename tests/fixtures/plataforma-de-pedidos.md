# Plataforma de pedidos: arquitetura atual

Este documento descreve como os pedidos da loja passam pelos serviços, do app até a nota fiscal. Ele serve de base para a migração de pagamentos prevista para o próximo trimestre.

## Componentes

- **App web (Next.js):** onde o cliente monta o carrinho e acompanha o pedido.
- **App mobile (React Native):** mesma jornada do app web, para iOS e Android.
- **API Gateway (Kong):** autentica e encaminha as chamadas para os serviços internos.
- **Serviço de pedidos (Node.js):** cria pedidos e grava no PostgreSQL.
- **Serviço de pagamentos (Go):** cobra o cliente pelo Stripe e devolve o status.
- **Kafka:** recebe o evento `pedido.criado` e o evento `pagamento.aprovado`.
- **Worker de notificações:** consome os eventos e envia e-mail pelo SendGrid.
- **Worker fiscal:** gera a nota fiscal em PDF e guarda no S3.
- **Redis:** guarda as sessões e o cache do catálogo.

## Fluxo de um pedido

1. O app chama `POST /pedidos` no gateway.
2. O gateway encaminha a chamada ao serviço de pedidos.
3. O serviço de pedidos chama o serviço de pagamentos via gRPC.
4. Com o pagamento aprovado, o serviço de pedidos publica `pedido.criado` no Kafka.
5. O worker de notificações e o worker fiscal consomem o evento.

```javascript
// serviço de pedidos
await kafka.producer.send({
  topic: "pedido.criado",
  messages: [{ key: pedido.id, value: JSON.stringify(pedido) }]
});
```

## Ambiente local

```yaml
services:
  gateway:
    image: kong:3.6
    depends_on: [pedidos]
  pedidos:
    build: ./pedidos
    depends_on:
      - postgres
      - kafka
      - redis
  pagamentos:
    build: ./pagamentos
  notificacoes:
    build: ./workers/notificacoes
    depends_on:
      - kafka
  postgres:
    image: postgres:16
  kafka:
    image: bitnami/kafka:3.7
  redis:
    image: redis:7
```

## Banco de dados

O serviço de pedidos grava no PostgreSQL com este esquema:

```sql
CREATE TABLE clientes (
  id BIGSERIAL PRIMARY KEY,
  nome TEXT NOT NULL,
  email TEXT UNIQUE NOT NULL,
  criado_em TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE produtos (
  id BIGSERIAL PRIMARY KEY,
  sku TEXT UNIQUE NOT NULL,
  nome TEXT NOT NULL,
  preco_centavos INTEGER NOT NULL
);

CREATE TABLE pedidos (
  id BIGSERIAL PRIMARY KEY,
  cliente_id BIGINT NOT NULL REFERENCES clientes(id),
  status TEXT NOT NULL,
  total_centavos INTEGER NOT NULL,
  criado_em TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE itens_pedido (
  pedido_id BIGINT REFERENCES pedidos(id),
  produto_id BIGINT REFERENCES produtos(id),
  quantidade INTEGER NOT NULL,
  preco_centavos INTEGER NOT NULL,
  PRIMARY KEY (pedido_id, produto_id)
);

CREATE TABLE pagamentos (
  id BIGSERIAL PRIMARY KEY,
  pedido_id BIGINT NOT NULL,
  stripe_id TEXT,
  status TEXT NOT NULL,
  FOREIGN KEY (pedido_id) REFERENCES pedidos(id)
);
```

## Decisões

| Decisão | Motivo | Status |
|---|---|---|
| Eventos no Kafka | Desacoplar notificações e nota fiscal | Feito |
| gRPC entre pedidos e pagamentos | Menor latência no checkout | Feito |
| Trocar Stripe por adquirente própria | Reduzir taxa por transação | Em estudo |

## Riscos

- O serviço de pedidos depende do pagamentos de forma síncrona. Se o pagamentos cair, o checkout para.
- Ninguém é dono do worker fiscal hoje.
