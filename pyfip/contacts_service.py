from .fipwsclient import FipWebServiceClient
from .contacts_data import PersonData, PersonDetails, OrgData, OrgDetails

"""
https://webservices.foundationip.com/FIPWebServices/services?wsdl

Endpoint address: https://webservices.foundationip.com/FIPWebServices/services/Contacts
WSDL : https://webservices.foundationip.com/FIPWebServices/services/Contacts?wsdl
Target namespace: http://cpaglobal.com/foundationIP/webservices/contactsservice

ContactsPortType:

createOrg
createOrg_v2
createOrg_v3

- create an Organization record in FIP

createPerson
createPerson_v2
createPerson_v3

- create a Person record in FIP

deleteOrg

- delete an Organization record in FIP

deletePerson

- delete a Person record in FIP

findOrg
findOrg_v2
findOrg_v3
findOrgProfilesByName
findOrgProfilesByName_v2
findOrgProfilesByName_v3

- read (find) an Organization record in FIP

findPerson
findPerson_v2
findPerson_v3

- read (find) a Person record in FIP

updateOrgDetails
updateOrgDetails_v2
updateOrgDetails_v3

- update an Organization record in FIP

updatePersonDetails
updatePersonDetails_v2
updatePersonDetails_v3

- update a Person record in FIP

updatePersonRole

- update a Person's role in FIP within an Organization

"""

# wsdl URL needed for creating the zeep client
CONTACTS_WSDL = 'https://webservices.foundationip.com/FIPWebServices/services/Contacts?wsdl'


class PersonCreateRequest:
    '''
    Request object for creating a person in FIP.

    The request requires an object be provided that stores the data used to create the profile.  The library
    provides the PersonData class for this purpose.  However, if a different object type is provided, 
    a converter object must be specified to convert the provided person object to the correct type.  
    The converter must provide a to_fip() method that takes the provided person object and a zeep factory object
    as parameters and returns a zeep object.

    :param person (object): object containing the profile data (PersonData class is provided by the library)
    :param converter (object): Converter object to convert the provided person object to the correct type (only needed if the 
        provided person object is not of type PersonData)
    
    Use fip_format() to convert the request object to the format required by the FIP SOAP service.
    '''

    def __init__(self, person_data = None, converter = None):
        self.record = person_data
        self.converter = converter

    def fip_format(self, factory):

        # convert the record to a FIP SOAP object
        #    (the factory allows the converter to create the correct type of object)
        if self.converter is not None:
            fip_obj = self.converter.to_fip(self.record, factory)
        else:
            # use PersonData class to convert to FIP format
            if isinstance(self.record, PersonData):
                fip_obj = self.record.fip_format()
            else:
                # error
                return None
            fip_obj = self.record.fip_format()

        return fip_obj


class PersonCreateResponse:
    '''
    Response class for create Person operation.

    The createPerson_v3 operation returns the contact FIP id assigned to the new person on success, 
    or reports an error on failure.
    '''
    
    def __init__(self, zeep_response):
        self.contact_fip_id = None
        
        if zeep_response:
            # Response is a FIPId string like "FIPID:12345"
            if isinstance(zeep_response, str):
                self.contact_fip_id = self._extract_fip_id(zeep_response)
            else:
                self.contact_fip_id = zeep_response
    
    @staticmethod
    def _extract_fip_id(fip_id_string):
        '''Extract numeric ID from FIPID:number format'''
        if isinstance(fip_id_string, str) and fip_id_string.startswith('FIPID:'):
            return int(fip_id_string.split(':')[1])
        return fip_id_string


class OrgCreateRequest:
    '''
    Request object for creating an organization in FIP.

    The request requires an object be provided that stores the data used to create the profile.  The library
    provides the OrgData class for this purpose.  However, if a different object type is provided, 
    a converter object must be specified to convert the provided org object to the correct type. 
    The converter must provide a to_fip() method that takes the provided org object and a zeep factory object
    as parameters and returns a zeep object.

    :param org (object): OrgData object containing the profile data
    :param converter (object): Converter object to convert the provided org object to the correct type (only needed if the 
        provided org object is not of type OrgData)

    Use fip_format() to convert the request object to the format required by the FIP
    '''

    def __init__(self, org_data  = None, converter = None):
        self.record = org_data
        self.converter = converter

    def fip_format(self, factory):

        # convert the record to a FIP SOAP object
        #    (the factory allows the converter to create the correct type of object)
        if self.converter is not None:
            fip_obj = self.converter.to_fip(self.record, factory)
        else:
            # use default OrgData class to convert to FIP format
            if isinstance(self.record, OrgData):
                fip_obj = self.record.fip_format()
            else:
                # error
                return None

        return fip_obj


