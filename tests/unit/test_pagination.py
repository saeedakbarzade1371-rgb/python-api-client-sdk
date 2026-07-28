from __future__ import annotations

from unittest.mock import MagicMock

from api_client.pagination import CursorPaginator, OffsetPaginator, PagePaginator


class TestPagePaginator:
    def test_iterates_all_pages(self) -> None:
        mock = MagicMock(
            side_effect=[
                {"items": [1, 2], "total": 5},
                {"items": [3, 4], "total": 5},
                {"items": [5], "total": 5},
            ]
        )
        paginator = PagePaginator(mock, page_size=2)
        result = list(paginator)
        assert result == [1, 2, 3, 4, 5]
        assert mock.call_count == 3

    def test_stops_when_no_total_and_partial_page(self) -> None:
        mock = MagicMock(
            side_effect=[
                {"items": [1, 2]},
                {"items": [3]},
            ]
        )
        paginator = PagePaginator(mock, page_size=2)
        result = list(paginator)
        assert result == [1, 2, 3]

    def test_stops_on_empty_page(self) -> None:
        mock = MagicMock(return_value={"items": [], "total": 0})
        paginator = PagePaginator(mock, page_size=2)
        result = list(paginator)
        assert result == []


class TestOffsetPaginator:
    def test_pagination(self) -> None:
        mock = MagicMock(
            side_effect=[
                {"items": [1, 2], "total": 3},
                {"items": [3], "total": 3},
            ]
        )
        paginator = OffsetPaginator(mock, limit=2)
        result = list(paginator)
        assert result == [1, 2, 3]
        # Check offset progression
        calls = mock.call_args_list
        assert calls[0][1]["offset"] == 0
        assert calls[1][1]["offset"] == 2


class TestCursorPaginator:
    def test_cursor_pagination(self) -> None:
        mock = MagicMock(
            side_effect=[
                {"items": [1, 2], "next_cursor": "abc"},
                {"items": [3], "next_cursor": None},
            ]
        )
        paginator = CursorPaginator(mock, limit=2)
        result = list(paginator)
        assert result == [1, 2, 3]
        assert mock.call_args_list[1][1]["cursor"] == "abc"
