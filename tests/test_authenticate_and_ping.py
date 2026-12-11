"""Tests for the Authentication and Ping service clients."""

from pyfip.authenticate_service import AuthenticateService
from pyfip.ping_service import PingRequest, PingService


def test_authenticate_sends_credentials_in_fip_format(make_service):
    auth = make_service(AuthenticateService)
    auth.client.responses["authenticate"] = "new-token"

    token, error = auth.authenticate(username="user", password="pw", org_id="1", company_guid="guid-1")

    assert (token, error) == ("new-token", None)
    call = auth.client.calls[0]
    assert call.operation == "authenticate"
    assert call.kwargs == {
        "companyGUID": "guid-1",
        "parameter": [
            {"name": "username", "value": "user"},
            {"name": "password", "value": "pw"},
            {"name": "orgId", "value": "1"},
        ],
    }


def test_authenticate_failure_returns_error(make_service):
    auth = make_service(AuthenticateService)
    auth.client.responses["authenticate"] = RuntimeError("invalid credentials")

    token, error = auth.authenticate(username="user", password="bad", org_id="1", company_guid="guid-1")

    assert token is None
    assert "invalid credentials" in str(error)


def test_ping_sends_text_and_returns_response(make_service):
    ping = make_service(PingService, auth_token="token")
    ping.client.responses["ping"] = "Hello, FIP"

    response, error = ping.send_ping(PingRequest(text="Hello, FIP"))

    assert (response, error) == ("Hello, FIP", None)
    assert ping.client.calls[0].kwargs == {"text": "Hello, FIP"}


def test_ping_rejects_wrong_request_type(make_service):
    ping = make_service(PingService)

    response, error = ping.send_ping({"text": "not a PingRequest"})

    assert response is None
    assert "Invalid request type" in error
    assert ping.client.calls == []
