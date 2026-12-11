"""
Data classes for representing FIP Contacts Service profile information.

These classes represent the personDetails and orgDetails complex types
used in Contacts service operations. They provide Pythonic attribute access to
data elements.

Each class includes a fip_format() method that converts the object to a dictionary
format suitable for use with the zeep library to make FIP service calls (e.g., create, update).
"""

from typing import Optional, List, Dict, Any


class Phone:
    """
    Represents a phone number with optional extension.
    
    Attributes:
        number: Phone number string
        extension: Phone extension string

    Use fip_format() to convert to dictionary format for FIP service calls.
    Use from_zeep() to create a Phone instance from a zeep object or dictionary.
    """
    
    def __init__(self, number: Optional[str] = None, extension: Optional[str] = None):
        self.number = number
        self.extension = extension
    
    @classmethod
    def from_zeep(cls, data: Any) -> Optional['Phone']:
        """Create Phone instance from zeep object or dictionary."""
        if data is None:
            return None
        
        if isinstance(data, dict):
            number = data.get('number')
            extension = data.get('extension')
        else:
            number = getattr(data, 'number', None)
            extension = getattr(data, 'extension', None)
        
        return cls(number=number, extension=extension)
    
    def fip_format(self) -> Dict[str, Any]:
        """Convert to dictionary format for FIP service calls."""
        result = {}
        if self.number is not None:
            result['number'] = self.number
        if self.extension is not None:
            result['extension'] = self.extension
        return result


class Address:
    """
    Represents a contact address with phone and email information.
    
    Attributes:
        address1: First line of street address
        address2: Second line of street address
        address3: Third line of street address
        city: City name
        state: State/province code
        postal_code: Postal/ZIP code
        country: Two-letter ISO country code
        email: Email address
        fax: Fax number
        secondary_fax: Secondary fax number
        primary_phone: Primary phone (Phone object)
        secondary_phone: Secondary phone (Phone object)

    Use fip_format() to convert to dictionary format for FIP service calls.
    Use from_zeep() to create an Address instance from a zeep object or dictionary.
    """
    
    def __init__(
        self,
        address1: Optional[str] = None,
        address2: Optional[str] = None,
        address3: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        postal_code: Optional[str] = None,
        country: Optional[str] = None,
        email: Optional[str] = None,
        fax: Optional[str] = None,
        secondary_fax: Optional[str] = None,
        primary_phone: Optional[Phone] = None,
        secondary_phone: Optional[Phone] = None,
    ):
        self.address1 = address1
        self.address2 = address2
        self.address3 = address3
        self.city = city
        self.state = state
        self.postal_code = postal_code
        self.country = country
        self.email = email
        self.fax = fax
        self.secondary_fax = secondary_fax
        self.primary_phone = primary_phone
        self.secondary_phone = secondary_phone
    
    @classmethod
    def from_zeep(cls, data: Any) -> Optional['Address']:
        """Create Address instance from zeep object or dictionary."""
        if data is None:
            return None
        
        def get_val(key):
            if isinstance(data, dict):
                return data.get(key)
            return getattr(data, key, None)
        
        return cls(
            address1=get_val('address1'),
            address2=get_val('address2'),
            address3=get_val('address3'),
            city=get_val('city'),
            state=get_val('state'),
            postal_code=get_val('postalCode'),
            country=get_val('country'),
            email=get_val('email'),
            fax=get_val('fax'),
            secondary_fax=get_val('secondaryFax'),
            primary_phone=Phone.from_zeep(get_val('primaryPhone')),
            secondary_phone=Phone.from_zeep(get_val('secondaryPhone'))
        )
    
    def fip_format(self) -> Dict[str, Any]:
        """Convert to dictionary format for FIP service calls."""
        result = {}
        if self.address1 is not None:
            result['address1'] = self.address1
        if self.address2 is not None:
            result['address2'] = self.address2
        if self.address3 is not None:
            result['address3'] = self.address3
        if self.city is not None:
            result['city'] = self.city
        if self.state is not None:
            result['state'] = self.state
        if self.postal_code is not None:
            result['postalCode'] = self.postal_code
        if self.country is not None:
            result['country'] = self.country
        if self.email is not None:
            result['email'] = self.email
        if self.fax is not None:
            result['fax'] = self.fax
        if self.secondary_fax is not None:
            result['secondaryFax'] = self.secondary_fax
        if self.primary_phone is not None:
            result['primaryPhone'] = self.primary_phone.fip_format()
        if self.secondary_phone is not None:
            result['secondaryPhone'] = self.secondary_phone.fip_format()
        return result


