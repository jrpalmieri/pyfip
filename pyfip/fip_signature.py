from zeep import ns
from zeep.wsse import utils
from .custom_signature import FipMemorySignature, FIP_AUTH_TOKEN_NS, FIP_AUTH_TOKEN_TAG
from datetime import datetime, timedelta, timezone
from lxml import etree
from lxml.etree import QName

class FipSignature(FipMemorySignature):
    '''
    The zeep WS-Security plugin used by every pyfip service client.

    Before signing, apply() adds the two header items FIP requires:

    * a ``wsu:Timestamp`` in ``wsse:Security``, valid for 30 seconds, with times in
      second-precision UTC (``2025-01-01T12:00:00Z``);
    * the FIP auth token element (``cpaauth:authenticationtoken``) holding the token from
      the Authentication service, given a wsu:Id so it can be signed.

    It then signs the Body, Timestamp and auth token with FipMemorySignature, which
    identifies the certificate by its Subject Key Identifier.  See "Changes from zeep for
    FIP Web Services" in custom_signature.py.

    :param key_data: PEM private key bytes
    :param cert_data: PEM certificate bytes
    :param ski: the certificate's Subject Key Identifier (raw bytes)
    :param auth_token: FIP authentication token; can be changed later by setting ``auth_token``
    '''

    def __init__(self, key_data, cert_data, ski, auth_token=''):
        self.auth_token = auth_token

        super().__init__(key_data, cert_data, ski=ski)

    def apply(self, envelope, headers):
        # Get security header or create if not exist and add Timestamp
        security = utils.get_security_header(envelope)
        header = utils.get_or_create_header(envelope)

        created = datetime.now(timezone.utc)
        expired = created + timedelta(seconds=30)

        timestamp_header = utils.WSU('Timestamp')
        timestamp_header.extend([
            utils.WSU(
                'Created', created.replace(microsecond=0, tzinfo=None).isoformat() + 'Z'
            ),
            utils.WSU(
                'Expires', expired.replace(microsecond=0, tzinfo=None).isoformat() + 'Z'
            )
        ])

        auth_header = etree.Element(QName(FIP_AUTH_TOKEN_NS, FIP_AUTH_TOKEN_TAG), 
                                    nsmap={"cpaauth": FIP_AUTH_TOKEN_NS,
                                          "wsu": ns.WSU})

        auth_header.text = self.auth_token

        utils.ensure_id(auth_header)

        header.append(auth_header)

        security.append(timestamp_header)
        super().apply(envelope, headers)

        return envelope, headers
