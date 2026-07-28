"""Lazy pagination with PagePaginator."""

from api_client import ApiClient
from api_client.pagination import PagePaginator

client = ApiClient("https://api.example.com")


def fetch_page(page, page_size, **params):
    return client.get("/products", params={"page": page, "page_size": page_size, **params})


for product in PagePaginator(fetch_page, page_size=20):
    print(product["id"])
