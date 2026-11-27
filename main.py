from fastapi import FastAPI
import pg8000.dbapi
import redis
import json
import time
import os

app = FastAPI()
total_requests = 0
cache_hits = 0
cache_misses = 0

#connect redis
cache = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

def get_db_connection():
    return pg8000.dbapi.connect(
        host="localhost",
        port=1707,
        database="proxy_cache_db",
        user="postgres",
        password=os.getenv("POSTGRES_PASSWORD")
    )


@app.get("/products")
def get_products():
    global total_requests, cache_hits, cache_misses
    start_time = time.perf_counter()
    total_requests += 1

    cache_key = "products"
    cached_data = cache.get(cache_key)

    if cached_data:
        cache_hits += 1
        elapsed = (time.perf_counter() - start_time) * 1000
        return {
            "source": "cache",
            "response_time_ms": round(elapsed, 2),
            "products": json.loads(cached_data)
        }

    cache_misses += 1

    conn = get_db_connection()
    try:
       cur = conn.cursor()
       cur.execute("SELECT id, name, price FROM products")
       rows = cur.fetchall()
       cur.close()
    finally:
       conn.close()

    products = [
        {"id": row[0], "name": row[1], "price": float(row[2])}
        for row in rows
    ]

    cache.set(cache_key, json.dumps(products), ex=60)

    elapsed = (time.perf_counter() - start_time) * 1000
    return {
        "source": "database",
        "response_time_ms": round(elapsed, 2),
        "products": products
    }


@app.get("/metrics")
def get_metrics():
    hit_rate = (
        cache_hits / total_requests * 100
        if total_requests else 0
    )
    return {
        "total_requests": total_requests,
        "cache_hits": cache_hits,
        "cache_misses": cache_misses,
        "hit_rate_percent": round(hit_rate, 2)
    }



@app.get("/products/{product_id}")
def get_product(product_id: int):
    global total_requests, cache_hits, cache_misses

    start_time = time.perf_counter()
    total_requests += 1

    cache_key = f"product:{product_id}"
    frequency_key = f"frequency:{product_id}"

    # Track how frequently this product is requested
    request_count = cache.incr(frequency_key)

    if request_count == 1:
        cache.expire(frequency_key, 300)

    # Check Redis cache
    cached_data = cache.get(cache_key)

    if cached_data:
        cache_hits += 1
        elapsed = (time.perf_counter() - start_time) * 1000

        return {
            "source": "cache",
            "response_time_ms": round(elapsed, 2),
            "product": json.loads(cached_data)
        }

    cache_misses += 1

    # Fetch product from PostgreSQL
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, name, price FROM products WHERE id = %s",
            (product_id,)
        )
        row = cur.fetchone()
        cur.close()
    finally:
        conn.close()

    if row is None:
        return {"error": "Product not found"}

    product = {
        "id": row[0],
        "name": row[1],
        "price": float(row[2])
    }

    # Cache only frequently requested products
    if request_count >= 3:
        cache.set(cache_key, json.dumps(product), ex=60)

    elapsed = (time.perf_counter() - start_time) * 1000

    return {
        "source": "database",
        "response_time_ms": round(elapsed, 2),
        "product": product
    }