class OrgCreateResponse:
    '''
    Response class for create Org operation.

    The createOrg_v3 operation returns the contact FIP id assigned to the new org on success, 
    or reports an error on failure.
    '''
    
    def __init__(self, zeep_response):
        self.contact_fip_id = None
        
        if zeep_response:
            # Response is a FIPId string like "FIPID:12345"
            if isinstance(zeep_response, str):
                self.contact_fip_id = self._extract_fip_id(zeep_response)
            else:
                self.contact_fip_id = zeep_response
    
    @staticmethod
    def _extract_fip_id(fip_id_string):
        '''Extract numeric ID from FIPID:number format'''
        if isinstance(fip_id_string, str) and fip_id_string.startswith('FIPID:'):
            return int(fip_id_string.split(':')[1])
        return fip_id_string
    

class PersonReadRequest:
    '''
    Request object for retrieving a person profile from FIP.
    The request can use either a `fip_id` or an `external_identifier`.
    If both are not None, the `fip_id` is used.

    :param fip_id (int): FIP ID of the person to retrieve
    :param external_identifier (str): External identifier of the person to retrieve
    '''

    def __init__(self, fip_id :int = None, external_identifier :str = None):
        self.fip_id = fip_id
        self.external_identifier = external_identifier

    def fip_format(self):
        if self.fip_id is not None:
            return f"FIPID:{self.fip_id}"
        elif self.external_identifier is not None:
            return f"{self.external_identifier}"
        else:
            return None


class PersonReadResponse:
    '''
    Response class for retrieve Person operation.

    Returns a PersonData object on success, or reports an error on failure.

    '''
    def __init__(self, zeep_response):
        self.person_data = None
        # convert the response to a PersonData object
        if zeep_response:
            self.person_data = PersonData.from_zeep(zeep_response)



class OrgReadRequest:
    '''
    Request object for retrieving an organization profile from FIP.
    The request can be either a `fip_id` or a `name`.
    If both are not None, the `fip_id` is used.

    :param fip_id (int): FIP ID of the organization to retrieve
    :param name (str): Name of the organization to retrieve
    '''

    def __init__(self, fip_id :int = None, name = None):
        self.fip_id = fip_id
        self.name = name

    def fip_format(self):
        if self.fip_id is not None:
            return f"FIPID:{self.fip_id}"
        elif self.name is not None:
            return f"{self.name}"
        else:
            return None
    

class OrgReadResponse:
    '''
    Response class for retrieve Org operation.

    Returns an OrgData object on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.org_data = None
        # convert the response to an OrgData object
        if zeep_response:
            self.org_data = OrgData.from_zeep(zeep_response)


class PersonUpdateRequest:
    '''
    Request object for updating a person in FIP.
    
    The request requires an object be provided that stores the data used to create the profile.  The library
    provides the PersonDetails class for this purpose.  However, if a different object type is provided, 
    a converter object must be specified to convert the provided person object to the correct type.  
    The converter must provide a to_fip() method that takes the provided person object and a zeep factory object
    as parameters and returns a zeep object.

    The request can use either a `fip_id` or an `external_identifier` to 
    identify the target record.  If both are not None, the `fip_id` is used.

    :param person_data (object): object containing the profile data (PersonDetails class is provided by the library)
    :param fip_id (int): FIP ID of the person to update
    :param external_identifier (str): External identifier of the person to update
    :param converter (object): Converter object to convert the provided person object to the correct type (only needed if the 
        provided person object is not of type PersonDetails)

    Use fip_format() to convert the request object to the format required by the FIP SOAP service.
    '''

    def __init__(self, person_details = None, fip_id = None, external_identifier = None, converter = None):
        self.record = person_details
        self.fip_id = fip_id
        self.external_identifier = external_identifier
        self.converter = converter

    def fip_format(self, factory):
        id = ""
        if self.fip_id is not None:
            id = f"FIPID:{self.fip_id}"
        elif self.external_identifier is not None:
            id = f"{self.external_identifier}"

        # convert the record to a FIP SOAP object
        #    (the factory allows the converter to create the correct type of object)
        if self.converter is not None:
            fip_obj = self.converter.to_fip(self.record, factory)
        else:
            # 
            if isinstance(self.record, PersonDetails):
                fip_obj = self.record.fip_format()
            else:
                # error
                return None

        # updatePersonDetails_v3 requires a "personIdentifier" that is either the fipId or the external identifier
        #    and a "personDetails" that meets the personDetails_v2 type definition.
        return { "personIdentifier": id, "personDetails": fip_obj }    

class PersonUpdateResponse:
    '''
    Response class for update Person operation.

    The updatePersonDetails_v3 operation returns void/acknowledgment on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response


