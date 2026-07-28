"""Abstract base class for all authentication strategies."""

from __future__ import annotations

from abc import ABC, abstractmethod

import requests


class BaseAuth(ABC):
    """Contract every authentication strategy must implement.

    Subclasses mutate the PreparedRequest in-place by adding whatever
    headers or query parameters the strategy requires.
    """

    @abstractmethod
    def apply(self, request: requests.PreparedRequest) -> requests.PreparedRequest:
        """Attach authentication credentials to a prepared request.

        Args:
            request: The outgoing prepared request.

        Returns:
            The same request object, mutated in-place.
        """
        ...

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}()"
