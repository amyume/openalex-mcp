
from openalex_mcp.clients.openalex import OpenAlexClient


def main():
    """Verifica a comunicação com a API OpenAlex."""

    client = OpenAlexClient()

    try:
        result = client.search_works(
            query="public health",
            per_page=3
        )

        print("Total de publicações:", result["meta"]["count"])
        print()

        for article in result["results"]:
            print("Título:", article.get("title"))
            print("ID:", article.get("id"))
            print("DOI:", article.get("doi"))
            print("Ano:", article.get("publication_year"))
            print("-" * 50)

    except Exception as error:
        print(f"Erro ao consultar OpenAlex: {error}")

    finally:
        client._http.close()


if __name__ == "__main__":
    main()