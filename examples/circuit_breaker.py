"""Circuit breaker protecting an unstable endpoint."""

from api_client import ApiClient
from api_client.plugins.circuit_breaker import CircuitBreakerMiddleware, CircuitBreakerOpenError

breaker = CircuitBreakerMiddleware(failure_threshold=3, recovery_timeout=60)
client = ApiClient("https://unstable.api", middlewares=[breaker])

try:
    client.get("/data")
except CircuitBreakerOpenError:
    print("Circuit is open – please try again later.")
