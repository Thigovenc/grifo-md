# Order platform: current architecture

This document describes how the store's orders move through the services, from the app to the invoice. It is the basis for the payments migration planned for next quarter.

## Components

- **Web app (Next.js):** where the customer fills the cart and follows the order.
- **Mobile app (React Native):** the same journey as the web app, for iOS and Android.
- **API Gateway (Kong):** authenticates and forwards calls to the internal services.
- **Order service (Node.js):** creates orders and writes them to PostgreSQL.
- **Payment service (Go):** charges the customer through Stripe and returns the status.
- **Kafka:** receives the `order.created` event and the `payment.approved` event.
- **Notification worker:** consumes the events and sends email through SendGrid.
- **Invoice worker:** generates the invoice as a PDF and stores it in S3.
- **Redis:** stores sessions and the catalog cache.

## How an order flows

1. The app calls `POST /orders` on the gateway.
2. The gateway forwards the call to the order service.
3. The order service calls the payment service over gRPC.
4. Once the payment is approved, the order service publishes `order.created` to Kafka.
5. The notification worker and the invoice worker consume the event.

```javascript
// order service
await kafka.producer.send({
  topic: "order.created",
  messages: [{ key: order.id, value: JSON.stringify(order) }]
});
```

## Local environment

```yaml
services:
  gateway:
    image: kong:3.6
    depends_on: [orders]
  orders:
    build: ./orders
    depends_on:
      - postgres
      - kafka
      - redis
  payments:
    build: ./payments
  notifications:
    build: ./workers/notifications
    depends_on:
      - kafka
  postgres:
    image: postgres:16
  kafka:
    image: bitnami/kafka:3.7
  redis:
    image: redis:7
```

## Database

The order service writes to PostgreSQL with this schema:

```sql
CREATE TABLE customers (
  id BIGSERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  email TEXT UNIQUE NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE products (
  id BIGSERIAL PRIMARY KEY,
  sku TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  price_cents INTEGER NOT NULL
);

CREATE TABLE orders (
  id BIGSERIAL PRIMARY KEY,
  customer_id BIGINT NOT NULL REFERENCES customers(id),
  status TEXT NOT NULL,
  total_cents INTEGER NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE order_items (
  order_id BIGINT REFERENCES orders(id),
  product_id BIGINT REFERENCES products(id),
  quantity INTEGER NOT NULL,
  price_cents INTEGER NOT NULL,
  PRIMARY KEY (order_id, product_id)
);

CREATE TABLE payments (
  id BIGSERIAL PRIMARY KEY,
  order_id BIGINT NOT NULL,
  stripe_id TEXT,
  status TEXT NOT NULL,
  FOREIGN KEY (order_id) REFERENCES orders(id)
);
```

## Decisions

| Decision | Why | Status |
|---|---|---|
| Events on Kafka | Decouple notifications and invoices | Done |
| gRPC between orders and payments | Lower checkout latency | Done |
| Replace Stripe with our own acquirer | Lower fee per transaction | Under study |

## Risks

- The order service depends on payments synchronously. If payments goes down, checkout stops.
- Nobody owns the invoice worker today.
