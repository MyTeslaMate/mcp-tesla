"""TESLAMATE_API_ENDPOINT points the TeslaMate tools at a TeslaMateApi without headers."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from starlette.requests import Request

from tesla_mcp.auth_context import extract_bearer_token, teslamate_auth_kwargs


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    monkeypatch.delenv("TESLAMATE_API_ENDPOINT", raising=False)
    monkeypatch.delenv("TESLAMATE_API_TOKEN", raising=False)


def _ctx(headers=None):
    scope = {
        "type": "http",
        "method": "POST",
        "path": "/mcp",
        "headers": [(k.lower().encode(), v.encode()) for k, v in (headers or {}).items()],
    }
    return SimpleNamespace(request_context=SimpleNamespace(request=Request(scope)))


def test_headers_by_default():
    ctx = _ctx({"Authorization": "Bearer tok", "x-teslamate-endpoint": "https://tm.example"})
    assert teslamate_auth_kwargs(ctx) == {"bearer_token": "tok", "endpoint": "https://tm.example", "auth_type": "bearer"}


def test_server_endpoint_wins_and_fleet_token_stays_out(monkeypatch):
    monkeypatch.setenv("TESLAMATE_API_ENDPOINT", "http://teslamateapi:8080")
    ctx = _ctx({"Authorization": "Bearer fleet-token", "x-teslamate-endpoint": "https://elsewhere.example",
                "x-teslamate-auth-type": "basic"})
    assert teslamate_auth_kwargs(ctx) == {"bearer_token": "", "endpoint": "http://teslamateapi:8080", "auth_type": "bearer"}
    assert extract_bearer_token(ctx) == "fleet-token"  # Fleet API calls still use the header


def test_server_teslamate_token(monkeypatch):
    monkeypatch.setenv("TESLAMATE_API_ENDPOINT", "http://teslamateapi:8080")
    monkeypatch.setenv("TESLAMATE_API_TOKEN", "tm-token")
    assert teslamate_auth_kwargs(_ctx())["bearer_token"] == "tm-token"
