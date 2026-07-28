from api_client.utils import build_url, remove_none_values


class TestRemoveNoneValues:
    def test_removes_none(self):
        assert remove_none_values({"a": 1, "b": None, "c": 3}) == {"a": 1, "c": 3}

    def test_empty_dict(self):
        assert remove_none_values({}) == {}

    def test_all_none(self):
        assert remove_none_values({"x": None}) == {}


class TestBuildUrl:
    def test_basic(self):
        assert (
            build_url("https://api.example.com", "products") == "https://api.example.com/products"
        )

    def test_multiple_segments(self):
        assert (
            build_url("https://api.example.com/", "products", 42)
            == "https://api.example.com/products/42"
        )

    def test_strip_slashes(self):
        assert build_url("https://api.example.com/", "/users/") == "https://api.example.com/users"
