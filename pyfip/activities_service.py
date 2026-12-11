import base64
import logging
import datetime
from pathlib import Path

from .fipwsclient import FipWebServiceClient
from .activities_data import ActivityInfo

logger = logging.getLogger(__name__)

"""
https://webservices.foundationip.com/FIPWebServices/services?wsdl

Endpoint address: https://webservices.foundationip.com/FIPWebServices/services/Activities
WSDL : https://webservices.foundationip.com/FIPWebServices/services/Activities?wsdl
Target namespace: http://cpaglobal.com/foundationIP/webservices/activitiesservice

ActivitiesPortType:

closeActivity

- set an activities status to completed

createActivity

 - create new activity in a matter

deleteActivity
deleteActivity_v2

- delete an activity in a matter

editActivity

- update (edit) an existing activity

listActivities

- read (list) all activities associated with a matter

closeTask

- de-docket (close) a task associated with an activity


Document operations:

downloadDocument
downloadDocument_v2

- download a document associated with an activity

listDocuments

- read (list) all document records associated with an activity

uploadDocument

- upload a document to be associated with an activity



"""

# wsdl URL for Activities service
ACTIVITIES_WSDL = 'https://webservices.foundationip.com/FIPWebServices/services/Activities?wsdl'


class ActivityReadRequest():
    '''
    Class that represents a request to read (list) all activities associated with a matter. 
    Provides method for converting to zeep format required for Activities client.
    
    `matter_fip_id` is the FIP ID of the matter to which the activities are associated.
    '''

    def __init__(self, matter_fip_id: int = 0):
        self.matter_fip_id = matter_fip_id

    def fip_format(self):
        return {'matterIdentifier': 'FIPID:' + str(self.matter_fip_id)}

class ActivityReadResponse():
    '''
    Response class for listActivities operation. Parses the zeep response into a list of ActivityInfo objects.
    Zeep object expected to be a list of Activity dictionaries.
    '''
    def __init__(self, zeep_response):
        self.activities = []
        
        if len(zeep_response) > 0:
            for activity in zeep_response:
                self.activities.append(ActivityInfo(activity))
    
    def to_list(self):
        '''Convert all activities to list of dictionaries'''
        return [activity.to_dict() for activity in self.activities]
    
    def __len__(self):
        '''Return the number of activities'''
        return len(self.activities)
    
    def __iter__(self):
        '''Allow iteration over activities'''
        return iter(self.activities)
    
    def __getitem__(self, index):
        '''Allow indexing of activities'''
        return self.activities[index]


class ActivityCreateRequest():
    '''
    Class that represents a request to create a new activity.  Provides method for converting 
    to zeep format required for Activities client.
    
    :var Methods: Description
    '''

    def __init__(self, activity_data = None, converter=None):
        self.record = activity_data
        self.converter = converter

    def fip_format(self):
        # if a converter is provided, use it to convert the record to FIP format
        if self.converter is not None:
            fip_obj = self.converter.to_fip(self.record)
        else:
            # expected to be an ActivityInfo object
            fip_obj = self.record.fip_format_create()
        
        return fip_obj
    
class ActivityCreateResponse():
    '''
    Response class for createActivity operation. Parses the zeep response to extract the new activity ID.
    '''
    def __init__(self, zeep_response):
        self.activity_fip_id = None
        
        if zeep_response:
            # Response is a FIPId string like "FIPID:12345"
            if isinstance(zeep_response, str):
                self.activity_fip_id = self._extract_fip_id(zeep_response)
            else:
                self.activity_fip_id = zeep_response
    
    @staticmethod
    def _extract_fip_id(fip_id_string):
        '''Extract numeric ID from FIPID:number format'''
        if isinstance(fip_id_string, str) and fip_id_string.startswith('FIPID:'):
            return int(fip_id_string.split(':')[1])
        return fip_id_string


class ActivityUpdateRequest():
    '''
    Class that represents a request to update an existing activity.  Provides method for converting 
    to zeep format required for Activities client.
        
    '''
    
    def __init__(self, matter_fip_id : int, activity_fip_id: int, activity_data = None, converter=None):
        self.matter_fip_id = matter_fip_id
        self.activity_fip_id = activity_fip_id
        self.record = activity_data
        self.converter = converter

    def fip_format(self):
        '''
        Convert class attributes to dictionary in format needed by FIP Activities service.
        
        :return: dictionary in FIP format
        '''

        # if a converter is provided, use it to convert the record to FIP format
        if self.converter is not None:
            fip_obj = self.converter.to_fip(self.record)
        else:
            # no conversion
            fip_obj = self.record.fip_format_update()
        # fip_obj = FipTypeConverter.to_fip(self.record, factory)
        return fip_obj


