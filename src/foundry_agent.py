"""Client for the published Foundry LearningCopilot agent.

Calls the agent's Responses protocol endpoint. The agent itself performs
policy retrieval (Foundry IQ) and invokes the LearningComplianceTool OpenAPI
tool server-side, so there is deliberately no local tool-calling loop here:
one request in, one final answer out.

Authentication uses DefaultAzureCredential via a bearer token provider. No
credential, token, tenant id or key is ever stored in this module.
"""

import os

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

ENDPOINT_ENV = "FOUNDRY_AGENT_ENDPOINT"
API_VERSION_ENV = "FOUNDRY_API_VERSION"
CREDENTIAL_SCOPE = "https://ai.azure.com/.default"
DEFAULT_API_VERSION = "2025-11-15-preview"


def _require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(
            f"Missing required environment variable '{name}'. "
            "See .env.example for the variables this client needs."
        )
    return value


def _base_url(endpoint: str) -> str:
    """Return the SDK base URL for a Responses protocol endpoint.

    The OpenAI SDK appends the operation path ('/responses') itself, so the
    trailing segment is stripped if present. Written as a suffix strip rather
    than a hardcoded URL shape so that both the '/agents/<name>/endpoint/...'
    and '/applications/<name>/...' endpoint forms work unchanged.
    """
    return endpoint.strip().rstrip("/").removesuffix("/responses")


def build_client(endpoint: str | None = None) -> OpenAI:
    """Build an OpenAI client bound to the published agent's endpoint."""
    endpoint = endpoint or _require_env(ENDPOINT_ENV)
    return OpenAI(
        api_key=get_bearer_token_provider(DefaultAzureCredential(), CREDENTIAL_SCOPE),
        base_url=_base_url(endpoint),
        default_query={
            "api-version": os.environ.get(API_VERSION_ENV, DEFAULT_API_VERSION)
        },
    )


def ask(message: str, client: OpenAI | None = None) -> str:
    """Send one message to the published agent and return its final text.

    `client` is injectable so callers (and tests) can supply their own; when
    omitted a client is built from the environment.
    """
    client = client or build_client()
    return client.responses.create(input=message).output_text
