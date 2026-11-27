# DB Cache Proxy

A FastAPI-based database caching proxy using Redis and PostgreSQL to reduce database load and improve API response times.

## Overview

DB Cache Proxy follows a cache-aside approach to retrieve product data efficiently.

- **Cache HIT:** Data is retrieved directly from Redis.
- **Cache MISS:** Data is fetched from PostgreSQL, stored in Redis, and returned to the client.
- **TTL:** Cached entries expire after 60 seconds.

## Tech Stack

- Python
- FastAPI
- PostgreSQL
- Redis
- Docker
- Uvicorn

## Features

- REST API for retrieving all products and individual products.
- Redis-based caching.
- Cache HIT/MISS tracking.
- Automatic cache expiration using TTL.
- API performance metrics.
- Benchmark and workload testing scripts.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/products` | Retrieve all products |
| GET | `/products/{product_id}` | Retrieve a product by ID |
| GET | `/metrics` | View cache performance metrics |

## Setup and Run

1. Clone the repository:
   `git clone https://github.com/shreyapj7/db-cache-proxy.git`

2. Install dependencies:
   `pip install -r requirements.txt`

3. Start Redis using Docker:
   `docker start redis-cache`

4. Set your PostgreSQL password as an environment variable in PowerShell:
   `$env:POSTGRES_PASSWORD = "your_password"`

5. Start the FastAPI server:
   `python -m uvicorn main:app --reload`

6. Open the API documentation:
   `http://127.0.0.1:8000/docs`

## Project Structure

- `main.py` – FastAPI application and caching logic.
- `benchmark.py` – Performance benchmarking.
- `test_redis.py` – Redis connectivity testing.
- `workload_test.py` – Workload testing.
- `workload_test_b.py` – Additional workload testing.
- `benchmark_results.csv` – Benchmark results.

## Future Improvements

- Adaptive caching strategies.
- Improved cache eviction policies.
- More detailed performance monitoring.
- Deployment and scalability improvements.
