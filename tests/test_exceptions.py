

from openalex_mcp.exceptions import (
    OpenAlexError,
    OpenAlexRateLimitError,
    OpenAlexServerError,
)


def test_openalex_exceptions_inherit_from_base():
    """Verifica a hierarquia das exceções do OpenAlex."""

    assert issubclass(OpenAlexRateLimitError, OpenAlexError)
    assert issubclass(OpenAlexServerError, OpenAlexError)