class ContactCustomField:
    """
    Represents a custom field for contacts.
    
    Attributes:
        name: Custom field name (required)
        value: Custom field value (required)

    Use fip_format() to convert to dictionary format for FIP service calls.
    Use from_zeep() to create a ContactCustomField instance from a zeep object or dictionary.
    """
    
    def __init__(self, name: str, value: str):
        self.name = name
        self.value = value
    
    @classmethod
    def from_zeep(cls, data: Any) -> Optional['ContactCustomField']:
        """Create ContactCustomField instance from zeep object or dictionary."""
        if data is None:
            return None
        
        if isinstance(data, dict):
            name = data.get('name')
            value = data.get('value')
        else:
            name = getattr(data, 'name', None)
            value = getattr(data, 'value', None)
        
        if name and value:
            return cls(name=name, value=value)
        return None
    
    def fip_format(self) -> Dict[str, str]:
        """Convert to dictionary format for FIP service calls."""
        return {
            'name': self.name,
            'value': self.value
        }


class PersonDetails:
    """
    Represents personDetails_v3 structure for FIP Person records.
    
    This class includes all fields from personDetails_v2 plus custom fields.
    
    Required fields:
        first_name: Person's first name
        citizenship: Two-letter ISO country code
        work_address: Work address with required email
        subject_to_export_control: Export control flag (default: False)
        send_email_to_foundation_ip: Send emails to FIP (default: True)
        send_email_to_work: Send emails to work address (default: True)
        send_email_to_home: Send emails to home address (default: False)
        receive_email_report_outs: Receive email report outs (default: False)
    
    Optional fields:
        salutation: Salutation (Mr., Ms., Dr., etc.)
        last_name: Person's last name
        middle_name: Person's middle name
        name_suffix: Name suffix (Jr., Sr., III, etc.)
        nick_name: Nickname or initials
        title: Job title
        cell_phone: Cell phone number
        pager: Pager number
        timekeeper_no: Timekeeper number (for host org members)
        bill_approver: Bill approver flag (for host org members)
        registration_no: Registration number
        notes: Additional notes
        home_address: Home address
        mailing_address: Mailing address
        custom_field: List of custom fields

    Use fip_format() to convert to dictionary format for FIP service calls.
    Use from_zeep() to create a PersonDetails instance from a zeep object or dictionary.
    """
    
    def __init__(
        self,
        # Required fields
        first_name: str,
        citizenship: str,
        work_address: Address,
        subject_to_export_control: bool = False,
        send_email_to_foundation_ip: bool = True,
        send_email_to_work: bool = True,
        send_email_to_home: bool = False,
        receive_email_report_outs: bool = False,
        # Optional fields
        salutation: Optional[str] = None,
        last_name: Optional[str] = None,
        middle_name: Optional[str] = None,
        name_suffix: Optional[str] = None,
        nick_name: Optional[str] = None,
        title: Optional[str] = None,
        cell_phone: Optional[str] = None,
        pager: Optional[str] = None,
        timekeeper_no: Optional[int] = None,
        bill_approver: Optional[bool] = None,
        registration_no: Optional[str] = None,
        notes: Optional[str] = None,
        home_address: Optional[Address] = None,
        mailing_address: Optional[Address] = None,
        custom_field: Optional[List[ContactCustomField]] = None,
    ):
        # Required fields
        self.first_name = first_name
        self.citizenship = citizenship
        self.work_address = work_address
        self.subject_to_export_control = subject_to_export_control
        self.send_email_to_foundation_ip = send_email_to_foundation_ip
        self.send_email_to_work = send_email_to_work
        self.send_email_to_home = send_email_to_home
        self.receive_email_report_outs = receive_email_report_outs
        
        # Optional fields
        self.salutation = salutation
        self.last_name = last_name
        self.middle_name = middle_name
        self.name_suffix = name_suffix
        self.nick_name = nick_name
        self.title = title
        self.cell_phone = cell_phone
        self.pager = pager
        self.timekeeper_no = timekeeper_no
        self.bill_approver = bill_approver
        self.registration_no = registration_no
        self.notes = notes
        self.home_address = home_address
        self.mailing_address = mailing_address
        self.custom_field = custom_field or []
    
    @classmethod
    def from_zeep(cls, data: Any) -> Optional['PersonDetails']:
        """Create PersonDetails instance from zeep object or dictionary."""
        if data is None:
            return None
        
        def get_val(key, default=None):
            if isinstance(data, dict):
                return data.get(key, default)
            return getattr(data, key, default)
        
        # Parse required fields
        first_name = get_val('firstName')
        citizenship = get_val('citizenship')
        work_address_data = get_val('workAddress')
        
        if not first_name or not citizenship or not work_address_data:
            return None
        
        work_address = Address.from_zeep(work_address_data)
        if work_address is None:
            return None
        
        # Parse optional addresses
        home_address = Address.from_zeep(get_val('homeAddress'))
        mailing_address = Address.from_zeep(get_val('mailingAddress'))
        
        # Parse custom fields
        custom_field_data = get_val('customField')
        custom_fields = []
        if custom_field_data:
            if isinstance(custom_field_data, list):
                for cf_data in custom_field_data:
                    cf = ContactCustomField.from_zeep(cf_data)
                    if cf:
                        custom_fields.append(cf)
        
        return cls(
            first_name=first_name,
            citizenship=citizenship,
            work_address=work_address,
            subject_to_export_control=get_val('subjectToExportControl', False),
            send_email_to_foundation_ip=get_val('sendEmailToFoundationIP', True),
            send_email_to_work=get_val('sendEmailToWork', True),
            send_email_to_home=get_val('sendEmailToHome', False),
            receive_email_report_outs=get_val('receiveEmailReportOuts', False),
            salutation=get_val('salutation'),
            last_name=get_val('lastName'),
            middle_name=get_val('middleName'),
            name_suffix=get_val('nameSuffix'),
            nick_name=get_val('nickName'),
            title=get_val('title'),
            cell_phone=get_val('cellPhone'),
            pager=get_val('pager'),
            timekeeper_no=get_val('timekeeperNo'),
            bill_approver=get_val('billApprover'),
            registration_no=get_val('registrationNo'),
            notes=get_val('notes'),
            home_address=home_address,
            mailing_address=mailing_address,
            custom_field=custom_fields if custom_fields else None
        )
    
    def fip_format(self) -> Dict[str, Any]:
        """
        Convert to dictionary format for FIP service calls.
        
        Returns a dictionary compatible with zeep for createPerson_v3 
        and updatePersonDetails_v3 operations. Only includes non-None values
        for optional fields.
        """
        result = {
            'firstName': self.first_name,
            'citizenship': self.citizenship,
            'workAddress': self.work_address.fip_format(),
            'subjectToExportControl': self.subject_to_export_control,
            'sendEmailToFoundationIP': self.send_email_to_foundation_ip,
            'sendEmailToWork': self.send_email_to_work,
            'sendEmailToHome': self.send_email_to_home,
            'receiveEmailReportOuts': self.receive_email_report_outs,
        }
        
        # Add optional fields only if they have values
        if self.salutation is not None:
            result['salutation'] = self.salutation
        if self.last_name is not None:
            result['lastName'] = self.last_name
        if self.middle_name is not None:
            result['middleName'] = self.middle_name
        if self.name_suffix is not None:
            result['nameSuffix'] = self.name_suffix
        if self.nick_name is not None:
            result['nickName'] = self.nick_name
        if self.title is not None:
            result['title'] = self.title
        if self.cell_phone is not None:
            result['cellPhone'] = self.cell_phone
        if self.pager is not None:
            result['pager'] = self.pager
        if self.timekeeper_no is not None:
            result['timekeeperNo'] = self.timekeeper_no
        if self.bill_approver is not None:
            result['billApprover'] = self.bill_approver
        if self.registration_no is not None:
            result['registrationNo'] = self.registration_no
        if self.notes is not None:
            result['notes'] = self.notes
        if self.home_address is not None:
            result['homeAddress'] = self.home_address.fip_format()
        if self.mailing_address is not None:
            result['mailingAddress'] = self.mailing_address.fip_format()
        
        # Add custom fields (only non-None values)
        if self.custom_field:
            result['customField'] = [
                cf.fip_format() for cf in self.custom_field 
                if cf.value is not None
            ]
        
        return result


