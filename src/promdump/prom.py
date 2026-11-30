import requests


def query_range(base_url, query, start, end, step):
    """Fetch a PromQL range query and return the list of series."""
    response = requests.get(
        f"{base_url}/api/v1/query_range",
        params={"query": query, "start": start, "end": end, "step": step},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["data"]["result"]
