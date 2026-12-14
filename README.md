# OpenAlex MCP

An MCP server that provides access to scientific publications through the [OpenAlex API](https://openalex.org/).

The server exposes tools for searching and retrieving scholarly works, returning normalized publication data through the Model Context Protocol (MCP).

## Features

- Search scientific publications by query.
- Retrieve a publication by its OpenAlex identifier.
- Normalize publication metadata.
- Validate request parameters.
- Handle HTTP errors, connection failures, timeouts, and rate limits.
- Communicate through the MCP `stdio` transport.

## Available Tools

| Tool | Parameters | Description |
|---|---|---|
| `search_works` | `query`, `per_page` (default: `10`) | Searches for scientific publications. |
| `get_work` | `work_id` | Retrieves a publication by its OpenAlex identifier. |

`search_works` accepts between 1 and 200 results per page.

### Response Structure

Publication data is normalized into the following fields:

```json
{
  "id": "W123456",
  "title": "Example publication",
  "publication_year": 2025,
  "doi": "https://doi.org/10.xxxx/example"
}
```

The `search_works` tool returns the total number of matching results and a list of normalized publications:

```json
{
  "total_results": 100,
  "articles": []
}
```

## Architecture

The project follows a layered structure:

```text
src/
└── openalex_mcp/
    ├── clients/
    │   └── openalex.py
    ├── services/
    │   └── works.py
    ├── tools/
    │   └── search.py
    ├── exceptions.py
    └── server.py
tests/
```

- **Clients:** Handles HTTP communication with the OpenAlex API.
- **Services:** Processes and normalizes publication data.
- **Tools:** Registers the MCP tools exposed to compatible clients.
- **Server:** Initializes the MCP server using `stdio` transport.

## Requirements

- Python 3.11 or higher.
- Access to the internet to communicate with the OpenAlex API.

## Installation

Clone the repository:

```bash
git clone https://github.com/amyume/openalex-mcp.git
cd openalex-mcp
```

Create and activate a virtual environment.

**Windows:**

```cmd
python -m venv .venv
.venv\Scripts\activate
```

**Linux/macOS:**

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the project:

```bash
pip install -e .
```

## Running the Server

Start the MCP server with:

```bash
python -m openalex_mcp.server
```

The server communicates through standard input/output (`stdio`) and can be connected to MCP-compatible clients.

## Running Tests

Install the development dependencies:

```bash
pip install -e ".[dev]"
```

Run the test suite:

```bash
pytest -v
```

## Technologies

- Python
- Model Context Protocol (MCP)
- HTTPX
- Pytest

## Data Source

Publication metadata is retrieved from the [OpenAlex API](https://docs.openalex.org/).