class ActivityUpdateResponse():
    '''
    Response class for editActivity operation. 
    The editActivity operation typically returns void/acknowledgment.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response


class ActivityDeleteRequest():
    '''
    Class that represents a request to delete an activity. Provides methods for converting to
    zeep format required for Activities client.

    `matter_fip_id` is the FIP ID of the matter to which the activity is associated.
    `activity_fip_id` is the FIP ID of the activity to be deleted.
    `move_messages`, `move_documents`, `move_billing`, and `move_notes` are booleans that determine whether 
    messages, documents, billing entries, and notes associated with the activity should be moved to the 
    matter management activity (True) or deleted (False).
    '''

    def __init__(self, matter_fip_id: int = 0, activity_fip_id: int = 0,  move_messages: bool = True, move_documents: bool = True, move_billing: bool = True, move_notes: bool = True):
        self.matter_fip_id = matter_fip_id
        self.activity_fip_id = activity_fip_id
        self.move_messages = move_messages
        self.move_documents = move_documents
        self.move_billing = move_billing
        self.move_notes = move_notes

    def fip_format(self):
        simpleActId = {'matterNumber' : 'FIPID:' + str(self.matter_fip_id), 'activityCode': 'FIPID:' + str(self.activity_fip_id) }
        return {'activityIdentifier': simpleActId, 
                'moveMessages' : self.move_messages,
                'moveDocuments' : self.move_documents,
                'moveBilling' : self.move_billing,
                'moveNotes' : self.move_notes }


class ActivityDeleteResponse():
    '''
    Response class for deleteActivity_v2 operation.

    The deleteActivity_v2 operation returns void/acknowledgment on success, or reports an error on failure.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response



class ActivityCloseRequest():
    '''
    Class that represents a request to close an activity.

    `matter_fip_id` is the FIP ID of the matter to which the activity is associated.
    `activity_fip_id` is the FIP ID of the activity to be closed.  If not provided, all activities associated with the matter will be closed.    
    `close_type` is the type of closure - Completed or NAR.
    `date_closed` is the date of closure.
    `close_description` is a description of the closure (optional).
    '''

    def __init__(self, matter_fip_id: int, close_type: str, date_closed: datetime.datetime, close_description: str = '', activity_fip_id: int = 0):
        self.matter_fip_id = matter_fip_id
        self.activity_fip_id = activity_fip_id
        self.close_type = close_type
        self.date_closed = date_closed
        self.close_description = close_description

    def fip_format(self):
        activity_id = {}
        activity_id['matterNumber'] = 'FIPID:' + str(self.matter_fip_id)
        if self.activity_fip_id > 0:
            activity_id['activityCode'] = 'FIPID:' + str(self.activity_fip_id)

        return {'activity': activity_id, 
                'closeActivityType': self.close_type, 
                'dateClosed': self.date_closed, 
                'description': self.close_description
                }


class ActivityCloseResponse():
    '''
    Response class for closeActivity operation.
    The closeActivity operation typically returns void/acknowledgment.
    '''
    def __init__(self, zeep_response):
        self.success = zeep_response is not None
        self.response = zeep_response

class ActivityTaskCloseRequest():
    '''
    Class that represents a request to close a task associated with an activity.
    
    :param matter_fip_id: FIP ID of the matter
    :param activity_fip_id: FIP ID of the activity
    :param task_fip_id: FIP ID of the task to close
    :param close_type: type of closure - Completed or NAR.
    :param date_closed: date and time of closure
    :param close_description: description of the closure (optional)
    '''
    def __init__(self, matter_fip_id: int, activity_fip_id: int, task_fip_id: int, close_type: str, date_closed: datetime.datetime, close_description: str = ''):
        self.matter_fip_id = matter_fip_id
        self.activity_fip_id = activity_fip_id
        self.task_fip_id = task_fip_id
        self.close_type = close_type
        self.date_closed = date_closed
        self.close_description = close_description

    def fip_format(self):
        return {
            'activity' : {'matterNumber': 'FIPID:' + str(self.matter_fip_id), 'activityCode': 'FIPID:' + str(self.activity_fip_id)},
            'task': 'FIPID:' + str(self.task_fip_id),
            'closeActivityType': self.close_type,
            'dateClosed': self.date_closed,
            'description': self.close_description
        }



