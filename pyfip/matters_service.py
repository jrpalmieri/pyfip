from .fipwsclient import FipWebServiceClient
from .matters_data import MatterData, PatentMatter, InventionMatter, MatterParticipant, RelatedMatter

"""
https://webservices.foundationip.com/FIPWebServices/services?wsdl

Endpoint address: https://webservices.foundationip.com/FIPWebServices/services/Matters
WSDL : https://webservices.foundationip.com/FIPWebServices/services/Matters?wsdl
Target namespace: http://cpaglobal.com/foundationIP/webservices/mattersservice

Matter CRUD services:

createMatter
createMatter_v2

- create a new matter record

deleteMatter

- delete an existing matter record

editMatter
editMatter_v2

- update (edit) a matter record

findMatter
findMatter_v2
findMatter_v3
findMatter_v4
findMatter_v5
findMatter_v6
findMatter_v7
findMatter_v8
findMatter_v9
findMatter_v10
findMatter_v11
findMatter_v12

- retrieve (find) a matter record

Matter Relationship services:

Participant CRUD services:

addParticipant
getParticipants
getParticipants_v2
removeParticipant
updateParticipant

Related Matters CRUD services:

deleteMatterRelationship
editMatterRelationship
getRelatedMatters
getRelatedMatters_v2
getRelatedMatters_v3
relateMatters
relateMatters_v2

Other services:

downloadAllImages
downloadImage
uploadImage

"""



# wsdl for Matters service
MATTERS_WSDL = 'https://webservices.foundationip.com/FIPWebServices/services/Matters?wsdl'


class MatterReadRequest():
    '''
    Class used to read a matter record from the FIP system.  Conforms to
    FIP's findMatter_v12 schema.
    
    There are 3 options for identifying the matter to retrieve: 
      1) specify a fip_id, in which case all other fields are ignored;
      2) specify a file number, and optionally the qualifier fields country, matterType and/or matterSubType;
      3) specify an application number, and optionally the qualifier fields country, matterType and/or matterSubType.
       
    :param matterId: FipId of the matter to retrieve
    :type matterId: int
    :param application_number: application number of the matter to retrieve
    :type application_number: str
    :param country: country code of the matter to retrieve
    :type country: str
    :param matter_type: type of the matter to retrieve
    :type matter_type: str
    :param matter_sub_type: sub-type of the matter to retrieve
    :type matter_sub_type: str
    '''

    def __init__(self, fip_id : int = 0
                 , file_number : str = None
                 , application_number : str = None
                 , country : str = None
                 , matter_type : str = None
                 , matter_sub_type : str = None):
        
        self.fip_id :int = fip_id
        self.file_number :str = file_number
        self.application_number = application_number
        self.country = country
        self.matter_type = matter_type
        self.matter_sub_type = matter_sub_type

    def fip_format(self, factory=None):
        '''Returns a dictionary formatted for use in a FIP request'''

        # if there's a non-0 fip_id, just use it
        if self.fip_id != 0:
            return {'matterId': 'FIPID:' + str(self.fip_id)}
    
        # otherwise, use the other fields
        request = {}
        if self.application_number:
            request['applicationNumber'] = self.application_number
        if self.file_number:
            request['matterId'] = self.file_number
        if self.country:
            request['country'] = self.country
        if self.matter_type:
            request['matterType'] = self.matter_type
        if self.matter_sub_type:
            request['matterSubType'] = self.matter_sub_type

        return request

