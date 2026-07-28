"""Basic usage: endpoint wrapper and generic HTTP."""

from api_client import ApiClient
from api_client.auth import BearerAuth
from contrib.products import ProductsClient

client = ApiClient("https://api.example.com", auth=BearerAuth("secret"))
products = ProductsClient(client)

# Use the typed wrapper
for product in products.list(page=1, page_size=10):
    print(product["name"])

# Generic HTTP is also available
users = client.get("/users")
print(users)