class DocumentUploadRequest():
    '''
    Class that represents a request to upload a document to one or more activities.
    
    :param activity_identifiers: list of tuples [(matter_fip_id, activity_fip_id), ...]
    :param file_content: base64 encoded file content or bytes
    :param filename: name of the file being uploaded
    :param subject: brief description of the document (max 255 chars)
    :param body: detailed description of the document (optional)
    :param technical_doc: boolean indicating if this is an export-controlled document (default False)
    :param uploaded_by: FIP ID of person uploading (optional)
    '''
    def __init__(self, file_content, filename: str, subject: str, 
                 activity_identifiers: list, body: str = None, 
                 technical_doc: bool = False, uploaded_by: str = None):
        self.file_content = file_content
        self.filename = filename
        self.subject = subject
        self.body = body
        self.technical_doc = technical_doc
        self.uploaded_by = uploaded_by
        self.activity_identifiers = activity_identifiers

    def fip_format(self, factory):
        '''
        Convert to FIP format for uploadDocument operation.
        
        :param factory: zeep factory for creating proper zeep objects
        :return: dictionary in FIP format
        '''
        import base64
        
        # Create the document parameter
        document = factory.documentParameter()
        
        # Handle file content encoding if needed
        if isinstance(self.file_content, bytes):
            document.document = base64.b64encode(self.file_content)
        else:
            document.document = self.file_content
            
        document.filename = self.filename
        document.fileSubject = self.subject
        
        if self.body:
            document.body = self.body
        
        document.technicalDoc = self.technical_doc
        
        if self.uploaded_by:
            document.uploadedBy = f'FIPID:{self.uploaded_by}'
        
        # Create activity identifiers
        activities = []
        for matter_id, activity_id in self.activity_identifiers:
            activity_id_obj = factory.activityIdentifier()
            activity_id_obj.matterNumber = f'FIPID:{matter_id}'
            if activity_id:
                activity_id_obj.activityCode = f'FIPID:{activity_id}'
            activities.append(activity_id_obj)
        
        return {'document': document, 'activities': activities}


class DocumentUploadResponse():
    '''
    Response class for uploadDocument operation. Parses the zeep response to extract document ID.
    '''
    def __init__(self, zeep_response):
        self.document_id = None
        
        if zeep_response:
            # Response is a FIPId string like "FIPID:12345"
            if isinstance(zeep_response, str):
                self.document_id = self._extract_fip_id(zeep_response)
            else:
                self.document_id = zeep_response
    
    @staticmethod
    def _extract_fip_id(fip_id_string):
        '''Extract numeric ID from FIPID:number format'''
        if isinstance(fip_id_string, str) and fip_id_string.startswith('FIPID:'):
            return int(fip_id_string.split(':')[1])
        return fip_id_string


class DocumentListRequest():
    '''
    Class that represents a request to list documents associated with an activity.
    
    :param matter_fip_id: FIP ID of the matter
    :param activity_fip_id: FIP ID of the activity (optional, if not provided, defaults to matter management activity)
    '''
    def __init__(self, matter_fip_id: int, activity_fip_id: int = None):
        self.matter_fip_id = matter_fip_id
        self.activity_fip_id = activity_fip_id

    def fip_format(self):
        '''
        Convert to FIP format for listDocuments operation.
        
        :param factory: zeep factory for creating proper zeep objects
        :return: dictionary in FIP format
        '''
        activity_id_obj = {}
        activity_id_obj['matterNumber'] = f'FIPID:{self.matter_fip_id}'
        
        if self.activity_fip_id:
            activity_id_obj['activityCode'] = f'FIPID:{self.activity_fip_id}'
        
        return {'activity': activity_id_obj}

class DocumentListResponse():
    '''
    Response class for listDocuments operation. Parses the zeep response into a structured format.
    '''
    def __init__(self, zeep_response):
        self.documents = []
        
        # zeep response should be a list of document summary dictionaries
        for doc in zeep_response:
            self.documents.append({
                'document_id': self._extract_fip_id(doc.documentId['value']),
                'filename': doc.filename if hasattr(doc, 'filename') else None,
                'subject': doc.fileSubject,
                'body': doc.body if hasattr(doc, 'body') else None,
                'technical_doc': doc.technicalDoc,
                'date_uploaded': doc.dateUploaded
            })
    
    @staticmethod
    def _extract_fip_id(fip_id_string):
        '''Extract numeric ID from FIPID:number format'''
        if isinstance(fip_id_string, str) and fip_id_string.startswith('FIPID:'):
            return int(fip_id_string.split(':')[1])
        return fip_id_string
    

