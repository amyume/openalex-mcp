
from openalex_mcp.services.works import WorksService


def test_normalize_work():
    work = {
        "id": "https://openalex.org/W1508967748",
        "title": "GIS and Public Health",
        "publication_year": 2002,
        "doi": None
    }

    result = WorksService.normalize_work(work)

    assert result["id"] == "W1508967748"
    assert result["title"] == "GIS and Public Health"
    assert result["publication_year"] == 2002
    assert result["doi"] is None

from unittest.mock import Mock


def test_search_works_returns_normalized_results():
    # Simula o cliente da API OpenAlex.
    mock_client = Mock()

    mock_client.search_works.return_value = {
        "meta": {
            "count": 1
        },
        "results": [
            {
                "id": "https://openalex.org/W123456",
                "title": "Public Health Research",
                "publication_year": 2025,
                "doi": None
            }
        ]
    }

    service = WorksService(client=mock_client)

    result = service.search_works(
        query="public health",
        per_page=10
    )

    assert result["total_results"] == 1
    assert len(result["articles"]) == 1

    article = result["articles"][0]

    assert article["id"] == "W123456"
    assert article["title"] == "Public Health Research"
    assert article["publication_year"] == 2025
    assert article["doi"] is None

    mock_client.search_works.assert_called_once_with(
        query="public health",
        per_page=10
    )


def test_get_work_returns_normalized_result():
    mock_client = Mock()

    mock_client.get_work.return_value = {
        "id": "https://openalex.org/W123456",
        "title": "Public Health Research",
        "publication_year": 2025,
        "doi": "https://doi.org/10.1234/example"
    }

    service = WorksService(client=mock_client)

    result = service.get_work(work_id="W123456")

    assert result["id"] == "W123456"
    assert result["title"] == "Public Health Research"
    assert result["publication_year"] == 2025
    assert result["doi"] == "https://doi.org/10.1234/example"

    mock_client.get_work.assert_called_once_with(
        work_id="W123456"
    )
