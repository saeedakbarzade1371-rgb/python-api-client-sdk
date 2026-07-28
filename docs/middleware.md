
---

## `docs/middleware.md`

```markdown
# Middleware

Middleware components allow you to inject cross‑cutting logic into every request/response cycle.

## Built‑in Middleware

- `AuthMiddleware` – Applies a `BaseAuth` strategy to inject headers.
- `RateLimitMiddleware` – Checks rate‑limit headers and throttles if needed.
- `LoggingMiddleware` – Logs structured information about each request.
- `CacheMiddleware` – Caches GET responses in memory (see [Caching](plugins.md)).
- `CircuitBreakerMiddleware` – Prevents requests to a failing endpoint (see [Circuit Breaker](plugins.md)).

## Custom Middleware

Create a class that inherits from `BaseMiddleware`:

```python
from api_client.http.middleware import BaseMiddleware
import time

class TimingMiddleware(BaseMiddleware):
    def before_request(self, request):
        request._start = time.perf_counter()
        return request

    def after_response(self, response):
        elapsed = time.perf_counter() - response.request._start
        print(f"{response.request.url} took {elapsed:.2f}s")
        return response