class OrgUpdateRequest:
    '''
    Request object for updating an organization in FIP.

    The request requires an object be provided that stores the data used to create the profile.  The library
    provides the OrgDetails class for this purpose.  However, if a different object type is provided, 
    a converter object must be specified to convert the provided org object to the correct type. 
    The converter must provide a to_fip() method that takes the provided org object and a zeep factory object
    as parameters and returns a zeep object.
    
    The request can use either a `fip_id` or a `name` to identify the target record.
    If both are not None, the `fip_id` is used.

    :param org_data (object): object containing the profile data (OrgDetails class is provided by the library)
    :param fip_id (int): FIP ID of the organization to update
    :param name (str): Name of the organization to update
    :param converter (object): Converter object to convert the provided org object to the correct type (only needed if the 
        provided org object is not of type OrgDetails)

    Use fip_format() to convert the request object to the format required by the FIP SOAP service.
    '''

    def __init__(self, org_details = None, fip_id = None, name = None, converter = None):
        self.record = org_details
        self.fip_id = fip_id
        self.name = name
        self.converter = converter

    def fip_format(self, factory):
        
        id = ""
        if self.fip_id is not None:
            id = f"FIPID:{self.fip_id}"
        elif self.name is not None:
            id = f"{self.name}"

        # convert the record to a FIP SOAP object
        #    (the factory allows the converter to create the correct type of object)
        if self.converter is not None:
            fip_obj = self.converter.to_fip(self.record, factory)
        else:
            # use OrgDetails class to convert to FIP format
            if isinstance(self.record, OrgDetails):
                fip_obj = self.record.fip_format()
            else:
                # error
                return None

        # updateOrgRequest_v3 requires an "orgContactIdentifier" that is either the fipId or the org name
        #    and an "orgDetails" that meets the orgDetails_v2 type definition.
        return { "orgContactIdentifier": id, "orgDetails": fip_obj }


class OrgUpdateResponse:
    '''
    Response class for update Org operation.

    The updateOrgDetails_v3 operation returns void/acknowledgment on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response


class PersonDeleteRequest:
    '''
    Request object for deleting a person from FIP.
    The request can be either a `fip_id` or an `external_identifier`.
    If both are not None, the `fip_id` is used.

    :param fip_id (int): FIP ID of the person to delete
    :param external_identifier (str): External identifier of the person to delete
    '''

    def __init__(self, fip_id :int = None, external_identifier :str = None):
        self.fip_id = fip_id
        self.external_identifier = external_identifier

    def fip_format(self):
        if self.fip_id is not None:
            return f"FIPID:{self.fip_id}"
        elif self.external_identifier is not None:
            return f"{self.external_identifier}"
        else:
            return None
        

class PersonDeleteResponse():
    '''
    Response class for delete Person operation.

    The deletePerson operation returns void/acknowledgment on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response
    
    
class OrgDeleteRequest:
    '''
    Request object for deleting an organization from FIP.
    The request can be either a `fip_id` or a `name`.
    If both are not None, the `fip_id` is used.

    :param fip_id (int): FIP ID of the organization to delete
    :param name (str): Name of the organization to delete
    '''

    def __init__(self, fip_id :int, name :str = None):
        self.fip_id = fip_id
        self.name = name

    def fip_format(self):
        if self.fip_id is not None:
            return f"FIPID:{self.fip_id}"
        elif self.name is not None:
            return f"{self.name}"
        else:
            return None
    
   