class MatterCreateRequest():
    '''
    Request object for creating a matter in FIP.

    The request requires an object be provided that stores the data used to create the matter.  The library
    provides the MatterData class family for this purpose.  However, if a different object type is provided, 
    a converter object must be specified to convert the provided matter object to the correct type.  
    The converter must provide a to_fip() method that takes the provided matter object and a zeep factory object
    as parameters and returns a zeep object.
    
    Based on createMatterRequest_v2 type.

    :param matter_data: (required) object containing the data for the new matter record 
    (use one of the subclasses of the MatterData class provided by the library)
    :type matter_data: object
    :param converter: (optional) converter object to convert the matter_data to FIP format
    :type converter: object
    :param launch_system_rules: (required) flag to indicate if the system rules should be launched
    :type launch_system_rules: bool
    :param create_physical_files: (required) flag to indicate if physical file records should be created
    :type create_physical_files: bool
    :param source_matter: (optional) the source matter for the new matter (a FipId)
    :type source_matter: int
    :param participants: (optional) list of participants for the new matter.  List items must be MatterParticipant objects.
    Ranking is determined based on the order of appearance in the participant list.
    :type participants: list
    :param related_matter: (optional) list of related matters for the new matter.  List items must be RelatedMatter objects.
    :type related_matter: list
    :param related_matter_reference_flow: (optional) specifies how reference flow occurs among related matters.  Null means use organization default
    :type related_matter_reference_flow: str (RelatedMatterReferenceFlow enum)

    Use fip_format() to convert the request object to the format required by the FIP SOAP service.
    '''

    def __init__(self, matter_data = None
                 , converter=None
                 , launch_system_rules : bool = True
                 , create_physical_files : bool = False
                 , source_matter : int = None
                 , participants : list = None
                 , related_matter : list = None
                 , related_matter_reference_flow : str = None):
        
        self.record = matter_data
        self.converter = converter
        self.launch_system_rules = launch_system_rules
        self.create_physical_files = create_physical_files
        self.source_matter = source_matter
        self.participants = participants
        self.related_matter = related_matter
        self.related_matter_reference_flow = related_matter_reference_flow

    def fip_format(self, factory):

        # convert the record to a FIP SOAP object
        #    (the factory allows the converter to create the correct type of object)
        if self.converter is not None:
            fip_obj = self.converter.to_fip(self.record, factory)
        else:
            # use MatterData class to convert to FIP format
            if isinstance(self.record, MatterData):
                fip_obj = self.record.fip_format(factory)
            else:
                # no conversion - use as-is
                fip_obj = self.record

        # create the request dictionary using the FIP-required field names
        #    add optional fields only if they are not None
        request = {'matter': fip_obj,
                   'launchSystemRules' : self.launch_system_rules,
                   'createPhysicalFiles' : self.create_physical_files}
        # add optional fields only if they are not None
        if self.participants is not None:
            request['participants'] = self.participants
        if self.related_matter is not None:
            request['relatedMatter'] = self.related_matter
        if self.related_matter_reference_flow is not None:
            request['relatedMatterReferenceFlow'] = self.related_matter_reference_flow
        if self.source_matter is not None:
            request['sourceMatter'] = f"FIPID:{self.source_matter}"
        
        return request


class MatterCreateResponse:
    '''
    Response class for create Matter operation.

    The createMatter_v2 operation returns the matter FIP id assigned to the new matter on success, 
    or reports an error on failure.
    '''
    
    def __init__(self, zeep_response):
        self.matter_fip_id = None
        
        if zeep_response:
            # Response is a FIPId string like "FIPID:12345"
            if isinstance(zeep_response, str):
                self.matter_fip_id = self._extract_fip_id(zeep_response)
            else:
                self.matter_fip_id = zeep_response
    
    @staticmethod
    def _extract_fip_id(fip_id_string):
        '''Extract numeric ID from FIPID:number format'''
        if isinstance(fip_id_string, str) and fip_id_string.startswith('FIPID:'):
            return int(fip_id_string.split(':')[1])
        return fip_id_string


