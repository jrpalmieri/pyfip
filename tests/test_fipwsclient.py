"""Tests for the FipWebServiceClient base class (certificate loading and service_call)."""

import pytest

from pyfip.fip_signature import FipSignature
from pyfip.fipwsclient import FipWebServiceClient


def test_constructor_loads_key_and_certificate(make_service, test_cert):
    client = make_service(FipWebServiceClient, wsdl="https://example.com/Test?wsdl")

    assert client.key_data.startswith(b"-----BEGIN PRIVATE KEY-----")
    assert client.cert_data.startswith(b"-----BEGIN CERTIFICATE-----")
    assert client.ski == test_cert.ski
    assert client.client.wsdl_url == "https://example.com/Test?wsdl"


def test_constructor_rejects_wrong_pfx_password(make_service, test_cert):
    with pytest.raises(ValueError):
        FipWebServiceClient(wsdl="x", pfx_file=test_cert.path, pfx_pswd="wrong-password")


def test_certificate_without_ski_is_rejected_with_clear_error(make_service, cert_without_ski):
    with pytest.raises(ValueError, match="no Subject Key Identifier"):
        FipWebServiceClient(wsdl="x", pfx_file=cert_without_ski.path, pfx_pswd=cert_without_ski.password)


def test_auth_token_is_passed_to_signature(make_service):
    client = make_service(FipWebServiceClient, wsdl="x", auth_token="token-1")
    assert isinstance(client.client.wsse, FipSignature)
    assert client.client.wsse.auth_token == "token-1"

    client.set_auth_token("token-2")
    assert client.auth_token == "token-2"
    assert client.client.wsse.auth_token == "token-2"


def test_service_call_passes_dict_request_as_keyword_arguments(make_service):
    client = make_service(FipWebServiceClient, wsdl="x")
    client.client.responses["someOperation"] = "ok"

    response, error = client.service_call("someOperation", {"a": 1, "b": 2})

    assert (response, error) == ("ok", None)
    call = client.client.calls[0]
    assert call.operation == "someOperation"
    assert call.kwargs == {"a": 1, "b": 2}
    assert call.args == ()


def test_service_call_passes_other_requests_positionally(make_service):
    client = make_service(FipWebServiceClient, wsdl="x")

    client.service_call("someOperation", "FIPID:42")

    assert client.client.calls[0].args == ("FIPID:42",)


def test_service_call_returns_exceptions_as_errors(make_service):
    client = make_service(FipWebServiceClient, wsdl="x")
    fault = RuntimeError("SOAP fault")
    client.client.responses["someOperation"] = fault

    response, error = client.service_call("someOperation", {})

    assert response is None
    assert error is fault