class OrgDetails:
    """
    Represents orgDetails_v3 structure for FIP Organization records.
    
    This class includes all fields from orgDetails_v2 plus custom fields.
    
    Required fields:
        name: Organization name
        org_type: Organization type (default: "CORPORATION")
        incorporated: Incorporation status (default: True)
        entity_status: Entity status (default: "Large")
    
    Optional fields:
        short_name: Short name or abbreviation
        country_of_incorporation: Two-letter ISO country code
        state_of_incorporation: State/province name
        primary_address: Primary address
        secondary_address: Secondary address
        cost_center: Cost center code
        ledger_number: Ledger number
        cpa_client_number: CPA client number
        pto_deposit_acct: USPTO deposit account number
        web_url: Organization website URL
        contact_name: Contact person name
        notes: Additional notes
        custom_field: List of custom fields

    Use fip_format() to convert to dictionary format for FIP service calls.
    Use from_zeep() to create an OrgDetails instance from a zeep object or dictionary.
    """
    
    def __init__(
        self,
        # Required fields
        name: str,
        org_type: str = "CORPORATION",
        incorporated: bool = True,
        entity_status: str = "Large",
        # Optional fields
        short_name: Optional[str] = None,
        country_of_incorporation: Optional[str] = None,
        state_of_incorporation: Optional[str] = None,
        primary_address: Optional[Address] = None,
        secondary_address: Optional[Address] = None,
        cost_center: Optional[str] = None,
        ledger_number: Optional[str] = None,
        cpa_client_number: Optional[str] = None,
        pto_deposit_acct: Optional[str] = None,
        web_url: Optional[str] = None,
        contact_name: Optional[str] = None,
        notes: Optional[str] = None,
        custom_field: Optional[List[ContactCustomField]] = None,
    ):
        # Required fields
        self.name = name
        self.org_type = org_type
        self.incorporated = incorporated
        self.entity_status = entity_status
        
        # Optional fields
        self.short_name = short_name
        self.country_of_incorporation = country_of_incorporation
        self.state_of_incorporation = state_of_incorporation
        self.primary_address = primary_address
        self.secondary_address = secondary_address
        self.cost_center = cost_center
        self.ledger_number = ledger_number
        self.cpa_client_number = cpa_client_number
        self.pto_deposit_acct = pto_deposit_acct
        self.web_url = web_url
        self.contact_name = contact_name
        self.notes = notes
        self.custom_field = custom_field or []
    
    @classmethod
    def from_zeep(cls, data: Any) -> Optional['OrgDetails']:
        """Create OrgDetails instance from zeep object or dictionary."""
        if data is None:
            return None
        
        def get_val(key, default=None):
            if isinstance(data, dict):
                return data.get(key, default)
            return getattr(data, key, default)
        
        # Parse required field
        name = get_val('name')
        if not name:
            return None
        
        # Parse optional addresses
        primary_address = Address.from_zeep(get_val('primaryAddress'))
        secondary_address = Address.from_zeep(get_val('secondaryAddress'))
        
        # Parse custom fields
        custom_field_data = get_val('customField')
        custom_fields = []
        if custom_field_data:
            if isinstance(custom_field_data, list):
                for cf_data in custom_field_data:
                    cf = ContactCustomField.from_zeep(cf_data)
                    if cf:
                        custom_fields.append(cf)
        
        return cls(
            name=name,
            org_type=get_val('orgType', 'CORPORATION'),
            incorporated=get_val('incorporated', True),
            entity_status=get_val('entityStatus', 'Large'),
            short_name=get_val('shortName'),
            country_of_incorporation=get_val('countryOfIncorporation'),
            state_of_incorporation=get_val('stateOfIncorporation'),
            primary_address=primary_address,
            secondary_address=secondary_address,
            cost_center=get_val('costCenter'),
            ledger_number=get_val('ledgerNumber'),
            cpa_client_number=get_val('CPAClientNumber'),
            pto_deposit_acct=get_val('PTODepositAcct'),
            web_url=get_val('webURL'),
            contact_name=get_val('contactName'),
            notes=get_val('notes'),
            custom_field=custom_fields if custom_fields else None
        )
    
    def fip_format(self) -> Dict[str, Any]:
        """
        Convert to dictionary format for FIP service calls.
        
        Returns a dictionary compatible with zeep for createOrg_v3 
        and updateOrgDetails_v3 operations. Only includes non-None values
        for optional fields.
        """
        result = {
            'name': self.name,
            'orgType': self.org_type,
            'incorporated': self.incorporated,
            'entityStatus': self.entity_status,
        }
        
        # Add optional fields only if they have values
        if self.short_name is not None:
            result['shortName'] = self.short_name
        if self.country_of_incorporation is not None:
            result['countryOfIncorporation'] = self.country_of_incorporation
        if self.state_of_incorporation is not None:
            result['stateOfIncorporation'] = self.state_of_incorporation
        if self.primary_address is not None:
            result['primaryAddress'] = self.primary_address.fip_format()
        if self.secondary_address is not None:
            result['secondaryAddress'] = self.secondary_address.fip_format()
        if self.cost_center is not None:
            result['costCenter'] = self.cost_center
        if self.ledger_number is not None:
            result['ledgerNumber'] = self.ledger_number
        if self.cpa_client_number is not None:
            result['CPAClientNumber'] = self.cpa_client_number
        if self.pto_deposit_acct is not None:
            result['PTODepositAcct'] = self.pto_deposit_acct
        if self.web_url is not None:
            result['webURL'] = self.web_url
        if self.contact_name is not None:
            result['contactName'] = self.contact_name
        if self.notes is not None:
            result['notes'] = self.notes
        
        # Add custom fields (only non-None values)
        if self.custom_field:
            result['customField'] = [
                cf.fip_format() for cf in self.custom_field 
                if cf.value is not None
            ]
        
        return result


