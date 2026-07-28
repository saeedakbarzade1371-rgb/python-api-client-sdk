"""Demonstrates different authentication strategies."""

from api_client import ApiClient
from api_client.auth import ApiKeyAuth, BearerAuth, CustomHeaderAuth

# API Key
client1 = ApiClient("https://api.example.com", auth=ApiKeyAuth("key"))

# Bearer token
client2 = ApiClient("https://api.example.com", auth=BearerAuth("jwt"))

# Custom headers
client3 = ApiClient("https://api.example.com", auth=CustomHeaderAuth({"X-Tenant-ID": "acme"}))

# All clients now have authentication applied automatically
print(client1.get("/secure-data"))
