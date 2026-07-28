
---

## `docs/authentication.md`

```markdown
# Authentication

The SDK supports multiple authentication strategies out of the box, and you can easily add custom ones.

## Built‑in Strategies

### API Key

```python
from api_client.auth import ApiKeyAuth
auth = ApiKeyAuth("my-api-key")  # Uses X-Api-Key header by default
auth = ApiKeyAuth("key", header_name="X-Custom-Key")