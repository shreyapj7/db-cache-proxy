
import requests

URL = "http://127.0.0.1:8000/products"

# Workload A: request the same data 10 times
print("Workload A: repeated requests")

for i in range(10):
    response = requests.get(URL)
    data = response.json()
    print(f"Request {i + 1}: {data['source']}")

