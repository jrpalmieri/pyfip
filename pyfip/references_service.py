from .fipwsclient import FipWebServiceClient

"""
https://webservices.foundationip.com/FIPWebServices/services?wsdl

Endpoint address: https://webservices.foundationip.com/FIPWebServices/services/References
WSDL : https://webservices.foundationip.com/FIPWebServices/services/References?wsdl
Target namespace: http://cpaglobal.com/foundationIP/webservices/referencesservice

ReferencesPortType:

updatePublicationReference_v2
updatePatentReference_v2
replaceAttachment
addPublicationReference_v2
findReference
getAttachment
updatePatentReference
addPatentReference_v2
addPatentReference
findReference_v2
addReferenceToMatters
markInMatter
updatePublicationReference
addPublicationReference
getReferencesForMatter

"""

REFERENCES_WSDL = 'https://webservices.foundationip.com/FIPWebServices/services/References?wsdl'


class ReferencesService(FipWebServiceClient):
    '''
    Client for the FIP References web service (prior art references and their links to matters).

    Method naming: FIP Web Services operations are exposed as Python-style snake_case
    methods (for example, the FIP 'addReferenceToMatters' operation is called with
    add_reference_to_matters()).
    The original camelCase names appear only where the FIP operation itself is meant:
    the service_call() strings and docstrings that describe the FIP operation.

    These methods pass the request straight to the FIP operation; there are no
    Request/Response classes for this service yet.
    '''

    def __init__(self, pfx_file, pfx_pswd, auth_token=None):
        super().__init__(wsdl=REFERENCES_WSDL, pfx_file=pfx_file, pfx_pswd=pfx_pswd, auth_token=auth_token)

    def find_reference(self, request):
        return self.service_call('findReference_v2', request)
    
    def add_reference_to_matters(self, request):
        return self.service_call('addReferenceToMatters', request)
    
    def get_references_for_matter(self, request):
        return self.service_call('getReferencesForMatter', request)
    
    def mark_in_matter(self, request):
        return self.service_call('markInMatter', request)
    
    def add_publication_reference(self, request):
        return self.service_call('addPublicationReference_v2', request)
    
    def add_patent_reference(self, request):
        return self.service_call('addPatentReference_v2', request)
    
    def update_publication_reference(self, request):
        return self.service_call('updatePublicationReference_v2', request)
    
    def update_patent_reference(self, request):
        return self.service_call('updatePatentReference_v2', request)
    
    def replace_attachment(self, request):
        return self.service_call('replaceAttachment', request)
    
    def get_attachment(self, request):
        return self.service_call('getAttachment', request)