class MatterUpdateRequest():
    '''
    Request object for updating a matter in FIP.

    The request requires an object be provided that stores the data used to update the matter.  The library
    provides the MatterData class for this purpose.  However, if a different object type is provided, 
    a converter object must be specified to convert the provided matter object to the correct type. 
    The converter must provide a to_fip() method that takes the provided matter object and a zeep factory object
    as parameters and returns a zeep object.

    :param fip_id: (required) FipId of the matter to update
    :type fip_id: int
    :param matter_data: (required) object containing the updated data for the matter record (MatterData class is provided by the library)
    :type matter_data: object
    :param converter: (optional) converter object to convert the matter_data to FIP format
    :type converter: object
    :param nulls_preserve_exiting_values: (optional) flag to indicate if null values in the matter_data should preserve existing values in FIP
    :type nulls_preserve_exiting_values: bool

    Use fip_format() to convert the request object to the format required by the FIP SOAP service.
    '''

    def __init__(self, fip_id, matter_data=None, converter=None, nulls_preserve_exiting_values : bool = True, ):
        self.fip_id = fip_id
        self.nulls_preserve_exiting_values = nulls_preserve_exiting_values
        self.record = matter_data
        self.converter = converter

    def fip_format(self, factory):
        # convert the record to a FIP SOAP object
        #    (the factory allows the converter to create the correct type of object)
        if self.converter is not None:
            fip_obj = self.converter.to_fip(self.record, factory)
        else:
            # use MatterData class to convert to FIP format
            if isinstance(self.record, MatterData):
                fip_obj = self.record.fip_format(factory)
            else:
                # no conversion - use as-is
                fip_obj = self.record

        return {'matterId': 'FIPID:' + str(self.fip_id), 
                'nullsPreserveExistingValues': self.nulls_preserve_exiting_values, 
                'matter': fip_obj}


class MatterUpdateResponse:
    '''
    Response class for update Matter operation.

    The editMatter_v2 operation returns void/acknowledgment on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response


class MatterDeleteRequest():
    '''
    Request object for deleting a matter from FIP.

    :param fip_id: FIP ID of the matter to delete
    :type fip_id: int
    '''
    def __init__(self, fip_id : int = 0):
        self.fip_id = fip_id

    def fip_format(self, factory=None):
        # the delete request is a simpleFIPId, which is just a string
        #    (not a dict)
        return 'FIPID:' + str(self.fip_id)


class MatterDeleteResponse():
    '''
    Response class for delete Matter operation.

    The deleteMatter operation returns void/acknowledgment on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response


class MatterReadResponse:
    '''
    Response class for retrieve Matter operation.

    Returns a MatterData subclass (PatentMatter or InventionMatter) on success, 
    or reports an error on failure. The specific type is determined by the matter 
    type in the response data.
    '''
    def __init__(self, zeep_response):
        self.matter_data = None
        # Convert the response to appropriate MatterData subclass
        # TODO: make this more robust at determining the matter type.
        if zeep_response:
            # Determine matter type from response
            matter_type = None
            if isinstance(zeep_response, dict):
                matter_type = zeep_response.get('matterTypeDescription')
            else:
                matter_type = getattr(zeep_response, 'matterTypeDescription', None)
            
            # Create appropriate subclass based on matter type
            if matter_type and 'patent' in matter_type.lower():
                self.matter_data = PatentMatter.from_zeep(zeep_response)
            elif matter_type and 'invention' in matter_type.lower():
                self.matter_data = InventionMatter.from_zeep(zeep_response)
            else:
                # Default to PatentMatter if type cannot be determined
                self.matter_data = PatentMatter.from_zeep(zeep_response)


class ParticipantAddRequest:
    '''
    Request object for adding a participant to a matter.

    :param matter_fip_id: FIP ID of the matter
    :type matter_fip_id: int
    :param participant: MatterParticipant object containing participant details
    :type participant: MatterParticipant

    Use fip_format() to convert the request object to the format required by the FIP SOAP service.
    '''
    def __init__(self, matter_fip_id: int, participant: MatterParticipant):
        self.matter_fip_id = matter_fip_id
        self.participant = participant
    
    def fip_format(self):
        return {
            'matterId': f'FIPID:{self.matter_fip_id}',
            'participant': self.participant.fip_format()
        }


