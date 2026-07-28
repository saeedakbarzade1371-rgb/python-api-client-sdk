```markdown
# Python API Client SDK

<div align="center">

**A modern SDK framework for building production‑ready REST API clients.**

[![CI](https://github.com/saeedakbarzade1371-rgb/python-api-client-sdk/actions/workflows/ci.yml/badge.svg)](https://github.com/saeedakbarzade1371-rgb/python-api-client-sdk/actions)
[![Coverage](https://img.shields.io/endpoint?url=https://gist.githubusercontent.com/saeedakbarzade1371-rgb/8ae4ec4925b8c247466e81503e4b5822/raw/coverage.json)](https://github.com/saeedakbarzade1371-rgb/python-api-client-sdk)
[![Python](https://img.shields.io/badge/python-3.12+-blue)](https://python.org)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Linting: Ruff](https://img.shields.io/badge/linting-ruff-yellowgreen)](https://github.com/astral-sh/ruff)
[![Typing: mypy (strict)](https://img.shields.io/badge/typing-mypy-informational)](https://mypy-lang.org)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Async](https://img.shields.io/badge/async-httpx-%2300BFFF)](https://www.python-httpx.org)

</div>

---

## 📖 Table of Contents

- [Overview](#overview)
- [Why this project exists](#why-this-project-exists)
- [Features](#features)
- [Architecture](#architecture)
- [Getting Started](#getting-started)
- [Advanced Usage](#advanced-usage)
- [Quality & Engineering](#quality--engineering)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

Building robust API clients often leads to duplicated infrastructure code – authentication, retries, pagination, logging, error handling. **Python API Client SDK** provides a reusable, layered foundation that solves these concerns in a consistent, extensible way so you can focus on your business logic.

Whether you are integrating a single endpoint or building an entire SDK for a public API, this library gives you:

- **Pluggable authentication** (API key, Bearer, custom headers)
- **Transparent retry** with exponential backoff
- **Pagination** engines (page, offset, cursor) that iterate lazily
- **Middleware pipeline** for cross‑cutting concerns (logging, rate limiting, circuit breaker, cache)
- **Full async** support via `httpx`
- **Typed models** (Pydantic) for safe response parsing
- **Production‑focused** defaults: connection pooling, timeouts, TLS verification

```python
from api_client import ApiClient, BearerAuth

with ApiClient("https://api.example.com", auth=BearerAuth("token")) as client:
    users = client.get("/users", params={"page": 1})
```

---

## Why this project exists

This repository was created to demonstrate modern Python software engineering practices through a production‑oriented SDK architecture. Every design decision (layered architecture, middleware pipeline, immutable config, dependency injection) was made with long‑term maintainability and extensibility in mind. It is meant to be the backbone that any team or solo developer can use when they need to build a production‑grade REST API client.

> If you are a backend developer, an SDK author, or an automation engineer, this project shows how to build a client that is clean, testable, and ready for the real world – right out of the box.

---

## Features

| Category           | Description                                                                 | Sync | Async |
|--------------------|-----------------------------------------------------------------------------|------|-------|
| 🔌 Transport        | HTTP/1.1 connection pooling, TLS verification                              | ✅   | ✅    |
| 🔐 Authentication   | API Key, Bearer token, custom header – extend via `BaseAuth`                | ✅   | ✅    |
| 🔁 Retry            | Exponential backoff on `429`/`5xx` with configurable methods & codes        | ✅   | ✅    |
| 📄 Pagination       | Page, Offset, Cursor – iterate over all results lazily                     | ✅   | –   ¹ |
| ⏳ Rate Limiting    | Proactive throttling based on `X-RateLimit-*` headers                      | ✅   | ✅    |
| 🧱 Middleware       | Request/response pipeline – plug in auth, logging, circuit breaker …       | ✅   | –   ² |
| 🛡️ Circuit Breaker  | Stop calling failing endpoints after N consecutive errors                  | ✅   | –   ² |
| 💾 Cache             | In‑memory cache with TTL for GET requests (pluggable)                      | ✅   | –   ² |
| 🧠 Typed Models      | Pydantic `ApiResponse[T]` for type‑safe response handling                  | ✅   | ✅    |
| 📊 Structured Logging| JSON logs with request id, duration, status                                 | ✅   | ✅    |
| 🧪 Testing           | >90% coverage, unit & integration tests, CI gate on every PR               | ✅   | ✅    |

¹ Async pagination can be built manually on top of the async client.  
² Async middleware pipeline is on the roadmap; currently sync only.

---

## Architecture

The SDK is built around a **layered, composable design** that separates concerns cleanly.

### High‑level overview

```mermaid
graph TD
    A[ApiClient / AsyncApiClient] --> B[RequestManager]
    B --> C[Middleware Pipeline]
    C --> D[Transport (requests / httpx)]
    D --> E[Remote API]
    D --> F[Response Parser]
    F --> G[Typed Model (Pydantic)]
    style A fill:#f9f,stroke:#333
    style C fill:#bbf,stroke:#333
