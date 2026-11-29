import httpx
import pytest
import respx

from relevan import AsyncClient, Client, __version__

BASE_URL = "https://api.dev.relevan.dev"
ORGS_URL = f"{BASE_URL}/v1/organizations"


@respx.mock
def test_client_sends_its_own_user_agent_by_default() -> None:
    route = respx.get(ORGS_URL).mock(return_value=httpx.Response(200, json=[]))
    client = Client(api_key="relevan_test", base_url=BASE_URL)

    client.organizations.list()

    assert route.calls.last.request.headers["User-Agent"] == f"relevan-python/{__version__}"


@respx.mock
def test_client_sends_the_user_agent_that_the_caller_passes() -> None:
    route = respx.get(ORGS_URL).mock(return_value=httpx.Response(200, json=[]))
    client = Client(api_key="relevan_test", base_url=BASE_URL, user_agent="my-app/1.0")

    client.organizations.list()

    assert route.calls.last.request.headers["User-Agent"] == "my-app/1.0"


@respx.mock
@pytest.mark.asyncio
async def test_async_client_sends_the_user_agent_header() -> None:
    route = respx.get(ORGS_URL).mock(return_value=httpx.Response(200, json=[]))
    default = AsyncClient(api_key="relevan_test", base_url=BASE_URL)
    custom = AsyncClient(api_key="relevan_test", base_url=BASE_URL, user_agent="my-app/1.0")

    await default.organizations.list()
    await custom.organizations.list()

    sent = [call.request.headers["User-Agent"] for call in route.calls]
    assert sent == [f"relevan-python/{__version__}", "my-app/1.0"]
