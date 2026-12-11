"""
Shared fixtures for the pyfip test suite.

No test talks to a real FIP server. Two pieces make that possible:

* ``test_cert``: a throwaway self-signed certificate and key, packaged as a
  password-protected .pfx file, so the real client constructor can load it.
* ``FakeSoapClient``: a stand-in for ``zeep.Client``. Service clients call it
  exactly as they would call zeep; it records each SOAP operation call and
  returns a canned response (or raises a canned exception).

Typical use in a test::

    def test_something(make_service):
        svc = make_service(PingService)
        svc.client.responses["ping"] = "pong"
        response, error = svc.send_ping(PingRequest("hi"))
        assert svc.client.calls[0].operation == "ping"
"""

import datetime
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.x509.oid import NameOID

import pyfip.fipwsclient


def _build_test_cert(path, include_ski=True):
    """Create a self-signed RSA certificate and key, saved as a password-protected .pfx at ``path``."""
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "pyfip test")])
    now = datetime.datetime.now(datetime.timezone.utc)
    builder = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=1))
        .not_valid_after(now + datetime.timedelta(days=1))
    )
    if include_ski:
        builder = builder.add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False)
    cert = builder.sign(key, hashes.SHA256())

    password = "test-pfx-password"
    path.write_bytes(pkcs12.serialize_key_and_certificates(
        b"pyfip test", key, cert, None,
        serialization.BestAvailableEncryption(password.encode()),
    ))

    return SimpleNamespace(
        path=str(path),
        password=password,
        key=key,
        cert=cert,
        cert_pem=cert.public_bytes(serialization.Encoding.PEM),
        ski=cert.extensions.get_extension_for_class(x509.SubjectKeyIdentifier).value.digest if include_ski else None,
    )


@pytest.fixture(scope="session")
def test_cert(tmp_path_factory):
    """Self-signed certificate with a Subject Key Identifier, as FIP requires."""
    return _build_test_cert(tmp_path_factory.mktemp("certs") / "test.pfx")


@pytest.fixture(scope="session")
def cert_without_ski(tmp_path_factory):
    """Self-signed certificate with no Subject Key Identifier extension (not usable with FIP)."""
    return _build_test_cert(tmp_path_factory.mktemp("certs") / "no_ski.pfx", include_ski=False)


class FakeSoapClient:
    """
    Stand-in for zeep.Client.

    * ``responses``: map of SOAP operation name -> value to return. If the value is an
      Exception instance it is raised instead, imitating a SOAP fault or network error.
      Operations with no entry return None.
    * ``calls``: list of recorded calls, each with ``operation``, ``args`` and ``kwargs``.
    """

    def __init__(self, wsdl=None, settings=None, transport=None, wsse=None, plugins=None):
        self.wsdl_url = wsdl
        self.wsse = wsse
        self.responses = {}
        self.calls = []
        self.service = _FakeOperations(self)

    def type_factory(self, namespace):
        return MagicMock(name=f"type_factory({namespace})")


class _FakeOperations:
    """Supports zeep's ``client.service[operation](...)`` call style."""

    def __init__(self, client):
        self._client = client

    def __getitem__(self, operation):
        def call(*args, **kwargs):
            self._client.calls.append(SimpleNamespace(operation=operation, args=args, kwargs=kwargs))
            result = self._client.responses.get(operation)
            if isinstance(result, Exception):
                raise result
            return result
        return call


@pytest.fixture
def make_service(monkeypatch, test_cert):
    """
    Factory fixture: ``make_service(ServiceClass, **kwargs)`` builds a real service client
    (real certificate loading, real FipSignature) backed by a FakeSoapClient.
    The fake is available as ``service.client``.
    """
    monkeypatch.setattr(pyfip.fipwsclient, "Client", FakeSoapClient)
    # avoid creating zeep's on-disk WSDL cache during tests
    monkeypatch.setattr(pyfip.fipwsclient, "SqliteCache", lambda *a, **kw: None)

    def make(service_class, **kwargs):
        return service_class(pfx_file=test_cert.path, pfx_pswd=test_cert.password, **kwargs)

    return make
