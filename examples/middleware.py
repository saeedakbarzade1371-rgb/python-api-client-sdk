"""Custom middleware pipeline with logging and rate limiting."""

from api_client import ApiClient, ClientConfig
from api_client.auth import ApiKeyAuth
from api_client.http.middleware import (
    AuthMiddleware,
    LoggingMiddleware,
    MiddlewarePipeline,
    RateLimitMiddleware,
)
from api_client.rate_limit import RateLimitHandler

config = ClientConfig(base_url="https://api.example.com", max_retries=3)
pipeline = MiddlewarePipeline()
pipeline.add(LoggingMiddleware())
pipeline.add(AuthMiddleware(ApiKeyAuth("key")))
pipeline.add(RateLimitMiddleware(RateLimitHandler()))

client = ApiClient(config=config, middlewares=pipeline.middlewares)
data = client.get("/data")
