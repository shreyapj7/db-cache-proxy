
import time
import requests
import subprocess
import json
import csv

URL = "http://127.0.0.1:8000/products"
database_times = []
cache_times = []

for i in range(10):
    # Remove cached data to force a database request
    subprocess.run(
        ["docker", "exec", "redis-cache",
         "redis-cli", "DEL", "products"],
        capture_output=True,
        text=True,
        check=True
    )

    start = time.perf_counter()
    response = requests.get(URL)
    database_elapsed = (time.perf_counter() - start) * 1000
    response.raise_for_status()
    database_times.append(database_elapsed)

    # The next request should use the cached data
    start = time.perf_counter()
    response = requests.get(URL)
    cache_elapsed = (time.perf_counter() - start) * 1000
    response.raise_for_status()
    cache_times.append(cache_elapsed)

    print(
        f"Round {i + 1}: "
        f"database={database_elapsed:.2f} ms, "
        f"cache={cache_elapsed:.2f} ms"
    )

print("\n--- Benchmark Summary ---")
print(f"Average database request: "
      f"{sum(database_times) / len(database_times):.2f} ms")
print(f"Average cache request: "
      f"{sum(cache_times) / len(cache_times):.2f} ms")
print(f"Cache hit rate in paired tests: "
      f"{len(cache_times) / (len(database_times) + len(cache_times)) * 100:.1f}%")

with open("benchmark_results.csv", "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "round",
        "database_time_ms",
        "cache_time_ms"
    ])

    for i in range(10):
        writer.writerow([
            i + 1,
            round(database_times[i], 2),
            round(cache_times[i], 2)
        ])

print("Results saved to benchmark_results.csv")
