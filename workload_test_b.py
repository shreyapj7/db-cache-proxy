
import requests

URL = "http://127.0.0.1:8000/products"

product_ids = [100, 101, 102]

print("Workload B: different products")

for product_id in product_ids:
    response = requests.get(
        f"http://127.0.0.1:8000/products/{product_id}"
    )
    data = response.json()

    print(
        f"Product {product_id}: "
        f"source={data['source']}"
    )
