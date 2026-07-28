
---

## `docs/plugins.md`

```markdown
# Plugins

Plugins are optional middleware that provide advanced features. They live in `api_client/plugins/`.

## Cache

The `CacheMiddleware` stores successful GET responses in memory.

### Usage

```python
from api_client.plugins.cache import CacheMiddleware
from api_client import ApiClient

cache = CacheMiddleware(max_size=200, ttl_seconds=60)
client = ApiClient("https://api.example.com", middlewares=[cache])