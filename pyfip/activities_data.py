
class ActivityInfo():
    '''
    Represents the information stored in an activity.
    
    Can be initialized either:
    1. From a zeep response object (zeep_activity parameter)
    2. From keyword arguments to set attributes directly
    
    Example:
        # From zeep response
        activity = ActivityInfo(zeep_response)
        
        # From keyword arguments
        activity = ActivityInfo(matter_fip_id=12345, name="Patent Filing", status="Open")
    '''
    def __init__(self, zeep_activity=None, **kwargs):
        self.matter_fip_id = None
        self.activity_fip_id = None
        self.name = None
        self.status = None
        self.template_code = None
        self.comments = None
        self.date_created = None
        self.parameters = []
        
        if zeep_activity:
            # Parse activity identifier
            #  contains 'matter_number' key in FIPID:number format (matter_fip_id)
            #  contains 'activity_code' key in FIPID:number format (activity_fip_id)
            if hasattr(zeep_activity, 'activity') and zeep_activity.activity:
                activity_id = zeep_activity.activity
                if hasattr(activity_id, 'matterNumber'):
                    self.matter_fip_id = self._extract_fip_id(activity_id.matterNumber['value'])
                
                if hasattr(activity_id, 'activityCode') and activity_id.activityCode:
                    self.activity_fip_id = self._extract_fip_id(activity_id.activityCode['value'])
            
            # Parse other attributes
            if hasattr(zeep_activity, 'name'):
                self.name = zeep_activity.name
            
            if hasattr(zeep_activity, 'status'):
                self.status = zeep_activity.status
            
            if hasattr(zeep_activity, 'templateCode') and zeep_activity.templateCode:
                self.template_code = zeep_activity.templateCode
            
            if hasattr(zeep_activity, 'comments'):
                self.comments = zeep_activity.comments
            
            if hasattr(zeep_activity, 'dateCreated') and zeep_activity.dateCreated:
                self.date_created = zeep_activity.dateCreated
            
            # Parse parameters if present
            if hasattr(zeep_activity, 'parameters') and zeep_activity.parameters:
                for param in zeep_activity.parameters:
                    param_dict = {
                        'name': param.name if hasattr(param, 'name') else None,
                        'value': param.value if hasattr(param, 'value') else None,
                        'displayColumn': param.displayColumn if hasattr(param, 'displayColumn') else None,
                        'standardDataType': param.standardDataType if hasattr(param, 'standardDataType') else None,
                        'customDataType': param.customDataType if hasattr(param, 'customDataType') else None,
                    }
                    self.parameters.append(param_dict)
        
        # Apply keyword arguments to set attributes directly
        if kwargs:
            for key, value in kwargs.items():
                if hasattr(self, key):
                    setattr(self, key, value)
                else:
                    raise AttributeError(f"ActivityInfo has no attribute '{key}'")
    
    @staticmethod
    def _extract_fip_id(fip_id_string):
        '''Extract numeric ID from FIPID:number format'''
        if isinstance(fip_id_string, str) and fip_id_string.startswith('FIPID:'):
            return int(fip_id_string.split(':')[1])
        return fip_id_string
    
    def to_dict(self):
        '''Convert activity info to dictionary'''
        return {
            'matter_number': self.matter_number,
            'matter_fip_id': self.matter_fip_id,
            'activity_code': self.activity_code,
            'activity_fip_id': self.activity_fip_id,
            'name': self.name,
            'status': self.status,
            'template_code': self.template_code,
            'comments': self.comments,
            'date_created': self.date_created,
            'parameters': self.parameters
        }
    
    def __str__(self):
        '''Return single-line string representation of activity'''
        param_count = len(self.parameters)
        return (f"matter_fip_id={self.matter_fip_id}, "
                f"activity_fip_id={self.activity_fip_id}, "
                f"name='{self.name}', "
                f"status='{self.status}', "
                f"template_code='{self.template_code}', "
                f"comments='{self.comments}', "
                f"date_created={self.date_created}, "
                f"parameter_count={param_count}")
    
    def fip_format_create(self):
        '''
        Convert ActivityInfo attributes to zeep-formatted dictionary for create operation.
        
        :return: dictionary with zeep objects suitable for createActivity service calls
        '''

        result = {}
        
        # Add activity identifier if we have the necessary IDs
        if self.matter_fip_id is not None:
            activity_identifier = {}
            result['activity'] = activity_identifier
            activity_identifier['matterNumber'] = f'FIPID:{self.matter_fip_id}'
            
            if self.template_code is not None and self.template_code != '':
                activity_identifier['activityCode'] = self.template_code
            else:
                # Use manual activity creation fields
                # TODO: Need to provide options to provide information for inline tasks
                # for now, we fail if no template code is provided
                return {}            
        
            # Add parameters if present
            if self.parameters:
                params_list = []
                for param in self.parameters:
                    param_obj = {}
                    
                    if param.get('name'):
                        param_obj['name'] = param['name']
                    
                    if param.get('value'):
                        param_obj['value'] = param['value']
                    
                    if param.get('displayColumn') is not None:
                        param_obj['displayColumn'] = param['displayColumn']
                    
                    if param.get('standardDataType'):
                        param_obj['standardDataType'] = param['standardDataType']
                    
                    if param.get('customDataType'):
                        param_obj['customDataType'] = param['customDataType']
                    
                    params_list.append(param_obj)
            
                result['parameters'] = params_list
        
        return result

    def fip_format_update(self):
        '''
        Convert ActivityInfo attributes to zeep-formatted dictionary for update (edit) operation.
        
        :return: dictionary with zeep objects suitable for updateActivity service calls
        '''

        result = {}
        
        # Add activity identifier if we have the necessary IDs
        if self.matter_fip_id is not None:
            activity_identifier = {}
            result['activity'] = activity_identifier
            activity_identifier['matterNumber'] = f'FIPID:{self.matter_fip_id}'
            activity_identifier['activityCode'] = f'FIPID:{self.activity_fip_id}'
        
            if self.name is not None:
                result['name'] = self.name
            
            if self.status is not None:
                result['status'] = self.status

            if self.comments is not None:
                result['comments'] = self.comments

            # Add parameters if present
            if self.parameters:
                params_list = []
                for param in self.parameters:
                    param_obj = {}
                    
                    if param.get('name'):
                        param_obj['name'] = param['name']
                    
                    if param.get('value'):
                        param_obj['value'] = param['value']
                    
                    if param.get('displayColumn') is not None:
                        param_obj['displayColumn'] = param['displayColumn']
                    
                    if param.get('standardDataType'):
                        param_obj['standardDataType'] = param['standardDataType']
                    
                    if param.get('customDataType'):
                        param_obj['customDataType'] = param['customDataType']
                    
                    params_list.append(param_obj)
            
                result['parameters'] = params_list
        
        return result
