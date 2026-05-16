# FreshCart: High-Throughput Grocery E-commerce API

## Overview
FreshCart is a performance-optimized E-commerce backend built for grocery delivery services where inventory accuracy and flash-sale handling are critical. Built with **FastAPI** and **MySQL**.

## Technical Stack
- **Framework:** FastAPI (Python 3.12+)
- **Database:** MySQL 8.0
- **ORM:** SQLAlchemy 2.0 (Async with `aiomysql`)
- **Validation:** Pydantic v2
- **Caching:** Redis (for inventory locking and rate limiting)
- **Security:** OAuth2 + JWT

## Architectural Patterns
- **Optimistic/Pessimistic Concurrency Control:** Essential for high-concurrency inventory management.
- **Unit of Work Pattern:** Ensuring transactional integrity across multiple repository calls.
- **Event Sourcing (Lite):** Tracking inventory state changes for audit trails.
- **Vertical Slicing:** Organizing code by features rather than layers where it improves developer velocity.

## Project Structure
```text
FreshCart/
├── app/
│   ├── api/          # Feature-based routers
│   ├── core/         # Config, security, exceptions
│   ├── models/       # SQLAlchemy models
│   ├── schemas/      # Pydantic validation
│   ├── services/     # Business logic & Domain services
│   ├── repositories/ # MySQL data access
│   ├── db/           # Async engine & session management
│   └── main.py       # Entry point
├── tests/            # High-concurrency tests
└── scripts/          # Database seeding
```
