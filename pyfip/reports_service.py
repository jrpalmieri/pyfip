from .fipwsclient import FipWebServiceClient

"""
Reports Web Service

FIP WS Summary: https://webservices.foundationip.com/FIPWebServices/services?wsdl

Reports Service:
-----------------
Endpoint address: https://webservices.foundationip.com/FIPWebServices/services/Reports
WSDL : https://webservices.foundationip.com/FIPWebServices/services/Reports?wsdl
Target namespace: http://cpaglobal.com/foundationIP/webservices/reportsservice

Available Methods (ReportsPortType):
-------------------------------------
runReport
getReportResults

Response Formats:
-----------------

runReportResponse:
{
    'reportToken': '<report-token-value-here>',
    'reportStatus': {
        'status': 'Executing',
        'errorMessage': []
    },
    'resultFile': None
}

getReportResultsResponse:
{
    'reportToken': '<report-token-value-here>',
    'reportStatus': {
        'status': 'Completed',
        'errorMessage': []
    },
    'resultFile': {
        'filename': '<REPORT_NAME>.csv',
        'document': b'<REPORT_DATA>'
    }
}

Parameter Enums:
----------------

Status:
- Executing
- Completed
- Busy
- Error
- MissingInputs
- NotStarted
- UnknownReport

OutputFormat:
- CSV
- PDF
- XLS
- JSON
- XML
- HTML
- TabDelimited

Parameter:
- complex type, see wsdl definition

Note: wsdl indicates that the report data is base64 encoded.  However, the actual data returned 
is not base64 encoded.

"""

# Define the WSDL URL for the Reports service for use by the zeep client
REPORTS_WSDL = 'https://webservices.foundationip.com/FIPWebServices/services/Reports?wsdl'


class ReportRunRequest:
    '''
    Class to represent a ReportRunRequest for the ReportsService.

    Attributes:
    - report_fip_id (int): The fip_id of the report to run.
    - output_format (str): The desired output format of the report.  Valid formats are CSV, PDF, XLS, JSON, XML, HTML, TabDelimited.
    - parameters (list): A list of parameters for the report.
    - preview_report (bool): Flag to indicate if a preview of the report is requested.  Default is False
    '''

    def __init__(self, report_fip_id, output_format, parameters=None, preview_report=False):
        self.report_fip_id = report_fip_id
        self.output_format = output_format
        self.parameters = parameters
        self.preview_report = preview_report

    def fip_format(self):
        '''Generates the dictionary structure expected by the FIP ReportsService.'''
        output_dict = {
            'reportIdentifier': f"FIPID:{self.report_fip_id}",
            'outputFormat': self.output_format,
            'previewReport': self.preview_report
        }
        if self.parameters:
            output_dict['parameters'] = self.parameters

        return output_dict


class ReportRunResponse:
    '''
    Class to represent a RunReportResponse from the ReportsService.

    Attributes:
    - report_token (str): The token of the report that was run.  Only present if report is not completed.
    - report_status (str): The status of the report run.
    - error_message (list): A list of error messages, if any.
    - result_filename (str): The filename of the report file, if completed.
    - result_filebytes (bytes): A byte string with the report file contents, if completed.
    '''

    def __init__(self, zeep_response):
        self.report_token = zeep_response.reportToken if hasattr(zeep_response, 'reportToken') else None
        status_obj = zeep_response.reportStatus if hasattr(zeep_response, 'reportStatus') else None
        self.report_status = status_obj.status if hasattr(status_obj, 'status') else None
        self.error_message = status_obj.errorMessage if hasattr(status_obj, 'errorMessage') else None
        result_file = zeep_response.resultFile if hasattr(zeep_response, 'resultFile') else None
        self.result_filename = result_file.filename if result_file and hasattr(result_file, 'filename') else None
        document_bytes = result_file.document if result_file and hasattr(result_file, 'document') else None
        # note: the wsdl indicates that the report data is base64 encoded.  However, the actual data returned is not base64 encoded.
        if document_bytes:
            self.result_filebytes = document_bytes
        else:
            self.result_filebytes = None

    
class GetReportResultsRequest:
    '''
    Class to represent a GetReportResultsRequest for the ReportsService.

    Attributes:
    - report_token (str): The token of the report to retrieve results for.
    - output_format (str): The desired output format of the report results.  Valid formats are CSV, PDF, XLS, JSON, XML, HTML, TabDelimited.
    - parameters (list): A list of parameters for the report results.
    '''

    def __init__(self, report_token, output_format, parameters=None):
        self.report_token = report_token
        self.output_format = output_format
        self.parameters = parameters

    def fip_format(self):
        '''Generates the dictionary structure expected by the FIP ReportsService.'''
        output_dict = {
            'reportToken': self.report_token,
            'outputFormat': self.output_format
        }

        if self.parameters:
            output_dict['parameters'] = self.parameters

        return output_dict