class OrgMembership:
    """
    Represents orgMembership_v2 structure for organization membership.
    
    Models a contact's role within a particular organization.
    
    Attributes:
        org_identifier: Organization identifier (FIPID:#value# or external identifier)
        role_in_org: Role name as preset in FIP for the group type

    Use fip_format() to convert to dictionary format for FIP service calls.
    Use from_zeep() to create an OrgMembership instance from a zeep object or dictionary.
    """
    
    def __init__(self, org_identifier: str, role_in_org: str):
        self.org_identifier = org_identifier
        self.role_in_org = role_in_org
    
    @classmethod
    def from_zeep(cls, data: Any) -> Optional['OrgMembership']:
        """Create OrgMembership instance from zeep object or dictionary."""
        if data is None:
            return None
        
        if isinstance(data, dict):
            org_identifier = data.get('orgIdentifier')
            role_in_org = data.get('roleInOrg')
        else:
            org_identifier = getattr(data, 'orgIdentifier', None)
            role_in_org = getattr(data, 'roleInOrg', None)
        
        if org_identifier and role_in_org:
            return cls(org_identifier=org_identifier, role_in_org=role_in_org)
        return None
    
    def fip_format(self) -> Dict[str, str]:
        """Convert to dictionary format for FIP service calls."""
        return {
            'orgIdentifier': self.org_identifier,
            'roleInOrg': self.role_in_org
        }


