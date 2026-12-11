"""Functions for WS-Security (WSSE) signature creation and verification.
For use with FoundationIP (FIP) Web Services.

Modified from the original Zeep implementation (signature.py) to work with FIP Web Services.

Heavily based on test examples in https://github.com/mehcode/python-xmlsec as
well as the xmlsec documentation at https://www.aleksey.com/xmlsec/.

Changes from zeep for FIP Web Services
--------------------------------------
Based on zeep 4.x ``zeep/wsse/signature.py``.  Everything else in this module is
zeep's code, kept so the module stays close to upstream.

New (FIP-specific):

* ``FipMemorySignature``: the signer pyfip uses.  Identifies the signing certificate
  by its Subject Key Identifier (SKI) and skips verification of FIP's responses.
* ``_sign_envelope_with_key_fip()``: builds the key reference FIP expects,
  ``ds:KeyInfo/wsse:SecurityTokenReference/wsse:KeyIdentifier`` (ValueType
  ``#X509SubjectKeyIdentifier``, base64 SKI), in place of the certificate's X509 data.
  The SecurityTokenReference is given a wsu:Id.
* ``FIP_AUTH_TOKEN_NS`` / ``FIP_AUTH_TOKEN_TAG``: the FIP authentication token header
  element (``authenticationtoken`` in ``http://cpaglobal.com/webservices/authentication/header``).

Changed in ``_signature_prepare()``.  This is shared, so these also apply to zeep's
``MemorySignature``, ``Signature`` and ``BinarySignature`` classes in this module:

* If the SOAP header holds the FIP auth token element, it is moved to the top of the
  header and signed, along with the Body and the wsu:Timestamp.
* ``ds:Signature`` and ``ds:KeyInfo`` get ``Id`` attributes (``Sig-...``, ``Key-...``).
* The Signature is appended at the end of ``wsse:Security`` (after the Timestamp);
  zeep inserts it first.

The timestamp and the auth token element themselves are added to the envelope by
``FipSignature`` in fip_signature.py.

License: unlike the rest of pyfip (CC0 1.0), this file is a derivative of
zeep and remains under zeep's MIT License, which includes BSD-licensed
portions from py-wsse. Full notices are in THIRD_PARTY_NOTICES.md.

    Copyright (c) 2016-2021 Michael van Tellingen (zeep, MIT License)
    Copyright (c) 2015 ORCAS, Inc (py-wsse, BSD 3-Clause License)

"""

import base64
from lxml import etree
from lxml.etree import QName

from zeep import ns
from zeep.exceptions import SignatureVerificationFailed
from zeep.utils import detect_soap_env
from zeep.wsse.utils import ensure_id, get_security_header, get_unique_id

try:
    import xmlsec
except ImportError:
    xmlsec = None


# SOAP envelope
SOAP_NS = "http://schemas.xmlsoap.org/soap/envelope/"

# FIP Web Services auth token element
FIP_AUTH_TOKEN_NS = "http://cpaglobal.com/webservices/authentication/header"
FIP_AUTH_TOKEN_TAG = "authenticationtoken"


def _read_file(f_name):
    with open(f_name, "rb") as f:
        return f.read()


def _make_sign_key(key_data, cert_data, password):
    key = xmlsec.Key.from_memory(key_data, xmlsec.KeyFormat.PEM, password)
    key.load_cert_from_memory(cert_data, xmlsec.KeyFormat.PEM)
    return key


def _make_verify_key(cert_data):
    key = xmlsec.Key.from_memory(cert_data, xmlsec.KeyFormat.CERT_PEM, None)
    return key


class MemorySignature:
    """Sign given SOAP envelope with WSSE sig using given key and cert."""

    def __init__(
        self,
        key_data,
        cert_data,
        password=None,
        signature_method=None,
        digest_method=None,
    ):
        check_xmlsec_import()

        self.key_data = key_data
        self.cert_data = cert_data
        self.password = password
        self.digest_method = digest_method
        self.signature_method = signature_method

    def apply(self, envelope, headers):
        key = _make_sign_key(self.key_data, self.cert_data, self.password)
        _sign_envelope_with_key(
            envelope, key, self.signature_method, self.digest_method
        )
        return envelope, headers

    def verify(self, envelope):
        key = _make_verify_key(self.cert_data)
        _verify_envelope_with_key(envelope, key)
        return envelope


class Signature(MemorySignature):
    """Sign given SOAP envelope with WSSE sig using given key file and cert file."""

    def __init__(
        self,
        key_file,
        certfile,
        password=None,
        signature_method=None,
        digest_method=None,
    ):
        super().__init__(
            _read_file(key_file),
            _read_file(certfile),
            password,
            signature_method,
            digest_method,
        )