class ParticipantAddResponse:
    '''
    Response class for add participant operation.

    The addParticipant operation returns void/acknowledgment on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response


class ParticipantsGetRequest:
    '''
    Request object for retrieving participants of a matter.

    :param matter_fip_id: FIP ID of the matter
    :type matter_fip_id: int

    Use fip_format() to convert the request object to the format required by the FIP SOAP service.
    '''
    def __init__(self, matter_fip_id: int):
        self.matter_fip_id = matter_fip_id
    
    def fip_format(self):
        return f'FIPID:{self.matter_fip_id}'


class ParticipantsGetResponse:
    '''
    Response class for get participants operation.

    Returns a list of MatterParticipant objects on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.participants = []
        if zeep_response:
            # Response is a list of participant objects
            if isinstance(zeep_response, list):
                for participant_data in zeep_response:
                    participant = MatterParticipant.from_zeep(participant_data)
                    if participant:
                        self.participants.append(participant)
            else:
                # Single participant response
                participant = MatterParticipant.from_zeep(zeep_response)
                if participant:
                    self.participants.append(participant)


class ParticipantUpdateRequest:
    '''
    Request object for updating a participant in a matter.

    :param matter_fip_id: FIP ID of the matter
    :type matter_fip_id: int
    :param participant: MatterParticipant object with updated participant details
    :type participant: MatterParticipant

    Use fip_format() to convert the request object to the format required by the FIP SOAP service.
    '''
    def __init__(self, matter_fip_id: int, participant: MatterParticipant):
        self.matter_fip_id = matter_fip_id
        self.participant = participant
    
    def fip_format(self):
        return {
            'matterId': f'FIPID:{self.matter_fip_id}',
            'participant': self.participant.fip_format()
        }


class ParticipantUpdateResponse:
    '''
    Response class for update participant operation.

    The updateParticipant operation returns void/acknowledgment on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response


class ParticipantRemoveRequest:
    '''
    Request object for removing a participant from a matter.

    :param matter_fip_id: FIP ID of the matter
    :type matter_fip_id: int
    :param contact_fip_id: FIP ID of the contact to remove
    :type contact_fip_id: int
    :param role: Role of the participant to remove
    :type role: str

    Use fip_format() to convert the request object to the format required by the FIP SOAP service.
    '''
    def __init__(self, matter_fip_id: int, contact_fip_id: int, role: str):
        self.matter_fip_id = matter_fip_id
        self.contact_fip_id = contact_fip_id
        self.role = role
    
    def fip_format(self):
        return {
            'matterId': f'FIPID:{self.matter_fip_id}',
            'contactFipId': f'FIPID:{self.contact_fip_id}',
            'role': self.role
        }


class ParticipantRemoveResponse:
    '''
    Response class for remove participant operation.

    The removeParticipant operation returns void/acknowledgment on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response


class RelatedMattersAddRequest:
    '''
    Request object for relating two matters.

    :param matter_fip_id: FIP ID of the primary matter
    :type matter_fip_id: int
    :param related_matter: RelatedMatter object containing the related matter details
    :type related_matter: RelatedMatter
    :param related_matter_reference_flow: Reference flow setting (optional)
    :type related_matter_reference_flow: str

    Use fip_format() to convert the request object to the format required by the FIP SOAP service.
    '''
    def __init__(self, matter_fip_id: int, related_matter: RelatedMatter, related_matter_reference_flow: str = None):
        self.matter_fip_id = matter_fip_id
        self.related_matter = related_matter
        self.related_matter_reference_flow = related_matter_reference_flow
    
    def fip_format(self):
        result = {
            'matterId': f'FIPID:{self.matter_fip_id}',
            'relatedMatter': self.related_matter.fip_format()
        }
        if self.related_matter_reference_flow is not None:
            result['relatedMatterReferenceFlow'] = self.related_matter_reference_flow
        return result


