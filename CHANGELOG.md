# Changelog

All notable changes are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html)

## [Unreleased]

## [0.1.0] - 2026-07-27

### Added
- Layered project architecture (constants → exceptions → config → auth → http → client).
- `ClientConfig` — frozen dataclass with env-var support via `from_env()`.
- Authentication layer: `ApiKeyAuth`, `BearerAuth`, `CustomHeaderAuth` (all swappable via `BaseAuth`).
- `SessionManager` — persistent connection pool, retry adapter, default headers.
- `RequestManager` — single HTTP I/O point with structured logging and timing.
- `ResponseParser` — JSON/text/empty handling with typed exception mapping.
- Retry strategy: exponential back-off on 429/5xx via `urllib3`.
- Custom exception hierarchy rooted at `ApiError`.
- Endpoint resources: `ProductsEndpoint`, `UsersEndpoint`, `OrdersEndpoint`.
- Full type hints — mypy strict-mode compatible.
- Unit + integration test suite with ≥90% coverage gate.
- GitHub Actions CI: lint → type-check → test.
- `pip install -e .` ready via `pyproject.toml` (hatchling backend).