class FipMemorySignature(MemorySignature):
    """Sign a SOAP envelope with a WS-Security signature in the form FIP Web Services expects.

    Added for FIP (not in zeep).  Differs from MemorySignature in two ways:

    * The signing certificate is identified by its Subject Key Identifier (``ski``) in a
      wsse:KeyIdentifier, instead of embedding the certificate's X509 data
      (see _sign_envelope_with_key_fip).
    * verify() does nothing: FIP responses are not signature-checked.

    :param key_data: PEM private key bytes
    :param cert_data: PEM certificate bytes
    :param ski: the certificate's Subject Key Identifier (raw bytes, typically 20), taken
        from its X.509 SubjectKeyIdentifier extension
    :param password: private key password, if the PEM key is encrypted
    """

    def __init__(
        self,
        key_data,
        cert_data,
        ski,
        password=None,
        signature_method=None,
        digest_method=None,
    ):
        super().__init__(key_data, cert_data, password, signature_method, digest_method)
        self.ski = ski

    def apply(self, envelope, headers):
        key = _make_sign_key(self.key_data, self.cert_data, self.password)
        _sign_envelope_with_key_fip(
            envelope, key, self.ski, self.signature_method, self.digest_method
        )
        return envelope, headers

    def verify(self, envelope):
        # no verification of server responses in FIP Web Services
        return envelope
    
class BinarySignature(Signature):
    """Sign given SOAP envelope with WSSE sig using given key file and cert file.

    Place the key information into BinarySecurityElement."""

    def apply(self, envelope, headers):
        key = _make_sign_key(self.key_data, self.cert_data, self.password)
        _sign_envelope_with_key_binary(
            envelope, key, self.signature_method, self.digest_method
        )
        return envelope, headers


def check_xmlsec_import():
    if xmlsec is None:
        raise ImportError(
            "The xmlsec module is required for wsse.Signature()\n"
            + "You can install xmlsec with: pip install xmlsec\n"
            + "or install zeep via: pip install zeep[xmlsec]\n"
        )


def sign_envelope(
    envelope,
    keyfile,
    certfile,
    password=None,
    signature_method=None,
    digest_method=None,
):
    """Sign given SOAP envelope with WSSE sig using given key and cert.

    Sign the wsu:Timestamp node in the wsse:Security header and the soap:Body;
    both must be present.

    Add a ds:Signature node in the wsse:Security header containing the
    signature.

    Use EXCL-C14N transforms to normalize the signed XML (so that irrelevant
    whitespace or attribute ordering changes don't invalidate the
    signature). Use SHA1 signatures.

    Expects to sign an incoming document something like this (xmlns attributes
    omitted for readability):

    <soap:Envelope>
      <soap:Header>
        <wsse:Security mustUnderstand="true">
          <wsu:Timestamp>
            <wsu:Created>2015-06-25T21:53:25Z</wsu:Created>
            <wsu:Expires>2015-06-25T21:58:55Z</wsu:Expires>
          </wsu:Timestamp>
        </wsse:Security>
      </soap:Header>
      <soap:Body>
        ...
      </soap:Body>
    </soap:Envelope>

    After signing, the sample document would look something like this (note the
    added wsu:Id attr on the soap:Body and wsu:Timestamp nodes, and the added
    ds:Signature node in the header, with ds:Reference nodes with URI attribute
    referencing the wsu:Id of the signed nodes):

    <soap:Envelope>
      <soap:Header>
        <wsse:Security mustUnderstand="true">
          <Signature xmlns="http://www.w3.org/2000/09/xmldsig#">
            <SignedInfo>
              <CanonicalizationMethod
                  Algorithm="http://www.w3.org/2001/10/xml-exc-c14n#"/>
              <SignatureMethod
                  Algorithm="http://www.w3.org/2000/09/xmldsig#rsa-sha1"/>
              <Reference URI="#id-d0f9fd77-f193-471f-8bab-ba9c5afa3e76">
                <Transforms>
                  <Transform
                      Algorithm="http://www.w3.org/2001/10/xml-exc-c14n#"/>
                </Transforms>
                <DigestMethod
                    Algorithm="http://www.w3.org/2000/09/xmldsig#sha1"/>
                <DigestValue>nnjjqTKxwl1hT/2RUsBuszgjTbI=</DigestValue>
              </Reference>
              <Reference URI="#id-7c425ac1-534a-4478-b5fe-6cae0690f08d">
                <Transforms>
                  <Transform
                      Algorithm="http://www.w3.org/2001/10/xml-exc-c14n#"/>
                </Transforms>
                <DigestMethod
                    Algorithm="http://www.w3.org/2000/09/xmldsig#sha1"/>
                <DigestValue>qAATZaSqAr9fta9ApbGrFWDuCCQ=</DigestValue>
              </Reference>
            </SignedInfo>
            <SignatureValue>Hz8jtQb...bOdT6ZdTQ==</SignatureValue>
            <KeyInfo>
              <wsse:SecurityTokenReference>
                <X509Data>
                  <X509Certificate>MIIDnzC...Ia2qKQ==</X509Certificate>
                  <X509IssuerSerial>
                    <X509IssuerName>...</X509IssuerName>
                    <X509SerialNumber>...</X509SerialNumber>
                  </X509IssuerSerial>
                </X509Data>
              </wsse:SecurityTokenReference>
            </KeyInfo>
          </Signature>
          <wsu:Timestamp wsu:Id="id-7c425ac1-534a-4478-b5fe-6cae0690f08d">
            <wsu:Created>2015-06-25T22:00:29.821700+00:00</wsu:Created>
            <wsu:Expires>2015-06-25T22:05:29.821700+00:00</wsu:Expires>
          </wsu:Timestamp>
        </wsse:Security>
      </soap:Header>
      <soap:Body wsu:Id="id-d0f9fd77-f193-471f-8bab-ba9c5afa3e76">
        ...
      </soap:Body>
    </soap:Envelope>

    """
    # Load the signing key and certificate.
    key = _make_sign_key(_read_file(keyfile), _read_file(certfile), password)
    return _sign_envelope_with_key(envelope, key, signature_method, digest_method)


