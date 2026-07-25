# Event model

HTTP
   │
   ▼
StockMovementService
   │
   ├── StockMovement
   ├── Inventory
   └── Outbox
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
        ▼
NotificationService