# Event model

HTTP Request
      │
      ▼
StockMovementService
      │
      ├── изменение склада
      ├── audit log
      ├── запись в Outbox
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
      ┌────────┴────────┐
      │                 │
   success           exception
      │                 │
      ▼                 ▼
 Notification      RetryPolicy
                         │
                    все попытки
                    исчерпаны
                         │
                         ▼
                 DeadLetterPublisher
                         │
                         ▼
                      DLQ Topic