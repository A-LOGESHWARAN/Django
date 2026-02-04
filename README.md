# 📦 Aforro – Backend Developer Assignment

This repository contains the backend implementation for the **Aforro Backend Developer Assignment**.  
The project is built using **Django** and **Django REST Framework** and demonstrates order management with inventory validation, async processing, Redis integration, Dockerization, and automated testing.

---

## 🛠 Tech Stack

- Python  
- Django  
- Django REST Framework  
- Redis  
- Celery  
- Docker & Docker Compose  
- SQLite (used for development and testing)

---

## 📂 Project Overview

The system manages:
- Stores and their inventories
- Products and categories
- Orders with multiple items
- Inventory validation with transactional safety
- Asynchronous background processing using Celery
- Search functionality with filters and sorting

---

## 🚀 Project Setup & Run Instructions

### Option 1: Run Locally (Without Docker)

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver

```
### Option 2: Run Using Docker (Recommended)
```bash
docker-compose build
docker-compose up
```
This will start:
    Django web server
    Redis service
    Celery worker

### Seed Data Command

A custom Django management command is provided to seed initial data.

```bash
python manage.py seed_data
```
This command creates:
    A sample store
    A product category (Electronics)
    Sample products
    Inventory records for the store

### API Details 
Inventory records for the store

1️⃣ Create Order

Endpoint:

```bash
POST /api/orders/
```
Request Body:

```json
{
  "store_id": 1,
  "items": [
    {
      "product_id": 1,
      "quantity_requested": 2
    }
  ]
}
```
Success Response (201 Created):

```json
{
  "order_id": 1,
  "status": "CONFIRMED"
}
```

Failure Response (400 Bad Request – insufficient inventory or empty items)
```json
{
  "items": [
    "Order must contain at least one item"
  ]
}
```
2️⃣ List Orders by Store

Endpoint:
```bash
GET /api/stores/{store_id}/orders/
```
Response :
```json
[
  {
    "id": 1,
    "status": "CONFIRMED",
    "created_at": "2026-02-03T14:03:06Z",
    "total_items": 2
  }
]
```
3️⃣ Search Products

Endpoint : 

Example:
```bash
GET /api/search/products/?q=iphone&store_id=1&in_stock=true&sort=price
```
Response:
```json
[
  {
    "id": 1,
    "title": "iPhone 14",
    "description": "",
    "price": "70000.00",
    "category": "Electronics",
    "inventory_quantity": 8
  }
]
```

### Tests

```bash
docker-compose exec web python manage.py test
```

### 🧠 Assumptions & Design Decisions

  - Inventory rows are locked using select_for_update() to prevent race conditions
  - Orders are created only after full inventory validation
  - Redis is used for async task processing (can be extended for caching or rate limiting)
  - SQLite is used for simplicity; the system is database-agnostic
  - Docker is used to ensure consistent and reproducible environments


### 📈 Scalability Considerations

  - Atomic database transactions ensure data consistency
  - Celery allows background processing and horizontal scaling
  - Redis supports distributed task queues
  - Docker enables easy deployment and service scaling

### 🔄 Async Workflow Summary

1. Client places an order
2. Inventory is validated inside an atomic transaction
3. Order is confirmed immediately
4. A Celery task is dispatched for order confirmation
5. Celery worker processes the task using Redis as broker

### ✅ Submission Notes

  - This repository includes the full backend implementation
  - All required APIs, validations, and integrations are completed
  - Redis, Celery, Docker, and automated tests are fully configured
  - This README serves as the primary project documentation