class DocumentDownloadRequest():
    '''
    Class that represents a request to download a document from an activity.
    
    :param matter_fip_id: FIP ID of the matter
    :param document_fip_id: FIP ID of the document to download
    :param activity_fip_id: FIP ID of the activity (optional, defaults to matter management)
    '''
    def __init__(self, matter_fip_id: int, document_fip_id: int, activity_fip_id: int = None):
        self.matter_fip_id = matter_fip_id
        self.document_fip_id = document_fip_id
        self.activity_fip_id = activity_fip_id

    def fip_format(self):
        '''
        Convert to FIP format for downloadDocument_v2 operation.
        
        :return: dictionary in FIP format
        '''
        activity_id_obj = {}
        activity_id_obj['matterNumber'] = f'FIPID:{self.matter_fip_id}'
        
        if self.activity_fip_id:
            activity_id_obj['activityCode'] = f'FIPID:{self.activity_fip_id}'
        
        return {
            'activity': activity_id_obj,
            'documentId': f'FIPID:{self.document_fip_id}'
        }


class DocumentDownloadResponse():
    '''
    Response class for downloadDocument_v2 operation. Parses the zeep response into a structured format.
    
    The response can contain either:
    - document: base64 encoded file content
    - url: URL to the document (for URL attachments)
    '''
    def __init__(self, zeep_response):
        self.document = None
        self.filename = None
        self.url = None
        
        if zeep_response:
            if hasattr(zeep_response, 'document') and zeep_response.document:
                self.document = base64.b64decode(zeep_response.document)
            
            if hasattr(zeep_response, 'filename') and zeep_response.filename:
                self.filename = zeep_response.filename
            
            if hasattr(zeep_response, 'url') and zeep_response.url:
                self.url = zeep_response.url
    
    def save_to_file(self, output_path=None):
        '''
        Save the downloaded document to a file.
        
        :param output_path: path where to save the file. If None, uses the filename from response
        :return: path to saved file or None if no document content
        '''
        if not self.document:
            return None
        
        file_path = self.filename
        if self.filename is None:
            file_path = output_path
        
        file_path = Path(file_path)
        
        # write to file
        with open(file_path, 'wb') as f:
            f.write(self.document)
        
        return str(file_path)
    
    def is_url_attachment(self):
        '''Check if this is a URL attachment rather than a file'''
        return self.url is not None and self.document is None