class RelatedMattersAddResponse:
    '''
    Response class for relate matters operation.

    The relateMatters_v2 operation returns void/acknowledgment on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response


class RelatedMattersGetRequest:
    '''
    Request object for retrieving related matters.

    :param matter_fip_id: FIP ID of the matter
    :type matter_fip_id: int

    Use fip_format() to convert the request object to the format required by the FIP SOAP service.
    '''
    def __init__(self, matter_fip_id: int):
        self.matter_fip_id = matter_fip_id
    
    def fip_format(self):
        return f'FIPID:{self.matter_fip_id}'


class RelatedMattersGetResponse:
    '''
    Response class for get related matters operation.

    Returns a list of RelatedMatter objects on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.related_matters = []
        if zeep_response:
            # Response is a list of related matter objects
            if isinstance(zeep_response, list):
                for related_matter_data in zeep_response:
                    related_matter = RelatedMatter.from_zeep(related_matter_data)
                    if related_matter:
                        self.related_matters.append(related_matter)
            else:
                # Single related matter response
                related_matter = RelatedMatter.from_zeep(zeep_response)
                if related_matter:
                    self.related_matters.append(related_matter)


class RelatedMattersEditRequest:
    '''
    Request object for editing a matter relationship.

    :param matter_fip_id: FIP ID of the primary matter
    :type matter_fip_id: int
    :param related_matter_fip_id: FIP ID of the related matter
    :type related_matter_fip_id: int
    :param relationship_type: New relationship type
    :type relationship_type: str

    Use fip_format() to convert the request object to the format required by the FIP SOAP service.
    '''
    def __init__(self, matter_fip_id: int, related_matter_fip_id: int, relationship_type: str):
        self.matter_fip_id = matter_fip_id
        self.related_matter_fip_id = related_matter_fip_id
        self.relationship_type = relationship_type
    
    def fip_format(self):
        return {
            'matterId': f'FIPID:{self.matter_fip_id}',
            'relatedMatterId': f'FIPID:{self.related_matter_fip_id}',
            'relationshipType': self.relationship_type
        }


class RelatedMattersEditResponse:
    '''
    Response class for edit matter relationship operation.

    The editMatterRelationship operation returns void/acknowledgment on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response


class RelatedMattersDeleteRequest:
    '''
    Request object for deleting a matter relationship.

    :param matter_fip_id: FIP ID of the primary matter
    :type matter_fip_id: int
    :param related_matter_fip_id: FIP ID of the related matter to unlink
    :type related_matter_fip_id: int

    Use fip_format() to convert the request object to the format required by the FIP SOAP service.
    '''
    def __init__(self, matter_fip_id: int, related_matter_fip_id: int):
        self.matter_fip_id = matter_fip_id
        self.related_matter_fip_id = related_matter_fip_id
    
    def fip_format(self):
        return {
            'matterId': f'FIPID:{self.matter_fip_id}',
            'relatedMatterId': f'FIPID:{self.related_matter_fip_id}'
        }


class RelatedMattersDeleteResponse:
    '''
    Response class for delete matter relationship operation.

    The deleteMatterRelationship operation returns void/acknowledgment on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response


