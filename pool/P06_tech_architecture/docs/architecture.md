# ShopStream Platform -- Technical Architecture

## System Overview

ShopStream is an e-commerce order management platform built on a microservices architecture. The system handles approximately 15,000 orders per day and serves 200 concurrent merchants through a multi-tenant design.

## Services

The platform consists of four core services:

- **Auth Service** -- Manages user authentication and authorization using JWT tokens. Handles merchant onboarding, role-based access control, and API key issuance. Built with Node.js and Express.
- **Order Service** -- Processes order creation, updates, and fulfillment workflows. Implements a state machine for order lifecycle management (created, confirmed, packed, shipped, delivered, returned). Built with Python and FastAPI.
- **Inventory Service** -- Tracks stock levels across multiple warehouses, handles reservation logic during checkout, and synchronizes inventory with external supplier feeds. Built with Go.
- **Notification Service** -- Sends transactional emails, SMS alerts, and push notifications triggered by order status changes. Supports templated messages and delivery scheduling. Built with Python and Celery.

## Data Layer

- **PostgreSQL 15** -- Primary data store for auth, orders, and inventory. Each service owns its dedicated database schema.
- **Redis 7** -- Used for session caching, rate limiting, and as a message broker for lightweight pub/sub between services.

## Infrastructure

All services are containerized and deployed on a Kubernetes cluster (GKE) with three node pools. CI/CD is managed through GitHub Actions with automated staging deployments on every pull request merge.

## Known Pain Points

1. **Order processing latency** -- The Order Service makes synchronous calls to both the Inventory Service and the Notification Service during order creation. Under peak load, p95 latency exceeds 2 seconds, which is above our 800ms target.
2. **No circuit breaker** -- When the Notification Service experiences downtime, failures cascade into the Order Service, causing order creation to fail entirely. There is currently no circuit breaker or fallback mechanism in place.
3. **Database connection pooling** -- The Inventory Service occasionally exhausts its PostgreSQL connection pool during flash sale events, resulting in dropped requests.
