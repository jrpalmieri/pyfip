from .fipwsclient import FipWebServiceClient


""""
https://webservices.foundationip.com/FIPWebServices/services?wsdl

Endpoint address: https://webservices.foundationip.com/FIPWebServices/services/Authentication
WSDL : https://webservices.foundationip.com/FIPWebServices/services/Authentication?wsdl
Target namespace: http://cpaglobal.com/webservices/authentication

Authentication:

authenticate

"""

# wsdl URL for Authentication service
AUTH_WSDL = 'https://webservices.foundationip.com/FIPWebServices/services/Authentication?wsdl'

class AuthenticateService(FipWebServiceClient):
    '''
    Client for FIP Authentication web service.  Used to obtain authentication tokens for other services.

    Usage:
    1. Instantiate the class with the pfx file and password
    2. Call the authenticate method with username, password, org_id, company_guid
    3. The authenticate method returns auth_token and error (None if no error)
    4. Use the auth_token for subsequent service calls

    Constructor Parameters:
    :param pfx_file: Path to the .pfx certificate file for secure communication
    :param pfx_pswd: Password for the .pfx certificate file
    :param auth_token: Optional existing authentication token
    '''

    def __init__(self, pfx_file, pfx_pswd, auth_token=None ):
        super().__init__(wsdl=AUTH_WSDL, pfx_file=pfx_file, pfx_pswd=pfx_pswd, auth_token=auth_token)
 

    def authenticate(self, username, password, org_id, company_guid):
        '''
        Request an authentication token from the FIP web service.
        
        :param username: requesting user's username
        :param password: requesting user's password
        :param org_id: Organization ID associated with the FIP Instance
        :param company_guid: Company GUID associated with the FIP Instance
        :return: auth_token (string), error (None if no error)
        '''

        # format credentials as needed for the service call
        #   ('orgId' and 'companyGUID' are FIP's field names and must stay camelCase)
        p1 = { 'name':'username', 'value':username }
        p2 = { 'name':'password', 'value':password }
        p3 = { 'name':'orgId', 'value': org_id }
        request = { 'companyGUID': company_guid, 'parameter': [p1, p2, p3]}

        return self.service_call('authenticate', request)