class OrgDeleteResponse():
    '''
    Response class for delete Org operation.

    The deleteOrg operation returns void/acknowledgment on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response


class PersonRoleUpdateRequest:
    '''
    Request object for updating a person's role in FIP.
    
    The request requires a `fip_id` to identify the target person profile.
    It also requires an `org_fip_id` and a `role_name` to specify the new role.

    :param person_fip_id (int): FIP ID of the person to update
    :param org_fip_id (int): FIP ID of the organization to update the role for
    :param role_name (str): Name of the new role to assign to the person
    '''

    def __init__(self, person_fip_id = None, org_fip_id = None, role_name = None):
        self.person_fip_id = person_fip_id
        self.org_fip_id = org_fip_id
        self.role_name = role_name

    def fip_format(self):
        return {
            "personIdentifier": f"FIPID:{self.person_fip_id}",
            "orgIdentifier": f"FIPID:{self.org_fip_id}",
            "roleInOrg": self.role_name
        }
    


class ContactsService(FipWebServiceClient):
    '''
    Class that implements the FIP Contacts web service.  Returns a client object that can be used to 
    call service methods to make requests to the FIP Contacts service.

    Method naming: FIP Web Services operations are exposed as Python-style snake_case
    methods (for example, the FIP 'updatePersonRole' operation is called with update_person_role()).
    The original camelCase names appear only where the FIP operation itself is meant:
    the service_call() strings and docstrings that describe the FIP operation.

    CRUD Methods (applicable to both Person and Org):
    - create: Creates a person or organization in FIP.
    - retrieve: Retrieves a person or organization from FIP.
    - update: Updates a person or organization in FIP.
    - delete: Deletes a person or organization from FIP.

    Other Methods:
    - update_person_role: Updates a person's role in FIP.
    - find_org_by_name: Finds an organization by name in FIP.
    - set_auth_token (inherited from FipWebServiceClient): Sets the authentication token for FIP services.

    Constructor Parameters:
    - pfx_file (str): Path to the PFX file for authentication.
    - pfx_pswd (str): Password for the PFX file.
    - auth_token (str, optional): Authentication token for FIP services.  Can be set later using set_auth_token().

    Private methods are indicated by leading "_" and are not intended to be called directly.

    '''

    def __init__(self, pfx_file, pfx_pswd, auth_token=None):
        super().__init__(wsdl=CONTACTS_WSDL, pfx_file=pfx_file, pfx_pswd=pfx_pswd, auth_token=auth_token)

        # Initialize the type factories
        self.factory_common = self.client.type_factory("http://cpaglobal.com/foundationIP/webservices/common/types")
        self.factory_contacts = self.client.type_factory("http://cpaglobal.com/foundationIP/webservices/contactsservice/types")

   
    def retrieve(self, request):
        '''
        Retrieves a person or organization from FIP (action depends on the type of the request object).
        
        :param request: a PersonReadRequest or OrgReadRequest object
        :return: response (a PersonReadResponse or OrgReadResponse object), error (None if no error;
            a string if the request is invalid; the exception if the FIP call fails)
        '''
        req, err = self._format_request(request, (PersonReadRequest, OrgReadRequest))
        if err:
            return None, err

        if type(request) is PersonReadRequest:
            response, err = self._retrieve_person(req)
            return PersonReadResponse(response), err
        response, err = self._retrieve_org(req)
        return OrgReadResponse(response), err


    def delete(self, request):
        '''
        Deletes a person or organization from FIP (action depends on the type of the request object).

        :param request: a PersonDeleteRequest or OrgDeleteRequest object
        :return: response (a PersonDeleteResponse or OrgDeleteResponse object), error (None if no error;
            a string if the request is invalid; the exception if the FIP call fails)
        '''
        req, err = self._format_request(request, (PersonDeleteRequest, OrgDeleteRequest))
        if err:
            return None, err

        if type(request) is PersonDeleteRequest:
            response, err = self._delete_person(req)
            return PersonDeleteResponse(response), err
        response, err = self._delete_org(req)
        return OrgDeleteResponse(response), err


    def create(self, request):
        '''
        Creates a person or organization in FIP (action depends on the type of the request object).
        
        :param request: a PersonCreateRequest or OrgCreateRequest object
        :return: response (a PersonCreateResponse or OrgCreateResponse object), error (None if no error;
            a string if the request is invalid; the exception if the FIP call fails)
        '''
        req, err = self._format_request(request, (PersonCreateRequest, OrgCreateRequest), self.factory_contacts)
        if err:
            return None, err

        if type(request) is PersonCreateRequest:
            response, err = self._create_person(req)
            return PersonCreateResponse(response), err
        response, err = self._create_org(req)
        return OrgCreateResponse(response), err


    def update(self, request):
        '''
        Updates a person or organization in FIP (action depends on the type of the request object).

        :param request: a PersonUpdateRequest or OrgUpdateRequest object
        :return: response (a PersonUpdateResponse or OrgUpdateResponse object), error (None if no error;
            a string if the request is invalid; the exception if the FIP call fails)
        '''
        # an update must identify the record to change (fip_id, or external_identifier / name)
        if type(request) is PersonUpdateRequest and request.fip_id is None and request.external_identifier is None:
            return None, "Invalid PersonUpdateRequest - provide fip_id or external_identifier"
        if type(request) is OrgUpdateRequest and request.fip_id is None and request.name is None:
            return None, "Invalid OrgUpdateRequest - provide fip_id or name"

        req, err = self._format_request(request, (PersonUpdateRequest, OrgUpdateRequest), self.factory_contacts)
        if err:
            return None, err

        if type(request) is PersonUpdateRequest:
            response, err = self._update_person(req)
            return PersonUpdateResponse(response), err
        response, err = self._update_org(req)
        return OrgUpdateResponse(response), err


    @staticmethod
    def _format_request(request, allowed_types, *format_args):
        '''
        Check the request type, then convert it to FIP format.

        Request classes return None from fip_format() when they cannot build a valid request
        (no identifier given, or a record that is not the library's data class and has no converter).

        :return: (formatted request, None) on success, or (None, error string)
        '''
        if type(request) not in allowed_types:
            names = " or ".join(t.__name__ for t in allowed_types)
            return None, f"Invalid request type {type(request).__name__} - must be {names}"

        req = request.fip_format(*format_args)
        if req is None:
            return None, (f"Invalid {type(request).__name__} - provide an identifier, and a record of the "
                          "library's data class or a converter for other record types")
        return req, None


    def update_person_role(self, request):
        '''
        UNTESTED
        TODO: test request format requirements

        From the xsd: Request to move a person to a different org and/or role within that org.
        
        :param request: a PersonRoleUpdateRequest object
        :return: response (an empty zeep object), error (None if no error, else a string)
        '''

        if type(request) is PersonRoleUpdateRequest:
            req = request.fip_format(self.factory_contacts)
   
            response, err = self.service_call('updatePersonRole', req)
        else:
            return None, f"Invalid request type {request.__class__.__name__} - must be PersonRoleUpdateRequest"

        return response, err


    def find_org_by_name(self, request):
        '''
        UNTESTED
        TODO: test request format requirements - is this operational? different than findOrg?
        
        :param request: Description
        '''

        return self.service_call('findOrgProfilesByName_v3', request)


    # Private methods for raw service requests

    def _retrieve_person(self, req):
        '''
        Private method to retrieve a person profile from FIP.

        Uses the findPerson_v3 service call.
        
        :param req: formatted request for findPerson_v3 service call
        :return: response, error tuple
        '''
        return self.service_call('findPerson_v3', req)

    def _retrieve_org(self, req):
        '''
        Private method to retrieve an organization profile from FIP.

        Uses the findOrg_v3 service call.
        
        :param req: formatted request for findOrg_v3 service call
        :return: response, error tuple
        '''
        return self.service_call('findOrg_v3', req)

    def _delete_person(self, req):
        '''
        Private method to delete a person from FIP.

        Uses the deletePerson service call.
        
        :param req: formatted request for deletePerson service call
        :return: response, error tuple
        '''
        return self.service_call('deletePerson', req)

    def _delete_org(self, req):
        '''
        Private method to delete an organization from FIP.

        Uses the deleteOrg service call.
        
        :param req: formatted request for deleteOrg service call
        :return: response, error tuple
        '''
        return self.service_call('deleteOrg', req)

    def _create_person(self, req):
        '''
        Private method to create a person in FIP.

        Uses the createPerson_v3 service call.
        
        :param req: formatted request for createPerson_v3 service call
        :return: response, error tuple
        '''
        return self.service_call('createPerson_v3', req)

    def _create_org(self, req):
        '''
        Private method to create an organization in FIP.

        Uses the createOrg_v3 service call.
        
        :param req: formatted request for createOrg_v3 service call
        :return: response, error tuple
        '''
        return self.service_call('createOrg_v3', req)

    def _update_person(self, req):
        '''
        Private method to update a person in FIP.

        Uses the updatePersonDetails_v3 service call.
               
        :param req: formatted request for updatePersonDetails_v3 service call
        :return: response, error tuple
        '''
        return self.service_call('updatePersonDetails_v3', req)

    def _update_org(self, req):
        '''
        Private method to update an organization in FIP.

        Uses the updateOrgDetails_v3 service call.
                
        :param req: formatted request for updateOrgDetails_v3 service call
        :return: response, error tuple
        '''
        return self.service_call('updateOrgDetails_v3', req)
