# Architecture

## Layered Design

The SDK is organized into distinct layers, each with a single responsibility:

- **Client Layer** (`ApiClient`, `AsyncApiClient`): Public entry point; wires together configuration, session, and endpoints.
- **Request Manager**: Builds and dispatches HTTP requests through the middleware pipeline.
- **Middleware Pipeline**: A chain of configurable processors that run before and after each request.
- **Transport**: Handles actual HTTP communication (`requests.Session` or `httpx.AsyncClient`).
- **Response Parser**: Converts raw HTTP responses into Python objects, mapping HTTP errors to typed exceptions.

## Middleware Pipeline

```mermaid
sequenceDiagram
    participant RM as RequestManager
    participant MW as Middleware Pipeline
    participant T as Transport

    RM->>MW: process_request(prepared)
    MW->>MW: AuthMiddleware
    MW->>MW: RateLimitMiddleware
    MW->>MW: Custom Middleware (e.g., Cache)
    MW-->>RM: modified request
    RM->>T: send()
    T-->>RM: response
    RM->>MW: process_response(response)
    MW->>MW: LoggingMiddleware
    MW->>MW: RateLimitMiddleware
    MW-->>RM: final response