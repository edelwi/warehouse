# Event model

REST API
    │
    ▼
StockMovementService
    │
    ├── запись StockMovement
    ├── запись Outbox
    └── COMMIT
            │
            ▼
      OutboxPublisher
            │
            ▼
          Kafka
            │
            ▼
    StockEventsConsumer
            │
     RetryPolicy
      │      │
      │      └────► Dead Letter Queue
      │
      ▼
Dispatcher
      │
      ▼
StockMovementRecordedHandler
      │
      ▼
IdempotencyService
      │
      ▼
NotificationService