def _signature_prepare(envelope, key, signature_method, digest_method):
    """Prepare envelope and sign.

    Changed from zeep for FIP: moves the FIP auth token header element to the top of the
    header and signs it, adds Id attributes to ds:Signature and ds:KeyInfo, and appends
    the Signature at the end of wsse:Security instead of first.  See the module docstring.
    """
    soap_env = detect_soap_env(envelope)
    header  = envelope.find(QName(soap_env, "Header"))
    # if auth token node is present in header, move it to the top of the header
    auth_token = header.find(QName(FIP_AUTH_TOKEN_NS,FIP_AUTH_TOKEN_TAG))
    if auth_token != None:
        header.remove(auth_token)
        header.insert(0, auth_token)

    # Create the Signature node.
    signature = xmlsec.template.create(
        envelope,
        xmlsec.Transform.EXCL_C14N,
        signature_method or xmlsec.Transform.RSA_SHA1,
    )
    signature.set("Id", "Sig-" + get_unique_id() )

    # Add a KeyInfo node with X509Data child to the Signature. XMLSec will fill
    # in this template with the actual certificate details when it signs.
    key_info = xmlsec.template.ensure_key_info(signature)
    key_info.set("Id", "Key-" + get_unique_id() )

    x509_data = xmlsec.template.add_x509_data(key_info)
    xmlsec.template.x509_data_add_issuer_serial(x509_data)
    xmlsec.template.x509_data_add_certificate(x509_data)

    # Insert the Signature node in the wsse:Security node.
    security = get_security_header(envelope)
    security.append(signature)

    # Perform the actual signing.
    ctx = xmlsec.SignatureContext()
    ctx.key = key
    # include body in signature context
    _sign_node(ctx, signature, envelope.find(QName(soap_env, "Body")), digest_method)
    # if timestamp present in header, include it in signature context
    timestamp = security.find(QName(ns.WSU, "Timestamp"))
    if timestamp != None:
        _sign_node(ctx, signature, timestamp, digest_method)
    # if auth token present in header, include it in signature context
    if auth_token != None:
        _sign_node(ctx, signature, auth_token, digest_method)
    ctx.sign(signature)

    # Add SecurityTokenReference to KeyInfo
    #
    # Place the X509 data inside a WSSE SecurityTokenReference within
    # KeyInfo. The recipient expects this structure, but we can't rearrange
    # like this until after signing, because otherwise xmlsec won't populate
    # the X509 data (because it doesn't understand WSSE).
    sec_token_ref = etree.SubElement(key_info, QName(ns.WSSE, "SecurityTokenReference") )

    return security, sec_token_ref, x509_data


def _sign_envelope_with_key(envelope, key, signature_method, digest_method):
    _, sec_token_ref, x509_data = _signature_prepare(
        envelope, key, signature_method, digest_method
    )
    sec_token_ref.append(x509_data)


