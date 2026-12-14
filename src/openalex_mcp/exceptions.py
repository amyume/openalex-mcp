

class OpenAlexError(Exception):
    """Exceção base para erros específicos do OpenAlex."""


class OpenAlexRateLimitError(OpenAlexError):
    """Indica que o limite de requisições foi excedido."""


class OpenAlexServerError(OpenAlexError):
    """Indica uma falha no servidor do OpenAlex."""

class OpenAlexTimeoutError(OpenAlexError):
    """Indica que uma requisição ao OpenAlex excedeu o tempo limite."""

class OpenAlexConnectionError(OpenAlexError):
    """Indica uma falha de conexão com o OpenAlex."""