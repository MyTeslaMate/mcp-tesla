"""request_user() must not raise when no AuthenticationMiddleware is installed.

FastMCP adds Starlette's AuthenticationMiddleware only when an auth provider
is configured. In manual-token mode (no TESLA_OAUTH_CLIENT_ID) ``request.user``
raises AssertionError, which emptied tools/list and failed every tool call.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from starlette.requests import Request

from tesla_mcp.auth_context import extract_bearer_token, request_user


def _request(headers=None, **scope_extra):
    scope = {
        "type": "http",
        "method": "POST",
        "path": "/mcp",
        "headers": [(k.lower().encode(), v.encode()) for k, v in (headers or {}).items()],
        **scope_extra,
    }
    return Request(scope)


def _ctx(request):
    return SimpleNamespace(request_context=SimpleNamespace(request=request))


def test_request_user_without_auth_middleware():
    request = _request()
    with pytest.raises(AssertionError):
        _ = request.user  # what the old getattr/hasattr guards tripped over
    assert request_user(request) is None


def test_request_user_with_auth_middleware():
    user = object()
    assert request_user(_request(user=user)) is user


def test_request_user_without_http_request():
    assert request_user(None) is None


def test_manual_token_mode_reads_authorization_header():
    ctx = _ctx(_request({"Authorization": "Bearer abc123"}))
    assert extract_bearer_token(ctx) == "abc123"


def test_oauth_mode_prefers_mtm_token_claim():
    user = SimpleNamespace(access_token=SimpleNamespace(claims={"mtm_token": "from-claims"}))
    ctx = _ctx(_request({"Authorization": "Bearer from-header"}, user=user))
    assert extract_bearer_token(ctx) == "from-claims"
