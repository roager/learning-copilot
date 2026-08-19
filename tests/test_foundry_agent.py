"""Mocked tests for the published-agent client.

No test in this file performs a real Azure or network call: every test either
injects a fake client or patches the credential factories, so
DefaultAzureCredential is never constructed and no socket is opened.
"""

from unittest.mock import MagicMock, patch

import httpx
import pytest

from src import foundry_agent
from src.foundry_agent import CREDENTIAL_SCOPE, _base_url, ask, build_client

ENDPOINT = (
    "https://foundry-fundamentos-roager.services.ai.azure.com/api/projects/"
    "foundry-fundamentos-roager/agents/LearningCopilot/endpoint/protocols/openai/responses"
)
BASE = ENDPOINT.removesuffix("/responses")


@pytest.fixture(autouse=True)
def _block_network(monkeypatch):
    """Fail loudly if any test in this module attempts real HTTP."""

    def _forbidden(*args, **kwargs):
        raise AssertionError("test attempted a real network call")

    monkeypatch.setattr(httpx.Client, "send", _forbidden)


def _fake_client(answer: str = "ok") -> MagicMock:
    client = MagicMock()
    client.responses.create.return_value = MagicMock(output_text=answer)
    return client


def test_base_url_strips_responses_suffix():
    assert _base_url(ENDPOINT) == BASE


def test_base_url_is_idempotent_and_tolerates_trailing_slash():
    assert _base_url(BASE) == BASE
    assert _base_url(ENDPOINT + "/") == BASE
    assert _base_url("  " + ENDPOINT + "  ") == BASE


def test_ask_returns_output_text_from_injected_client():
    client = _fake_client("Compliance is at 77.5%.")

    assert ask("hello", client=client) == "Compliance is at 77.5%."


def test_ask_makes_exactly_one_call_with_no_local_tool_loop():
    """Guards against a local function-calling loop being reintroduced."""
    client = _fake_client()

    ask("Analyze Information Security training compliance.", client=client)

    client.responses.create.assert_called_once_with(
        input="Analyze Information Security training compliance."
    )
    assert "tools" not in client.responses.create.call_args.kwargs


def test_build_client_requires_endpoint_env(monkeypatch):
    monkeypatch.delenv(foundry_agent.ENDPOINT_ENV, raising=False)

    with pytest.raises(RuntimeError, match=foundry_agent.ENDPOINT_ENV):
        build_client()


def test_build_client_uses_bearer_token_provider_and_correct_scope(monkeypatch):
    monkeypatch.setenv(foundry_agent.ENDPOINT_ENV, ENDPOINT)
    monkeypatch.delenv(foundry_agent.API_VERSION_ENV, raising=False)

    tokens = iter(["token-1", "token-2"])

    with (
        patch.object(foundry_agent, "DefaultAzureCredential") as credential,
        patch.object(
            foundry_agent,
            "get_bearer_token_provider",
            return_value=lambda: next(tokens),
        ) as provider,
    ):
        client = build_client()

    provider.assert_called_once_with(credential.return_value, CREDENTIAL_SCOPE)
    assert CREDENTIAL_SCOPE == "https://ai.azure.com/.default"
    assert str(client.base_url).rstrip("/") == BASE
    assert not str(client.base_url).endswith("/responses")
    assert client._custom_query == {"api-version": foundry_agent.DEFAULT_API_VERSION}

    # No token is held at construction time; the SDK resolves the provider per
    # request, so credentials refresh rather than being pinned to one value.
    assert client.auth_headers == {}
    client._refresh_api_key()
    assert client.auth_headers == {"Authorization": "Bearer token-1"}
    client._refresh_api_key()
    assert client.auth_headers == {"Authorization": "Bearer token-2"}


def test_build_client_accepts_explicit_endpoint_and_api_version_override(monkeypatch):
    monkeypatch.delenv(foundry_agent.ENDPOINT_ENV, raising=False)
    monkeypatch.setenv(foundry_agent.API_VERSION_ENV, "2099-01-01")

    with (
        patch.object(foundry_agent, "DefaultAzureCredential"),
        patch.object(
            foundry_agent, "get_bearer_token_provider", return_value=lambda: "token"
        ),
    ):
        client = build_client(endpoint=ENDPOINT)

    assert str(client.base_url).rstrip("/") == BASE
    assert client._custom_query == {"api-version": "2099-01-01"}