class ActivitiesService(FipWebServiceClient):
    '''
    Class to provide access to the FIP Activities Web Service.  Returns a client object that can be used to 
    call service methods to make requests to the FIP Activities service.

    Method naming: FIP Web Services operations are exposed as Python-style snake_case
    methods (for example, the FIP 'closeActivity' operation is called with close_activity()).
    The original camelCase names appear only where the FIP operation itself is meant:
    the service_call() strings and docstrings that describe the FIP operation.

    Activity Methods:
    - create: Creates a new activity in FIP.
    - retrieve: Retrieves activities associated with a matter.
    - delete: Deletes an activity in FIP.
    - update: Updates an existing activity in FIP.
    - close_activity: Closes an activity in FIP (sets status to Completed or NAR).
    - close_task: Closes a task associated with an activity in FIP.

    Document Methods:
    - upload_document: Uploads a document to one or more activities.
    - download_document: Downloads a document from an activity.
    - list_documents: Lists all documents associated with an activity.

    Other Methods:
    - set_auth_token (inherited from FipWebServiceClient): Sets the authentication token for FIP services.

    Constructor Parameters:
    - pfx_file (str): Path to the PFX file for authentication.
    - pfx_pswd (str): Password for the PFX file.
    - auth_token (str, optional): Authentication token for FIP services.  Can be set later using set_auth_token().

    Private methods are indicated by leading "_" and are not intended to be called directly.

    '''


    def __init__(self, pfx_file, pfx_pswd, auth_token=None):
        super().__init__(wsdl=ACTIVITIES_WSDL, pfx_file=pfx_file, pfx_pswd=pfx_pswd, auth_token=auth_token)

        # Initialize type factories for the service
        self.factory_common = self.client.type_factory("http://cpaglobal.com/foundationIP/webservices/common/types")
        self.factory_activities = self.client.type_factory("http://cpaglobal.com/foundationIP/webservices/activitiesservice/types")


    # Private methods for direct service calls (useful for testing with raw zeep objects)
    
    def _create_activity(self, activity_request_dict):
        '''
        Private method to directly call createActivity service with raw request dictionary.
        
        :param activity_request_dict: dictionary with 'activity' key containing zeep activity object
        :return: tuple containing (raw zeep response, error)
        '''
        return self.service_call('createActivity', activity_request_dict)
    
    def _list_activities(self, matter_identifier_dict):
        '''
        Private method to directly call listActivities service with raw request dictionary.
        
        :param matter_identifier_dict: dictionary with 'matterIdentifier' key
        :return: tuple containing (raw zeep response, error)
        '''
        return self.service_call('listActivities', matter_identifier_dict)
    
    def _delete_activity(self, delete_request_dict):
        '''
        Private method to directly call deleteActivity_v2 service with raw request dictionary.
        
        :param delete_request_dict: dictionary with 'activityIdentifer' and 'moveMessages' keys
        :return: tuple containing (raw zeep response, error)
        '''
        return self.service_call('deleteActivity_v2', delete_request_dict)
    
    def _edit_activity(self, edit_request_dict):
        '''
        Private method to directly call editActivity service with raw request dictionary.
        
        :param edit_request_dict: dictionary with 'activityId' and 'activity' keys
        :return: tuple containing (raw zeep response, error)
        '''
        return self.service_call('editActivity', edit_request_dict)
    
    def _close_activity(self, close_request_dict):
        '''
        Private method to directly call closeActivity service with raw request dictionary.
        
        :param close_request_dict: dictionary with 'activityIdentifier' key
        :return: tuple containing (raw zeep response, error)
        '''
        return self.service_call('closeActivity', close_request_dict)
    
    def _upload_document(self, upload_request_dict):
        '''
        Private method to directly call uploadDocument service with raw request dictionary.
        
        :param upload_request_dict: dictionary with 'document' and 'activities' keys
        :return: tuple containing (raw zeep response, error)
        '''
        return self.service_call('uploadDocument', upload_request_dict)
    
    def _download_document(self, download_request_dict):
        '''
        Private method to directly call downloadDocument_v2 service with raw request dictionary.
        
        :param download_request_dict: dictionary with 'activity' and 'documentId' keys
        :return: tuple containing (raw zeep response, error)
        '''
        return self.service_call('downloadDocument_v2', download_request_dict)
    
    def _list_documents(self, list_request_dict):
        '''
        Private method to directly call listDocuments service with raw request dictionary.
        
        :param list_request_dict: dictionary with 'activity' key
        :return: tuple containing (raw zeep response, error)
        '''
        return self.service_call('listDocuments', list_request_dict)
    
    def _close_task(self, task_request_dict):
        '''
        Private method to directly call closeTask service with raw request dictionary.
        
        :param task_request_dict: dictionary with task closure details
        :return: tuple containing (raw zeep response, error)
        '''
        return self.service_call('closeTask', task_request_dict)

    # Public methods using Request/Response objects

    def create(self, request: ActivityCreateRequest):
        '''
        Creates a new activity in FIP.

        Uses the 'createActivity' operation of the FIP Activities service.
        
        :param request: an ActivityCreateRequest object with activity details.
        :return: tuple containing (ActivityCreateResponse, error) with the new activity ID.
        '''

        # convert the request to FIP format
        #   we pass the factory to generate the correct zeep object for the activity

        if type(request) is not ActivityCreateRequest:
            return None, "Invalid request type. Expected ActivityCreateRequest."
        
        req = request.fip_format()
        logger.debug("Activities Create - Request: %s", req)
        response, error = self._create_activity(req)
        logger.debug("Activities Create - Response: %s", response)

        if response:
            return ActivityCreateResponse(response), error
        return None, error
    
    
    def retrieve(self, request: ActivityReadRequest):
        '''
        Retrieves activities associated with a matter.

        Uses the 'listActivities' operation of the FIP Activities service.
        
        :param request: an ActivityReadRequest object with details for retrieving activities.
        :return: tuple containing (ActivityListResponse, error) with list of activity summaries.
        '''
        if type(request) is not ActivityReadRequest:
            return None, "Invalid request type. Expected ActivityReadRequest."

        req = request.fip_format()
        logger.debug("Activities Retrieve - Request: %s", req)
        response, error = self._list_activities(req)

        logger.debug("Activities Retrieve - Response: %s", response)
        
        if response:
            return ActivityReadResponse(response), error
        return None, error

    
    def delete(self, request: ActivityDeleteRequest):
        '''
        Deletes an activity in FIP.

        Uses the 'deleteActivity_v2' operation of the FIP Activities service.
        
        :param request: an ActivityDeleteRequest object with details for deleting an activity.
        :return: tuple containing (ActivityDeleteResponse, error).
        '''
        if type(request) is not ActivityDeleteRequest:
            return None, "Invalid request type. Expected ActivityDeleteRequest."
        req = request.fip_format()
        response, error = self._delete_activity(req)
        
        if response is not None or error is None:
            return ActivityDeleteResponse(response), error
        return None, error

    
    def update(self, request: ActivityUpdateRequest):
        '''
        Updates an existing activity in FIP.

        Uses the 'editActivity' operation of the FIP Activities service.
        
        :param request: an ActivityUpdateRequest object with updated activity details.
        :return: tuple containing (ActivityUpdateResponse, error).
        '''

        if type(request) is not ActivityUpdateRequest:
           return None, "Invalid request type. Expected ActivityUpdateRequest."
        req = request.fip_format()
        response, error = self._edit_activity(req)
        
        if response is not None or error is None:
            return ActivityUpdateResponse(response), error
        return None, error


    def close_activity(self, request: ActivityCloseRequest):
        '''
        Per the wsdl: Either: a) Closes one specific activity under a matter and all the tasks belonging to that activity, or 
        b) Closes all activities under a matter and all the tasks belonging to all those activities.
        
        Uses the 'closeActivity' operation of the FIP Activities service.
        
        :param request: ActivityCloseRequest object with activity details
        :return: tuple containing (ActivityCloseResponse, error)
        '''

        if type(request) is not ActivityCloseRequest:
            return None, "Invalid request type. Expected ActivityCloseRequest."
        req = request.fip_format()
        response, error = self._close_activity(req)
        
        if response is not None or error is None:
            return ActivityCloseResponse(response), error
        return None, error  
    
    def close_task(self, request: ActivityTaskCloseRequest):
        '''
        Closes a task associated with an activity.
        
        :param request: task closure request (can be dict or object with fip_format method)
        :return: tuple containing (raw zeep response, error)
        '''
        if hasattr(request, 'fip_format'):
            request = request.fip_format(self.factory_activity)
        return self._close_task(request)



    def upload_document(self, request: DocumentUploadRequest):
        '''
        Uploads a document to one or more activities in FIP.

        Uses the 'uploadDocument' operation of the FIP Activities service.
        
        :param request: DocumentUploadRequest object with document and activity details
        :return: tuple containing (DocumentUploadResponse, error) with the uploaded document ID
        '''

        if type(request) is not DocumentUploadRequest:
            return None, "Invalid request type. Expected DocumentUploadRequest."
        req = request.fip_format(self.factory_activity)
        response, error = self._upload_document(req)
        
        if response:
            return DocumentUploadResponse(response), error
        return None, error
    

    def download_document(self, request: DocumentDownloadRequest):
        '''
        Downloads a document from an activity in FIP.

        Uses the 'downloadDocument_v2' operation of the FIP Activities service.
        The response can contain either file content (base64 encoded) or a URL.
        
        :param request: DocumentDownloadRequest object with activity and document identifiers
        :return: tuple containing (DocumentDownloadResponse, error) with document content or URL
        '''
    
        if type(request) is not DocumentDownloadRequest:
            return None, "Invalid request type. Expected DocumentDownloadRequest."
        req = request.fip_format()
        response, error = self._download_document(req)
        
        if response:
            return DocumentDownloadResponse(response), error
        return None, error
    
    def list_documents(self, request: DocumentListRequest):
        '''
        Lists all documents associated with an activity in FIP.

        Uses the 'listDocuments' operation of the FIP Activities service.
        
        :param request: DocumentListRequest object with activity identifier
        :return: tuple containing (DocumentListResponse, error) with list of document summaries
        '''
        req = request.fip_format()
        response, error = self._list_documents(req)
        
        if response:
            return DocumentListResponse(response), error
        return None, error