class PersonData:
    """
    Represents personData_v3 structure for FIP Person records.
    
    Complete person data structure including details and metadata.
    Used for createPerson_v3 and findPerson_v3 operations.
    
    Required fields:
        person_details: PersonDetails object with all person information
    
    Optional fields:
        external_identifier: External identifier for the person
        member_of: OrgMembership object defining parent org and role
        registration_mode: Registration mode (default: "NOACCESS")
            Valid values: "NOACCESS", "READONLY", "READWRITE", etc.

    Use fip_format() to convert to dictionary format for FIP service calls.
    Use from_zeep() to create a PersonData instance from a zeep object or dictionary.
    """
    
    def __init__(
        self,
        person_details: PersonDetails,
        external_identifier: Optional[str] = None,
        member_of: Optional[OrgMembership] = None,
        registration_mode: str = "NOACCESS",
    ):
        self.person_details = person_details
        self.external_identifier = external_identifier
        self.member_of = member_of
        self.registration_mode = registration_mode
    
    @classmethod
    def from_zeep(cls, data: Any) -> Optional['PersonData']:
        """Create PersonData instance from zeep object or dictionary."""
        if data is None:
            return None
        
        def get_val(key, default=None):
            if isinstance(data, dict):
                return data.get(key, default)
            return getattr(data, key, default)
        
        # Parse person details
        person_details_data = get_val('personDetails')
        person_details = PersonDetails.from_zeep(person_details_data)
        
        if person_details is None:
            return None
        
        # Parse optional fields
        external_identifier = get_val('externalIdentifier')
        member_of = OrgMembership.from_zeep(get_val('memberOf'))
        registration_mode = get_val('registrationMode', 'NOACCESS')
        
        return cls(
            person_details=person_details,
            external_identifier=external_identifier,
            member_of=member_of,
            registration_mode=registration_mode
        )
    
    def fip_format(self) -> Dict[str, Any]:
        """
        Convert to dictionary format for FIP service calls.
        
        Returns a dictionary compatible with zeep for createPerson_v3 operations.
        Only includes non-None values for optional fields.
        """
        result = {
            'personDetails': self.person_details.fip_format(),
        }
        
        if self.external_identifier is not None:
            result['externalIdentifier'] = self.external_identifier
        
        if self.member_of is not None:
            result['memberOf'] = self.member_of.fip_format()
        
        if self.registration_mode is not None:
            result['registrationMode'] = self.registration_mode
        
        return result


