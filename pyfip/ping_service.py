from .fipwsclient import FipWebServiceClient

"""
https://webservices.foundationip.com/FIPWebServices/services?wsdl

Endpoint address: https://webservices.foundationip.com/FIPWebServices/services/Ping
WSDL : https://webservices.foundationip.com/FIPWebServices/services/Ping?wsdl
Target namespace: http://cpaglobal.com/foundationIP/webservices/pingservice

PingPortType:

ping

"""

# wsdl URL for Ping service
PING_WSDL='https://webservices.foundationip.com/FIPWebServices/services/Ping?wsdl'

class PingRequest():
    '''
    Class that represents a ping request to the FIP Ping service.
    
    :param text: The text to be sent in the ping request.  Defaults to "Hello, World!".  Text will be echoed in the response.
    '''

    def __init__(self, text: str = "Hello, World!"):
        self.text = text

    def fip_format(self):
        return {'text': self.text}

class PingService(FipWebServiceClient):
    '''
    Client for FIP Ping web service.  Diagnostic service to verify connectivity.

    Method naming: FIP Web Services operations are exposed as Python-style snake_case
    methods (for example, the FIP 'ping' operation is called with send_ping()).
    The original camelCase names appear only where the FIP operation itself is meant:
    the service_call() strings and docstrings that describe the FIP operation.

    Methods:
    - send_ping: Sends a ping request to the FIP Ping service.
    - set_auth_token (inherited from FipWebServiceClient): Sets the authentication token for FIP services.

    Constructor Parameters:
    - pfx_file (str): Path to the PFX file for authentication.
    - pfx_pswd (str): Password for the PFX file.
    - auth_token (str, optional): Authentication token for FIP services.  Can be set later using set_auth_token().

    '''

    def __init__(self, pfx_file, pfx_pswd, auth_token=None):
        super().__init__(wsdl=PING_WSDL, pfx_file=pfx_file, pfx_pswd=pfx_pswd, auth_token=auth_token)


    def send_ping(self, request: PingRequest):
        '''
        Sends a ping request to the FIP Ping service.
        
        :param request: a PingRequest object containing the ping message.
        :return: tuple (response, error).  Response is a dict with ping response details, error is None or an error message.
        '''
        if not isinstance(request, PingRequest):
            err = f"Invalid request type {type(request)}.  Expected PingRequest."
            return None, err
        req = request.fip_format()
        return self.service_call('ping', req)