class GetReportResultsResponse:
    '''
    Class to represent a GetReportResultsResponse from the ReportsService.

    Attributes:
    - report_token (str): The token of the report that was run.  Only present if report is not completed.
    - report_status (str): The status of the report run.
    - error_message (list): A list of error messages, if any.
    - result_filename (str): The filename of the report file, if completed.
    - result_filebytes (bytes): A byte string with the report file contents, if completed.
    '''

    def __init__(self, zeep_response):
        self.report_token = zeep_response.reportToken if hasattr(zeep_response, 'reportToken') else None
        status_obj = zeep_response.reportStatus if hasattr(zeep_response, 'reportStatus') else None
        self.report_status = status_obj.status if hasattr(status_obj, 'status') else None
        self.error_message = status_obj.errorMessage if hasattr(status_obj, 'errorMessage') else None
        result_file = zeep_response.resultFile if hasattr(zeep_response, 'resultFile') else None
        self.result_filename = result_file.filename if result_file and hasattr(result_file, 'filename') else None
        document_bytes = result_file.document if result_file and hasattr(result_file, 'document') else None
        # note: the wsdl indicates that the report data is base64 encoded.  However, the actual data returned is not base64 encoded.
        if document_bytes:
            self.result_filebytes = document_bytes
        else:
            self.result_filebytes = None


class ReportsService(FipWebServiceClient):
    '''
    Class that provides access to the FIP Reports Web Service.  Returns a client object that can be used 
    to call service methods to make requests to the Reports service.
    
    Public Methods:
    - run_report: Submits a report run request to the FIP Reports service.
    - get_report_results: Retrieves the results of a previously run report.
    - set_auth_token (inherited from FipWebServiceClient): Sets the authentication token for FIP services.

    Method naming: FIP Web Services operations are exposed as Python-style snake_case
    methods (for example, the FIP 'runReport' operation is called with run_report()).
    The original camelCase names appear only where the FIP operation itself is meant:
    the service_call() strings and docstrings that describe the FIP operation.

    Constructor Parameters:
    - pfx_file (str): Path to the PFX file for authentication.
    - pfx_pswd (str): Password for the PFX file.
    - auth_token (str, optional): Authentication token for FIP services.  Can be set later using set_auth_token().

    Private methods are indicated by leading "_" and are not intended to be called directly.

    '''

    def __init__(self, pfx_file, pfx_pswd, auth_token=None):
        super().__init__(wsdl=REPORTS_WSDL, pfx_file=pfx_file, pfx_pswd=pfx_pswd, auth_token=auth_token)

    def run_report(self, request):
        '''
        Submits a report run request to the FIP Reports service.

        :param request: a ReportRunRequest object with report details.
        :return: tuple (response, error).  Response is a ReportRunResponse object, error is None or an error message.
        '''

        if not isinstance(request, ReportRunRequest):
            err = "ERROR - Invalid request type. Expected ReportRunRequest object."
            return None, err

        req = request.fip_format() 
        response, error = self._run_report(req)

        if response:
            return ReportRunResponse(response), error
        
        return None, error


    def get_report_results(self, request):
        '''
        Retrieves the results of a previously run report.  Request must include 
        the report token obtained from a prior run_report() call.  If the results are ready,
        the response will be a GetReportResultsResponse object that includes the bytes for the report file.
        If the results are not ready, the GetReportResultsResponse object will report the report status.
       
        :param request: a GetReportResultsRequest object with report token and details.
        :return: tuple (response, error).  Response is a GetReportResultsResponse object, error is None or an error message.
        '''
        if not isinstance(request, GetReportResultsRequest):
            err = "ERROR - Invalid request type. Expected GetReportResultsRequest object."
            return None, err
        
        req = request.fip_format()

        response, error = self._get_report_results(req)

        if response:
            return GetReportResultsResponse(response), error

        return None, error

    # internal methods to handle service calls
    
    def _run_report(self, raw_request):
        '''
        Internal method to handle the runReport service call.
        
        :param raw_request: a dictionary with report details.
        :return: tuple (response, error).  Response is a dict with report run details, error is None or an error message.
        '''
        response, error = self.service_call('runReport', raw_request)
        return response, error

    def _get_report_results(self, raw_request):
        '''
        Internal method to handle the getReportResults service call.
        
        :param raw_request: a dictionary with report token and details.
        :return: tuple (response, error).  Response is a dict with report results, error is None or an error message.
        '''
        response, error = self.service_call('getReportResults', raw_request)
        return response, error
