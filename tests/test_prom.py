import requests

from promdump.prom import query_range


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {"status": "success", "data": {"result": [{"metric": {}, "values": []}]}}


def test_query_range_returns_result(monkeypatch):
    def fake_get(url, params, timeout):
        return FakeResponse()

    monkeypatch.setattr(requests, "get", fake_get)

    result = query_range("http://prom", "up", "start", "end", "60s")

    assert result == [{"metric": {}, "values": []}]
