"""
Tests for WS-Security signing of outgoing SOAP envelopes (FipSignature).

These run the real xmlsec signing code with the test certificate, then verify the
signature, so they also catch a broken xmlsec/lxml installation.
"""

import base64

import pytest
from lxml import etree
from zeep import ns
from zeep.exceptions import SignatureVerificationFailed

from pyfip.custom_signature import (
    FIP_AUTH_TOKEN_NS,
    FIP_AUTH_TOKEN_TAG,
    _make_verify_key,
    _verify_envelope_with_key,
)
from pyfip.fip_signature import FipSignature
from pyfip.fipwsclient import FipWebServiceClient

SOAP_ENV = "http://schemas.xmlsoap.org/soap/envelope/"
DS = "http://www.w3.org/2000/09/xmldsig#"


def make_envelope():
    return etree.fromstring(
        f'<soap:Envelope xmlns:soap="{SOAP_ENV}">'
        "<soap:Header/>"
        '<soap:Body><ping xmlns="urn:test"><text>hello</text></ping></soap:Body>'
        "</soap:Envelope>"
    )


def signed_envelope(make_service, auth_token="token-abc"):
    client = make_service(FipWebServiceClient, wsdl="x")
    signature = FipSignature(client.key_data, client.cert_data, client.ski, auth_token=auth_token)
    envelope, _ = signature.apply(make_envelope(), {})
    return envelope


def test_signature_adds_auth_token_timestamp_and_signature(make_service):
    envelope = signed_envelope(make_service)
    header = envelope.find(f"{{{SOAP_ENV}}}Header")

    # FIP expects the auth token as the first header element
    assert header[0].tag == f"{{{FIP_AUTH_TOKEN_NS}}}{FIP_AUTH_TOKEN_TAG}"
    assert header[0].text == "token-abc"

    security = header.find(f"{{{ns.WSSE}}}Security")
    assert security.find(f"{{{ns.WSU}}}Timestamp") is not None
    signature = security.find(f"{{{DS}}}Signature")
    assert signature is not None

    # body, timestamp and auth token are all signed
    references = signature.findall(f"{{{DS}}}SignedInfo/{{{DS}}}Reference")
    assert len(references) == 3


def test_signature_identifies_key_by_subject_key_identifier(make_service, test_cert):
    envelope = signed_envelope(make_service)

    key_id = envelope.find(f".//{{{ns.WSSE}}}KeyIdentifier")
    assert key_id is not None
    assert key_id.get("ValueType").endswith("#X509SubjectKeyIdentifier")
    assert base64.b64decode(key_id.text) == test_cert.ski


def test_signature_verifies_with_certificate(make_service, test_cert):
    envelope = signed_envelope(make_service)

    # raises SignatureVerificationFailed if the signature is invalid
    _verify_envelope_with_key(envelope, _make_verify_key(test_cert.cert_pem))


def test_tampered_envelope_fails_verification(make_service, test_cert):
    envelope = signed_envelope(make_service)
    envelope.find(".//{urn:test}text").text = "tampered"

    with pytest.raises(SignatureVerificationFailed):
        _verify_envelope_with_key(envelope, _make_verify_key(test_cert.cert_pem))


def test_signature_constructors_assign_arguments_to_the_right_attributes(tmp_path, test_cert):
    # Regression: adding ski to the shared MemorySignature base shifted zeep's Signature
    # arguments (its password landed in ski).  ski now belongs to FipMemorySignature only.
    from pyfip.custom_signature import FipMemorySignature, Signature

    key_file, cert_file = tmp_path / "key.pem", tmp_path / "cert.pem"
    key_file.write_bytes(b"key")
    cert_file.write_bytes(b"cert")
    sig = Signature(str(key_file), str(cert_file), "PW", "SIG", "DIG")
    assert (sig.password, sig.signature_method, sig.digest_method) == ("PW", "SIG", "DIG")
    assert not hasattr(sig, "ski")

    fip = FipMemorySignature(b"key", b"cert", test_cert.ski, "PW")
    assert (fip.ski, fip.password) == (test_cert.ski, "PW")


def test_timestamp_is_valid_for_30_seconds_in_utc(make_service):
    from datetime import datetime

    envelope = signed_envelope(make_service)
    timestamp = envelope.find(f".//{{{ns.WSU}}}Timestamp")
    created = timestamp.find(f"{{{ns.WSU}}}Created").text
    expires = timestamp.find(f"{{{ns.WSU}}}Expires").text

    assert created.endswith("Z") and "." not in created  # second precision, UTC
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    assert (datetime.strptime(expires, fmt) - datetime.strptime(created, fmt)).total_seconds() == 30