```

### Request lifecycle

Every request flows through a well‑defined pipeline:

```mermaid
sequenceDiagram
    participant Client
    participant Middleware
    participant Transport
    participant API

    Client->>Middleware: PreparedRequest
    Middleware->>Middleware: Auth (inject headers)
    Middleware->>Middleware: Rate Limiter (wait if needed)
    Middleware->>Middleware: Custom Middleware (e.g., cache)
    Middleware->>Transport: Final Request
    Transport->>API: HTTP call
    API-->>Transport: HTTP Response
    Transport->>Middleware: Response
    Middleware->>Middleware: Logging (record duration)
    Middleware->>Middleware: Rate Limiter (update counters)
    Middleware->>Client: Parsed Response / Model
```

### Middleware order (simplified)

```
Request
    │
    ▼
Authentication
    │
    ▼
Rate Limiter
    │
    ▼
Cache (before)
    │
    ▼
Transport
    │
    ▼
Cache (after)
    │
    ▼
Logging
    │
    ▼
Response
```

### Design principles

- **SOLID** – each class has a single responsibility; open for extension, closed for modification.
- **Dependency Injection** – clients receive everything they need via constructor; no global state.
- **Composition over Inheritance** – middleware, pagination, rate‑limiting are composed.
- **Immutable Config** – `ClientConfig` is a frozen dataclass with safe defaults.
- **Separation of Concerns** – validation, HTTP I/O, parsing, and business logic are in different layers.

### Project structure

```
.
├── api_client/               # Core library
│   ├── auth/                 # Authentication strategies
│   ├── http/                 # Transport, retry, middleware, response parsing
│   ├── plugins/              # Extensions: circuit breaker, cache
│   ├── client.py             # Sync client (ApiClient)
│   ├── async_client.py       # Async client (AsyncApiClient)
│   ├── config.py             # Immutable configuration
│   ├── exceptions.py         # Custom exception hierarchy
│   ├── logger.py             # Structured logging setup
│   ├── models.py             # Pydantic base models
│   ├── pagination.py         # Page, Offset, Cursor paginators
│   ├── rate_limit.py         # Rate‑limit handling with strategies
│   ├── validators.py         # Input validators
│   └── constants.py          # Enums and defaults
├── contrib/                  # Example typed endpoint wrappers
├── docs/                     # Detailed documentation
├── examples/                 # Runnable usage examples
├── tests/                    # Unit and integration tests
├── .github/workflows/        # CI/CD pipeline
├── pyproject.toml
└── README.md
```

---

## Getting Started

### Installation

**Basic installation** (sync only):
```bash
pip install python-api-client-sdk
```

**With async support** (requires `httpx`):
```bash
pip install python-api-client-sdk[async]
```

**For development**:
```bash
git clone https://github.com/saeedakbarzade1371-rgb/python-api-client-sdk.git
cd python-api-client-sdk
pip install -e ".[dev,async]"
```

### Quick Start

The recommended way to use the SDK in application code is through **typed endpoint wrappers** – they encapsulate the HTTP layer and expose a clean, discoverable API.

```python
from api_client import ApiClient, BearerAuth
from contrib.products import ProductsClient

client = ApiClient("https://api.example.com", auth=BearerAuth("token"))
products = ProductsClient(client)

for product in products.list(page=1):
    print(product["name"])
```

Generic HTTP methods are still available for one‑off or custom integrations:

```python
client.get("/users")
client.post("/data", json={"key": "value"})
```

### Configuration

```python
from api_client import ClientConfig

config = ClientConfig(
    base_url="https://api.example.com",
    timeout=15.0,
    max_retries=3,
)
client = ApiClient(config=config)
```

Or via environment variables (set `BASE_URL`, `TIMEOUT`, …):
```python
config = ClientConfig.from_env()
```

### Authentication

```python
# API key
from api_client.auth import ApiKeyAuth
client = ApiClient("...", auth=ApiKeyAuth("my-api-key"))

# Bearer token
from api_client.auth import BearerAuth
client = ApiClient("...", auth=BearerAuth("jwt-token"))