class MattersService(FipWebServiceClient):
    '''
    Class to provide access to the FIP Matters Web Service.  Returns a client object that can be used to 
    call service methods to make requests to the FIP Matters service.

    Method naming: FIP Web Services operations are exposed as Python-style snake_case
    methods (for example, the FIP 'getRelatedMatters' operation is called with get_related_matters()).
    The original camelCase names appear only where the FIP operation itself is meant:
    the service_call() strings and docstrings that describe the FIP operation.

    Matter CRUD Methods:
    - create: Creates a new matter in FIP.
    - retrieve: Retrieves a matter record.
    - update: Updates an existing matter in FIP.
    - delete: Deletes a matter in FIP.

    Participant Methods:
    - add_participant: Adds a participant to a matter.
    - get_participants: Retrieves participants for a matter.
    - remove_participant: Removes a participant from a matter.
    - update_participant: Updates a participant in a matter.

    Relationship Methods:
    - addRelatedMatters: Relates two matters.
    - get_related_matters: Retrieves related matters for a matter.
    - edit_matter_relationship: Edits a relationship between two matters.
    - delete_matter_relationship: Deletes a relationship between two matters.

    Other Methods:
    - download_image: Downloads an image for a matter.
    - upload_image: Uploads an image for a matter.
    - download_all_images: Downloads all images for a matter.
    - set_auth_token (inherited from FipWebServiceClient): Sets the authentication token for FIP services.

    Constructor Parameters:
    - pfx_file (str): Path to the PFX file for authentication.
    - pfx_pswd (str): Password for the PFX file.
    - auth_token (str, optional): Authentication token for FIP services.  Can be set later using set_auth_token().

    Private methods are indicated by leading "_" and are not intended to be called directly.

    '''

    def __init__(self, pfx_file, pfx_pswd, auth_token=None):
        super().__init__(wsdl=MATTERS_WSDL, pfx_file=pfx_file, pfx_pswd=pfx_pswd, auth_token=auth_token)

        # create type factories for the different namespaces used in the Matters service
        self.factory_common = self.client.type_factory("http://cpaglobal.com/foundationIP/webservices/common/types")
        self.factory_matter = self.client.type_factory("http://cpaglobal.com/foundationIP/webservices/mattersservice/types")

    
    def retrieve(self, request : MatterReadRequest):
        '''
        Retrieves a matter from FIP.
        
        :param request: a MatterReadRequest object
        :return: response (a MatterReadResponse object), error (None if no error, else a string)
        '''
        if not isinstance(request, MatterReadRequest):
            return None, f"Invalid request object type - expected MatterReadRequest, got {type(request)}"
        req = request.fip_format(self.factory_matter)
        response, error = self._retrieve_matter(req)
        return MatterReadResponse(response), error
    
    
    def create(self, request : MatterCreateRequest):
        '''
        Creates a matter in FIP.
        
        :param request: a MatterCreateRequest object
        :return: response (a MatterCreateResponse object), error (None if no error, else a string)
        '''
        if not isinstance(request, MatterCreateRequest):
            return None, f"Invalid request object type - expected MatterCreateRequest, got {type(request)}"
        req = request.fip_format(self.factory_matter)
        response, error = self._create_matter(req)
        return MatterCreateResponse(response), error
    
    
    def delete(self, request : MatterDeleteRequest):
        '''
        Deletes a matter from FIP.

        :param request: a MatterDeleteRequest object
        :return: response (a MatterDeleteResponse object), error (None if no error, else a string)
        '''
        if not isinstance(request, MatterDeleteRequest):
            return None, f"Invalid request object type - expected MatterDeleteRequest, got {type(request)}"
        req = request.fip_format(self.factory_matter)
        response, error = self._delete_matter(req)
        return MatterDeleteResponse(response), error
    
    
    def update(self, request : MatterUpdateRequest):
        '''
        Updates a matter in FIP.

        :param request: a MatterUpdateRequest object
        :return: response (a MatterUpdateResponse object), error (None if no error, else a string)
        '''
        if not isinstance(request, MatterUpdateRequest):
            return None, f"Invalid request object type - expected MatterUpdateRequest, got {type(request)}"
        req = request.fip_format(self.factory_matter)
        response, error = self._update_matter(req)
        return MatterUpdateResponse(response), error
        

    def relate_matters(self, request: RelatedMattersAddRequest):
        '''
        Adds a relationship between two matters.

        :param request: a RelatedMattersAddRequest object
        :return: response (a RelatedMattersAddResponse object), error (None if no error, else a string)
        '''
        if not isinstance(request, RelatedMattersAddRequest):
            return None, f"Invalid request object type - expected RelatedMattersAddRequest, got {type(request)}"
        req = request.fip_format()
        response, error = self._relate_matters(req)
        return RelatedMattersAddResponse(response), error
    
    
    def get_related_matters(self, request: RelatedMattersGetRequest):
        '''
        Retrieves related matters for a matter.

        :param request: a RelatedMattersGetRequest object
        :return: response (a RelatedMattersGetResponse object), error (None if no error, else a string)
        '''
        req = request.fip_format()
        response, error = self._get_related_matters(req)
        return RelatedMattersGetResponse(response), error
    
    
    def add_participant(self, request: ParticipantAddRequest):
        '''
        Adds a participant to a matter.

        :param request: a ParticipantAddRequest object
        :return: response (a ParticipantAddResponse object), error (None if no error, else a string)
        '''
        if not isinstance(request, ParticipantAddRequest):
            return None, f"Invalid request object type - expected ParticipantAddRequest, got {type(request)}"
        req = request.fip_format()
        response, error = self._add_participant(req)
        return ParticipantAddResponse(response), error
    
    
    def get_participants(self, request: ParticipantsGetRequest):
        '''
        Retrieves participants for a matter.

        :param request: a ParticipantsGetRequest object
        :return: response (a ParticipantsGetResponse object), error (None if no error, else a string)
        '''
        if not isinstance(request, ParticipantsGetRequest):
            return None, f"Invalid request object type - expected ParticipantsGetRequest, got {type(request)}"
        req = request.fip_format()
        response, error = self._get_participants(req)
        return ParticipantsGetResponse(response), error
    
    
    def update_participant(self, request: ParticipantUpdateRequest):
        '''
        Updates a participant in a matter.

        :param request: a ParticipantUpdateRequest object
        :return: response (a ParticipantUpdateResponse object), error (None if no error, else a string)
        '''
        if not isinstance(request, ParticipantUpdateRequest):
            return None, f"Invalid request object type - expected ParticipantUpdateRequest, got {type(request)}"
        req = request.fip_format()
        response, error = self._update_participant(req)
        return ParticipantUpdateResponse(response), error
    
    
    def remove_participant(self, request: ParticipantRemoveRequest):
        '''
        Removes a participant from a matter.

        :param request: a ParticipantRemoveRequest object
        :return: response (a ParticipantRemoveResponse object), error (None if no error, else a string)
        '''
        if not isinstance(request, ParticipantRemoveRequest):
            return None, f"Invalid request object type - expected ParticipantRemoveRequest, got {type(request)}"
        req = request.fip_format()
        response, error = self._remove_participant(req)
        return ParticipantRemoveResponse(response), error
    
    
    def edit_matter_relationship(self, request: RelatedMattersEditRequest):
        '''
        Edits a relationship between two matters.

        :param request: a RelatedMattersEditRequest object
        :return: response (a RelatedMattersEditResponse object), error (None if no error, else a string)
        '''
        if not isinstance(request, RelatedMattersEditRequest):
            return None, f"Invalid request object type - expected RelatedMattersEditRequest, got {type(request)}"
        req = request.fip_format()
        response, error = self._edit_matter_relationship(req)
        return RelatedMattersEditResponse(response), error
    
    
    def delete_matter_relationship(self, request: RelatedMattersDeleteRequest):
        '''
        Deletes a relationship between two matters.

        :param request: a RelatedMattersDeleteRequest object
        :return: response (a RelatedMattersDeleteResponse object), error (None if no error, else a string)
        '''
        if not isinstance(request, RelatedMattersDeleteRequest):
            return None, f"Invalid request object type - expected RelatedMattersDeleteRequest, got {type(request)}"
        req = request.fip_format()
        response, error = self._delete_matter_relationship(req)
        return RelatedMattersDeleteResponse(response), error
    
    
    def download_image(self, request):
        '''
        Downloads an image for a matter.

        :param request: formatted request for downloadImage service call
        :return: response, error tuple
        '''
        return self.service_call('downloadImage', request)
    
    
    def upload_image(self, request):
        '''
        Uploads an image for a matter.

        :param request: formatted request for uploadImage service call
        :return: response, error tuple
        '''
        return self.service_call('uploadImage', request)
    
    
    def download_all_images(self, request):
        '''
        Downloads all images for a matter.

        :param request: formatted request for downloadAllImages service call
        :return: response, error tuple
        '''
        return self.service_call('downloadAllImages', request)
    

    # Private methods for raw service requests

    def _retrieve_matter(self, req):
        '''
        Private method to retrieve a matter from FIP.

        Uses the findMatter_v12 service call.
        
        :param req: formatted request for findMatter_v12 service call
        :return: response, error tuple
        '''
        return self.service_call('findMatter_v12', req)

    
    def _create_matter(self, req):
        '''
        Private method to create a matter in FIP.

        Uses the createMatter_v2 service call.
        
        :param req: formatted request for createMatter_v2 service call
        :return: response, error tuple
        '''
        return self.service_call('createMatter_v2', req)

    
    def _delete_matter(self, req):
        '''
        Private method to delete a matter from FIP.

        Uses the deleteMatter service call.
        
        :param req: formatted request for deleteMatter service call
        :return: response, error tuple
        '''
        return self.service_call('deleteMatter', req)

    
    def _update_matter(self, req):
        '''
        Private method to update a matter in FIP.

        Uses the editMatter_v2 service call.
               
        :param req: formatted request for editMatter_v2 service call
        :return: response, error tuple
        '''
        return self.service_call('editMatter_v2', req)

    
    def _add_participant(self, req):
        '''
        Private method to add a participant to a matter.

        Uses the addParticipant service call.
        
        :param req: formatted request for addParticipant service call
        :return: response, error tuple
        '''
        return self.service_call('addParticipant', req)

    
    def _get_participants(self, req):
        '''
        Private method to retrieve participants for a matter.

        Uses the getParticipants_v2 service call.
        
        :param req: formatted request for getParticipants_v2 service call
        :return: response, error tuple
        '''
        return self.service_call('getParticipants_v2', req)

    
    def _update_participant(self, req):
        '''
        Private method to update a participant in a matter.

        Uses the updateParticipant service call.
        
        :param req: formatted request for updateParticipant service call
        :return: response, error tuple
        '''
        return self.service_call('updateParticipant', req)

    
    def _remove_participant(self, req):
        '''
        Private method to remove a participant from a matter.

        Uses the removeParticipant service call.
        
        :param req: formatted request for removeParticipant service call
        :return: response, error tuple
        '''
        return self.service_call('removeParticipant', req)

    
    def _relate_matters(self, req):
        '''
        Private method to relate two matters.

        Uses the relateMatters_v2 service call.
        
        :param req: formatted request for relateMatters_v2 service call
        :return: response, error tuple
        '''
        return self.service_call('relateMatters_v2', req)

    
    def _get_related_matters(self, req):
        '''
        Private method to retrieve related matters for a matter.

        Uses the getRelatedMatters_v3 service call.
        
        :param req: formatted request for getRelatedMatters_v3 service call
        :return: response, error tuple
        '''
        return self.service_call('getRelatedMatters_v3', req)

    
    def _edit_matter_relationship(self, req):
        '''
        Private method to edit a relationship between two matters.

        Uses the editMatterRelationship service call.
        
        :param req: formatted request for editMatterRelationship service call
        :return: response, error tuple
        '''
        return self.service_call('editMatterRelationship', req)

    
    def _delete_matter_relationship(self, req):
        '''
        Private method to delete a relationship between two matters.

        Uses the deleteMatterRelationship service call.
        
        :param req: formatted request for deleteMatterRelationship service call
        :return: response, error tuple
        '''
        return self.service_call('deleteMatterRelationship', req)


    def convert(self, obj, data :dict):
        for key, value in data.items():
            if hasattr(obj, key):
                setattr(obj, key, value)
            else:
                pass