class OrgData:
    """
    Represents orgData_v3 structure for FIP Organization records.
    
    Complete organization data structure including details and metadata.
    Used for createOrg_v3 and findOrg_v3 operations.
    
    Required fields:
        org_details: OrgDetails object with all organization information
        group_type: Group type classification (default: "Organization")
    
    Optional fields:
        org_contact_identifier: Organization's contact identifier (FIPID: or external)
        member_of: OrgMembership object defining parent org and role
        default_role_in_matters: Default role for matters (only for internal orgs)

    Use fip_format() to convert to dictionary format for FIP service calls.
    Use from_zeep() to create an OrgData instance from a zeep object or dictionary.
    """
    
    def __init__(
        self,
        org_details: OrgDetails,
        group_type: str = "Organization",
        org_contact_identifier: Optional[str] = None,
        member_of: Optional[OrgMembership] = None,
        default_role_in_matters: Optional[str] = None,
    ):
        self.org_details = org_details
        self.group_type = group_type
        self.org_contact_identifier = org_contact_identifier
        self.member_of = member_of
        self.default_role_in_matters = default_role_in_matters
    
    @classmethod
    def from_zeep(cls, data: Any) -> Optional['OrgData']:
        """Create OrgData instance from zeep object or dictionary."""
        if data is None:
            return None
        
        def get_val(key, default=None):
            if isinstance(data, dict):
                return data.get(key, default)
            return getattr(data, key, default)
        
        # Parse org details
        org_details_data = get_val('orgDetails')
        org_details = OrgDetails.from_zeep(org_details_data)
        
        if org_details is None:
            return None
        
        # Parse optional fields
        group_type = get_val('groupType', 'Organization')
        org_contact_identifier = get_val('orgContactIdentifier')
        member_of = OrgMembership.from_zeep(get_val('memberOf'))
        default_role_in_matters = get_val('defaultRoleInMatters')
        
        return cls(
            org_details=org_details,
            group_type=group_type,
            org_contact_identifier=org_contact_identifier,
            member_of=member_of,
            default_role_in_matters=default_role_in_matters
        )
    
    def fip_format(self) -> Dict[str, Any]:
        """
        Convert to dictionary format for FIP service calls.
        
        Returns a dictionary compatible with zeep for createOrg_v3 operations.
        Only includes non-None values for optional fields.
        """
        result = {
            'orgDetails': self.org_details.fip_format(),
            'groupType': self.group_type,
        }
        
        if self.org_contact_identifier is not None:
            result['orgContactIdentifier'] = self.org_contact_identifier
        
        if self.member_of is not None:
            result['memberOf'] = self.member_of.fip_format()
        
        if self.default_role_in_matters is not None:
            result['defaultRoleInMatters'] = self.default_role_in_matters
        
        return result
