# Warehouse

A backend application for warehouse management built with FastAPI and modern event-driven architecture.

The project demonstrates how to design reliable backend systems using asynchronous Python, Domain Events, Transactional Outbox, Kafka, and idempotent event processing.

> This project was created as an architectural playground and portfolio project to explore production-grade backend patterns rather than to implement a complete warehouse management system.

---

## Features

- RBAC authorization
- Warehouse inventory management
- Product movements
- REST API
- Async PostgreSQL (SQLAlchemy) access
- Dependency Injection using modern-di
- Event-driven architecture
- Transactional Outbox
- Apache Kafka integration
- Retry & Dead Letter Queue
- Idempotent event processing
- Clean Architecture principles
- MCP Server

---

## Technology Stack

### Backend

- Python 3.14
- FastAPI
- SQLAlchemy 2
- Pydantic 2
- modern-di
- FastMCP

### Storage

- PostgreSQL
- Local storage / MinIO

### Messaging

- Apache Kafka
- aiokafka

### Infrastructure

- Docker
- Docker Compose
- Alembic

---

# Architecture

The application follows an event-driven architecture.

```
                    HTTP Request
                          │
                          ▼
                     FastAPI API
                          │
                    Business Logic
                          │
                          ▼
                     PostgreSQL
                          │
                 Transactional Outbox
                          │
                    Outbox Publisher
                          │
                          ▼
                        Kafka
               ┌──────────┴──────────┐
               ▼                     ▼
      Notification Consumer   Other Consumers
               │
               ▼
       Retry → DLQ → Idempotency
```

---

# Implemented Patterns

## Transactional Outbox

Domain events are stored in the database within the same transaction as business data.

A background publisher later delivers events to Kafka.

This guarantees that events are never lost between PostgreSQL and Kafka.

---

## Event Dispatcher

Consumers are decoupled from concrete event implementations.

Each incoming event is mapped through an event registry and dispatched to its corresponding handler.

Adding a new event requires only:

- defining an Event
- implementing a Handler
- registering it

without modifying consumer infrastructure.

---

## Retry

Consumers automatically retry failed message processing.

Current retry strategy:

```
1 second

↓

3 seconds

↓

10 seconds

↓

Dead Letter Queue
```

---

## Dead Letter Queue

Messages that cannot be processed are published into a dedicated Kafka topic.

DLQ events preserve

- original payload
- error type
- error message
- timestamp
- original topic

allowing further inspection or replay.

---

## Idempotency

Consumers guarantee at-least-once delivery safety.

Processed events are stored in a dedicated table.

Duplicate deliveries are detected and ignored.

---

## Domain Events

Current events include:

- StockMovementRecorded
- NewProductRecorded

New events can be added independently without changing the consumer implementation.

---

# Project Structure

```
app/
 ├── api/
 ├── consumers/
 ├── messaging/
 │    ├── handlers/
 │    ├── dispatcher.py
 │    ├── dlq_publisher.py
 │    └── kafka_event_bus.py
 ├── models/
 ├── publishers/
 ├── repositories/
 ├── services/
 ├── workers/
 └── ioc.py
```

---

# Running

```bash
docker compose \
    -f docker-compose.yml \
    -f infra/docker-compose.kafka.yml \
    -f infra/docker-compose.db.yml up
```

Run database migrations

```bash
docker compose \
    -f docker-compose.yml \
    -f infra/docker-compose.kafka.yml \
    -f infra/docker-compose.db.yml run --service-ports application sh -c "sleep 1 && uv run alembic upgrade head"

```

---

# Future Improvements

- Kubernetes deployment
- Prometheus metrics
- OpenTelemetry tracing
- CQRS read models
- Saga orchestration
- Event replay
- Snapshot support
- WebSocket notifications

---

# Purpose

The goal of this repository is to explore backend architecture commonly used in production systems, including reliable messaging, event processing, asynchronous programming, and scalable service design.


# AI Integration

The project exposes warehouse operations through
the Model Context Protocol (MCP), allowing AI
assistants to interact with the system using
structured tools.