def _sign_envelope_with_key_binary(envelope, key, signature_method, digest_method):
    security, sec_token_ref, x509_data = _signature_prepare(
        envelope, key, signature_method, digest_method
    )
    ref = etree.SubElement(
        sec_token_ref,
        QName(ns.WSSE, "Reference"),
        {
            "ValueType": "http://docs.oasis-open.org/wss/2004/01/"
            "oasis-200401-wss-x509-token-profile-1.0#X509v3"
        },
    )
    bintok = etree.Element(
        QName(ns.WSSE, "BinarySecurityToken"),
        {
            "ValueType": "http://docs.oasis-open.org/wss/2004/01/"
            "oasis-200401-wss-x509-token-profile-1.0#X509v3",
            "EncodingType": "http://docs.oasis-open.org/wss/2004/01/"
            "oasis-200401-wss-soap-message-security-1.0#Base64Binary",
        },
    )
    ref.attrib["URI"] = "#" + ensure_id(bintok)
    bintok.text = x509_data.find(QName(ns.DS, "X509Certificate")).text
    security.insert(1, bintok)
    x509_data.getparent().remove(x509_data)


def _sign_envelope_with_key_fip(envelope, key, ski, signature_method, digest_method):
    """Sign the envelope and reference the signing key the way FIP expects (added for FIP).

    zeep places the certificate's X509 data in the SecurityTokenReference.  FIP instead
    expects a wsse:KeyIdentifier with ValueType #X509SubjectKeyIdentifier whose text is
    the base64-encoded Subject Key Identifier (``ski``), so the X509 data is removed.
    """

    security, sec_token_ref, x509_data = _signature_prepare(
        envelope, key, signature_method, digest_method
    )
    ensure_id(sec_token_ref)

    # add KeyIdentifier sub-tag under sec_token_ref
    key_id_el = etree.SubElement(
        sec_token_ref,
        QName(ns.WSSE, "KeyIdentifier"),
        {
            "ValueType": "http://docs.oasis-open.org/wss/2004/01/"
            "oasis-200401-wss-x509-token-profile-1.0#X509SubjectKeyIdentifier",
            "EncodingType": "http://docs.oasis-open.org/wss/2004/01/"
            "oasis-200401-wss-soap-message-security-1.0#Base64Binary",
        },
    )
    key_id_el.text = base64.b64encode(ski).decode("utf-8")
    x509_data.getparent().remove(x509_data)




def verify_envelope(envelope, certfile):
    """Verify WS-Security signature on given SOAP envelope with given cert.

    Expects a document like that found in the sample XML in the ``sign()``
    docstring.

    Raise SignatureVerificationFailed on failure, silent on success.

    """
    key = _make_verify_key(_read_file(certfile))
    return _verify_envelope_with_key(envelope, key)


def _verify_envelope_with_key(envelope, key):
    soap_env = detect_soap_env(envelope)

    header = envelope.find(QName(soap_env, "Header"))
    if header is None:
        raise SignatureVerificationFailed()

    security = header.find(QName(ns.WSSE, "Security"))
    signature = security.find(QName(ns.DS, "Signature"))

    ctx = xmlsec.SignatureContext()

    # Find each signed element and register its ID with the signing context.
    refs = signature.xpath("ds:SignedInfo/ds:Reference", namespaces={"ds": ns.DS})
    for ref in refs:
        # Get the reference URI and cut off the initial '#'
        referenced_id = ref.get("URI")[1:]
        referenced = envelope.xpath(
            "//*[@wsu:Id='%s']" % referenced_id, namespaces={"wsu": ns.WSU}
        )[0]
        ctx.register_id(referenced, "Id", ns.WSU)

    ctx.key = key

    try:
        ctx.verify(signature)
    except xmlsec.Error:
        # Sadly xmlsec gives us no details about the reason for the failure, so
        # we have nothing to pass on except that verification failed.
        raise SignatureVerificationFailed()


def _sign_node(ctx, signature, target, digest_method=None):
    """Add sig for ``target`` in ``signature`` node, using ``ctx`` context.

    Doesn't actually perform the signing; ``ctx.sign(signature)`` should be
    called later to do that.

    Adds a Reference node to the signature with URI attribute pointing to the
    target node, and registers the target node's ID so XMLSec will be able to
    find the target node by ID when it signs.

    """

    # Ensure the target node has a wsu:Id attribute and get its value.
    node_id = ensure_id(target)

    # Unlike HTML, XML doesn't have a single standardized Id. WSSE suggests the
    # use of the wsu:Id attribute for this purpose, but XMLSec doesn't
    # understand that natively. So for XMLSec to be able to find the referenced
    # node by id, we have to tell xmlsec about it using the register_id method.
    ctx.register_id(target, "Id", ns.WSU)

    # Add reference to signature with URI attribute pointing to that ID.
    ref = xmlsec.template.add_reference(
        signature, digest_method or xmlsec.Transform.SHA1, uri="#" + node_id
    )
    # This is an XML normalization transform which will be performed on the
    # target node contents before signing. This ensures that changes to
    # irrelevant whitespace, attribute ordering, etc won't invalidate the
    # signature.
    xmlsec.template.add_transform(ref, xmlsec.Transform.EXCL_C14N)
