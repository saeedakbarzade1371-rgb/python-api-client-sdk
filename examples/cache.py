"""Enable in‑memory caching for GET requests."""

from api_client import ApiClient
from api_client.plugins.cache import CacheMiddleware

cache = CacheMiddleware(max_size=100, ttl_seconds=30)
client = ApiClient("https://api.example.com", middlewares=[cache])

# First call hits network
data1 = client.get("/products")
# Second identical call returns cached data instantly
data2 = client.get("/products")
