import redis

r = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

r.set("project", "Proxy Cache")
print(r.get("project"))