# Custom headers
from api_client.auth import CustomHeaderAuth
auth = CustomHeaderAuth({"X-Tenant-ID": "acme"})
client = ApiClient("...", auth=auth)
```

### Error handling

```python
from api_client.exceptions import *

try:
    client.get("/resource")
except AuthenticationError:  # 401
    ...
except RateLimitError as e:
    print(f"Retry after {e.retry_after}s")
except ApiError as e:        # catch‑all
    ...
```

### Logging

Enable structured logs (JSON) for observability:

```python
from api_client.logger import configure_default_logging
configure_default_logging(level="INFO", structured=True)
```

Sample log entry:
```json
{"timestamp":"2026-07-28T...","level":"INFO","logger":"http.request","message":"→ GET https://api.example.com/users  params={}","method":"GET","url":"https://api.example.com/users","status":200,"duration_ms":132}
```

---

## Advanced Usage

### Middleware pipeline

```python
from api_client.http.middleware import MiddlewarePipeline, AuthMiddleware, LoggingMiddleware
pipeline = MiddlewarePipeline()
pipeline.add(LoggingMiddleware())                     # structured request/response logs
pipeline.add(AuthMiddleware(ApiKeyAuth("key")))       # inject headers

client = ApiClient("https://api.example.com", middlewares=pipeline.middlewares)
```

### Retry policy

```python
config = ClientConfig(
    base_url="...",
    max_retries=5,
    backoff_factor=0.3,   # sleep = 0.3 * (2 ** (attempt-1))
)
```

Only idempotent methods are retried by default – you can override if needed.

### Pagination

```python
from api_client.pagination import PagePaginator

def fetch_page(page, page_size, **params):
    return client.get("/products", params={"page": page, "page_size": page_size, **params})

for product in PagePaginator(fetch_page, page_size=20):
    process(product)
```

### Async client

```python
import asyncio
from api_client.async_client import AsyncApiClient

async def main():
    async with AsyncApiClient("https://api.example.com") as client:
        data = await client.get("/data")
        print(data)

asyncio.run(main())
```

### Caching

```python
from api_client.plugins.cache import CacheMiddleware

cache = CacheMiddleware(max_size=200, ttl_seconds=60)
client = ApiClient("https://api.example.com", middlewares=[cache])
# Second identical GET returns cached response instantly.
```

### Circuit breaker

```python
from api_client.plugins.circuit_breaker import CircuitBreakerMiddleware, CircuitBreakerOpenError

breaker = CircuitBreakerMiddleware(failure_threshold=5, recovery_timeout=30)
client = ApiClient("https://unstable.api", middlewares=[breaker])

try:
    client.get("/data")
except CircuitBreakerOpenError:
    print("Service temporarily unavailable")
```

### Custom middleware / authentication

Implement `BaseMiddleware` or `BaseAuth` to plug in your own logic – see the [documentation](docs/) for extensive examples.

---

## Quality & Engineering

- **Coverage** >90% enforced by `pytest --cov-fail-under=90` and monitored via dynamic badge.
- **Static analysis**: black, ruff, mypy (strict) run on every push (see [CI workflow](.github/workflows/ci.yml)).
- **Packaging**: PEP 517/518 compliant, single `pyproject.toml`, wheel distribution.
- **Type safety**: full type hints throughout the codebase, strict MyPy, generic Pydantic models.
- **Performance**: persistent connections, lazy pagination, in‑memory caching.
- **Security**: enforced timeouts, TLS verification on by default, input validation, safe URL construction, circuit breaker prevents cascading failures.

---

## Roadmap

| Version | Planned features                                     |
|---------|------------------------------------------------------|
| 0.2.0   | Async middleware pipeline                            |
| 0.3.0   | Plugin system (compression, metrics, OAuth2)         |
| 0.4.0   | ETag / conditional request cache, Redis backend      |
| 0.5.0   | OpenAPI spec → typed endpoints generator             |
| 1.0.0   | Stable API, comprehensive documentation              |

---

## Contributing

Contributions are what make the open‑source community amazing. Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details on code style, testing, and the pull request process.

Quick setup for contributors:
```bash
git clone https://github.com/saeedakbarzade1371-rgb/python-api-client-sdk.git
cd python-api-client-sdk
pip install -e ".[dev,async]"
pre-commit install
ruff check . && black --check . && mypy api_client/ && pytest
```

---

## License

Distributed under the **MIT License**. See [LICENSE](LICENSE) for more information.

---

<div align="center">
  <sub>Designed as a reference implementation for building modern, maintainable Python REST API SDKs.</sub>
</div>
```