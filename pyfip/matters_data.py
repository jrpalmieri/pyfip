"""
Data classes for representing FIP Matters Service information.

These classes represent the matter data structures used in Matters service operations. 
They provide Pythonic attribute access to data elements.

Each class includes a fip_format() method that converts the object to a dictionary
format suitable for use with the zeep library to make FIP service calls (e.g., create, update).
"""

from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from datetime import date


class MatterCustomField:
    """
    Represents a custom field for matters.
    
    Attributes:
        name: Custom field name (required)
        value: Custom field value (required)

    Use fip_format() to convert to dictionary format for FIP service calls.
    Use from_zeep() to create a MatterCustomField instance from a zeep object or dictionary.
    """
    
    def __init__(self, name: str, value: str):
        self.name = name
        self.value = value
    
    @classmethod
    def from_zeep(cls, data: Any) -> Optional['MatterCustomField']:
        """Create MatterCustomField instance from zeep object or dictionary."""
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


class MatterAttribute:
    """
    Represents a matter attribute.
    
    Attributes:
        name: Attribute name (required)
        value: Attribute value (required)

    Use fip_format() to convert to dictionary format for FIP service calls.
    Use from_zeep() to create a MatterAttribute instance from a zeep object or dictionary.
    """
    
    def __init__(self, name: str, value: str):
        self.name = name
        self.value = value
    
    @classmethod
    def from_zeep(cls, data: Any) -> Optional['MatterAttribute']:
        """Create MatterAttribute instance from zeep object or dictionary."""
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


class MatterData(ABC):
    """
    Abstract base class for FIP Matter records.
    
    This is the base class for all matter types (PatentMatter, InventionMatter, etc.).
    All fields are optional (minOccurs=0 in schema).
    
    Common fields for all matter types:
        title: Matter title
        stage: Matter stage (matterEnums:matterStage)
        country: Country code (ISO two-letter code)
        abstract_text: Abstract text
        other_info: Other information
        date_filed: Date filed
        date_purchased: Date purchased
        application_number: Application number (longIpNumber type)
        file_number: File number
        contract_number: Contract number
        matter_mgmt_number: Matter management number
        confirmation_number: Confirmation number
        billable: Billable flag (default: True)
        external_matter: External matter flag
        disable_auto_awards: Disable auto awards flag
        has_counterpart_filing_rights: Has counterpart filing rights (default: True)
        deleted: Deleted flag
        custom_status: Custom status (FIP ID)
        stage_description: Stage description
        matter_type_description: Matter type description
        country_name: Country name
        fip_id: FIP ID of the matter
        custom_fields: List of custom fields
        attributes: List of matter attributes

    Subclasses must implement:
        - from_zeep(): Create instance from zeep object
        - _get_matter_type(): Return the matter type string

    Use fip_format() to convert to dictionary format for FIP service calls.
    """
    
    def __init__(
        self,
        title: Optional[str] = None,
        stage: Optional[str] = None,
        country: Optional[str] = None,
        abstract_text: Optional[str] = None,
        other_info: Optional[str] = None,
        date_filed: Optional[date] = None,
        date_purchased: Optional[date] = None,
        application_number: Optional[str] = None,
        file_number: Optional[str] = None,
        contract_number: Optional[str] = None,
        matter_mgmt_number: Optional[str] = None,
        confirmation_number: Optional[str] = None,
        billable: Optional[bool] = None,
        external_matter: Optional[bool] = None,
        disable_auto_awards: Optional[bool] = None,
        has_counterpart_filing_rights: Optional[bool] = None,
        deleted: Optional[bool] = None,
        custom_status: Optional[int] = None,
        stage_description: Optional[str] = None,
        matter_type_description: Optional[str] = None,
        country_name: Optional[str] = None,
        fip_id: Optional[int] = None,
        custom_fields: Optional[List[MatterCustomField]] = None,
        attributes: Optional[List[MatterAttribute]] = None,
    ):
        self.title = title
        self.stage = stage
        self.country = country
        self.abstract_text = abstract_text
        self.other_info = other_info
        self.date_filed = date_filed
        self.date_purchased = date_purchased
        self.application_number = application_number
        self.file_number = file_number
        self.contract_number = contract_number
        self.matter_mgmt_number = matter_mgmt_number
        self.confirmation_number = confirmation_number
        self.billable = billable
        self.external_matter = external_matter
        self.disable_auto_awards = disable_auto_awards
        self.has_counterpart_filing_rights = has_counterpart_filing_rights
        self.deleted = deleted
        self.custom_status = custom_status
        self.stage_description = stage_description
        self.matter_type_description = matter_type_description
        self.country_name = country_name
        self.fip_id = fip_id
        self.custom_fields = custom_fields or []
        self.attributes = attributes or []
    
    @classmethod
    @abstractmethod
    def from_zeep(cls, data: Any) -> Optional['MatterData']:
        """Create MatterData instance from zeep object or dictionary. Must be implemented by subclasses."""
        pass

    @abstractmethod
    def _get_matter_type(self) -> str:
        """Return the matter type identifier. Must be implemented by subclasses."""
        pass

    @classmethod
    def _parse_common_fields(cls, data: Any) -> Dict[str, Any]:
        """Helper method to parse common fields from zeep data."""
        if data is None:
            return {}
        
        def get_val(key, default=None):
            if isinstance(data, dict):
                return data.get(key, default)
            return getattr(data, key, default)
        
        # Parse custom fields
        custom_field_data = get_val('customFields')
        custom_fields = []
        if custom_field_data:
            if isinstance(custom_field_data, list):
                for cf_data in custom_field_data:
                    cf = MatterCustomField.from_zeep(cf_data)
                    if cf:
                        custom_fields.append(cf)
        
        # Parse attributes
        attributes_data = get_val('attributes')
        attributes = []
        if attributes_data:
            if isinstance(attributes_data, list):
                for attr_data in attributes_data:
                    attr = MatterAttribute.from_zeep(attr_data)
                    if attr:
                        attributes.append(attr)
        
        # Extract FIP ID if present
        fip_id = None
        fip_id_val = get_val('fipId')
        if fip_id_val:
            if isinstance(fip_id_val, str) and fip_id_val.startswith('FIPID:'):
                fip_id = int(fip_id_val.split(':')[1])
            elif isinstance(fip_id_val, int):
                fip_id = fip_id_val
        
        return {
            'title': get_val('title'),
            'stage': get_val('stage'),
            'country': get_val('country'),
            'abstract_text': get_val('abstractText'),
            'other_info': get_val('otherInfo'),
            'date_filed': get_val('dateFiled'),
            'date_purchased': get_val('datePurchased'),
            'application_number': get_val('applicationNumber'),
            'file_number': get_val('fileNumber'),
            'contract_number': get_val('contractNumber'),
            'matter_mgmt_number': get_val('matterMgmtNumber'),
            'confirmation_number': get_val('confirmationNumber'),
            'billable': get_val('billable'),
            'external_matter': get_val('externalMatter'),
            'disable_auto_awards': get_val('disableAutoAwards'),
            'has_counterpart_filing_rights': get_val('hasCounterpartFilingRights'),
            'deleted': get_val('deleted'),
            'custom_status': get_val('customStatus'),
            'stage_description': get_val('stageDescription'),
            'matter_type_description': get_val('matterTypeDescription'),
            'country_name': get_val('countryName'),
            'fip_id': fip_id,
            'custom_fields': custom_fields if custom_fields else None,
            'attributes': attributes if attributes else None
        }
    
    def fip_format(self) -> Dict[str, Any]:
        """
        Convert to dictionary format for FIP service calls.
        
        Returns a dictionary compatible with zeep for createMatter_v2 
        and editMatter_v2 operations. Only includes non-None values.
        """
        result = {}
        
        if self.title is not None:
            result['title'] = self.title
        if self.stage is not None:
            result['stage'] = self.stage
        if self.country is not None:
            result['country'] = self.country
        if self.abstract_text is not None:
            result['abstractText'] = self.abstract_text
        if self.other_info is not None:
            result['otherInfo'] = self.other_info
        if self.date_filed is not None:
            result['dateFiled'] = self.date_filed
        if self.date_purchased is not None:
            result['datePurchased'] = self.date_purchased
        if self.application_number is not None:
            result['applicationNumber'] = self.application_number
        if self.file_number is not None:
            result['fileNumber'] = self.file_number
        if self.contract_number is not None:
            result['contractNumber'] = self.contract_number
        if self.matter_mgmt_number is not None:
            result['matterMgmtNumber'] = self.matter_mgmt_number
        if self.confirmation_number is not None:
            result['confirmationNumber'] = self.confirmation_number
        if self.billable is not None:
            result['billable'] = self.billable
        if self.external_matter is not None:
            result['externalMatter'] = self.external_matter
        if self.disable_auto_awards is not None:
            result['disableAutoAwards'] = self.disable_auto_awards
        if self.has_counterpart_filing_rights is not None:
            result['hasCounterpartFilingRights'] = self.has_counterpart_filing_rights
        if self.deleted is not None:
            result['deleted'] = self.deleted
        if self.custom_status is not None:
            result['customStatus'] = self.custom_status
        # stageDescription is read-only and should not be set in create/edit operations
        #if self.stage_description is not None:
        #    result['stageDescription'] = self.stage_description
        # matterTypeDescription is read-only and should not be set in create/edit operations
        #if self.matter_type_description is not None:
        #    result['matterTypeDescription'] = self.matter_type_description
        # countryName is read-only and should not be set in create/edit operations
        #if self.country_name is not None:
        #    result['countryName'] = self.country_name
        if self.fip_id is not None:
            result['fipId'] = self.fip_id
        
        # Add custom fields (only non-None values)
        if self.custom_fields:
            result['customFields'] = [
                cf.fip_format() for cf in self.custom_fields 
                if cf.value is not None
            ]
        
        # Add attributes (only non-None values)
        if self.attributes:
            result['attributes'] = [
                attr.fip_format() for attr in self.attributes 
                if attr.value is not None
            ]
        
        return result


class PatentMatter(MatterData):
    """
    Represents a Patent Application matter (patent_v7).
    
    Inherits all fields from MatterData and adds patent-specific fields from patent_v7:
        type: Patent type (patentType enum)
        sub_type: Patent sub type (patentSubType enum)
        patent_number: Issued patent number
        issue_date: Patent issue date
        first_filing_date: First filing date
        pct_application_number: PCT application number
        pct_publication_number: PCT publication number
        publication_number: Publication number
        publication_date: Publication date
        priority_country: Priority country code
        priority_date: Priority date
        abandoned_date: Abandoned date
        reissue: Reissue flag
        deadline_date: Deadline date
        priority_application_number: Priority application number
        priority_application_date: Priority application date
        priority_publication_number: Priority publication number
        priority_publication_date: Priority publication date
        pct_publication_date: PCT publication date
        expiration_date: Patent expiration date
        entity_status: Entity status (entityStatus enum)
        art_unit_number: Art unit number
        priority_doc_filed: Priority document filed flag
        projected_publication_date: Projected publication date
        actual_publication_date: Actual publication date
        allowed_date: Allowed date
        pct_application_date: PCT application date
        designated_countries: List of designated countries
        other_countries: List of other countries
        search_authority: Search authority country code
        rce_occured: RCE occurred flag
        export_controlled: Export controlled flag
        self_classified: Self classified flag
        independent_claims: Number of independent claims
        dependent_claims: Number of dependent claims
        total_claims: Total number of claims
        total_classes: Total number of classes
        multiple_designs_count: Multiple designs count
        designated_states_count: Designated states count
        national_filing_date: National filing date
        patent_term_adjustment: Patent term adjustment (days)
        correspondence_customer_number: Correspondence customer number
        power_of_attorney_customer_number: Power of attorney customer number
        maintenance_fee_customer_number: Maintenance fee customer number
        parent_application_date: Parent application date
        parent_application_number: Parent application number
        patent_class: Patent class
        patent_sub_class: Patent subclass
        parent_grant_date: Parent grant date
        parent_expiry_date: Parent expiry date
        opi_publication_date: OPI publication date
        marketing_application_date: Marketing application date
        pct_receiving_office: PCT receiving office country code
        patent_term_extension: Patent term extension (days) - from patent_v6
        earliest_effective_app_no: Earliest effective application number - from patent_v6
        earliest_effective_date: Earliest effective date - from patent_v6
        upc_opt_out: UPC opt out flag - from patent_v7
    
    Use fip_format() to convert to dictionary format for FIP service calls.  Note that a zeep factory
    needs to be provided so that the correct matter type can be generated
    Use from_zeep() to create a PatentMatter instance from a zeep object or dictionary.
    """
    
    def __init__(
        self,
        # patent_v5 fields
        type: Optional[str] = None,
        sub_type: Optional[str] = None,
        patent_number: Optional[str] = None,
        issue_date: Optional[date] = None,
        first_filing_date: Optional[date] = None,
        pct_application_number: Optional[str] = None,
        pct_publication_number: Optional[str] = None,
        publication_number: Optional[str] = None,
        publication_date: Optional[date] = None,
        priority_country: Optional[str] = None,
        priority_date: Optional[date] = None,
        abandoned_date: Optional[date] = None,
        reissue: Optional[bool] = None,
        deadline_date: Optional[date] = None,
        priority_application_number: Optional[str] = None,
        priority_application_date: Optional[date] = None,
        priority_publication_number: Optional[str] = None,
        priority_publication_date: Optional[date] = None,
        pct_publication_date: Optional[date] = None,
        expiration_date: Optional[date] = None,
        entity_status: Optional[str] = None,
        art_unit_number: Optional[str] = None,
        priority_doc_filed: Optional[bool] = None,
        projected_publication_date: Optional[date] = None,
        actual_publication_date: Optional[date] = None,
        allowed_date: Optional[date] = None,
        pct_application_date: Optional[date] = None,
        designated_countries: Optional[str] = None,
        other_countries: Optional[str] = None,
        search_authority: Optional[str] = None,
        rce_occured: Optional[bool] = None,
        export_controlled: Optional[bool] = None,
        self_classified: Optional[bool] = None,
        independent_claims: Optional[int] = None,
        dependent_claims: Optional[int] = None,
        total_claims: Optional[int] = None,
        total_classes: Optional[int] = None,
        multiple_designs_count: Optional[int] = None,
        designated_states_count: Optional[int] = None,
        national_filing_date: Optional[date] = None,
        patent_term_adjustment: Optional[int] = None,
        correspondence_customer_number: Optional[str] = None,
        power_of_attorney_customer_number: Optional[str] = None,
        maintenance_fee_customer_number: Optional[str] = None,
        parent_application_date: Optional[date] = None,
        parent_application_number: Optional[str] = None,
        patent_class: Optional[str] = None,
        patent_sub_class: Optional[str] = None,
        parent_grant_date: Optional[date] = None,
        parent_expiry_date: Optional[date] = None,
        opi_publication_date: Optional[date] = None,
        marketing_application_date: Optional[date] = None,
        pct_receiving_office: Optional[str] = None,
        # patent_v6 fields
        patent_term_extension: Optional[int] = None,
        earliest_effective_app_no: Optional[str] = None,
        earliest_effective_date: Optional[date] = None,
        # patent_v7 fields
        upc_opt_out: Optional[bool] = None,
        **kwargs
    ):
        super().__init__(**kwargs)
        # patent_v5 fields
        self.type = type
        self.sub_type = sub_type
        self.patent_number = patent_number
        self.issue_date = issue_date
        self.first_filing_date = first_filing_date
        self.pct_application_number = pct_application_number
        self.pct_publication_number = pct_publication_number
        self.publication_number = publication_number
        self.publication_date = publication_date
        self.priority_country = priority_country
        self.priority_date = priority_date
        self.abandoned_date = abandoned_date
        self.reissue = reissue
        self.deadline_date = deadline_date
        self.priority_application_number = priority_application_number
        self.priority_application_date = priority_application_date
        self.priority_publication_number = priority_publication_number
        self.priority_publication_date = priority_publication_date
        self.pct_publication_date = pct_publication_date
        self.expiration_date = expiration_date
        self.entity_status = entity_status
        self.art_unit_number = art_unit_number
        self.priority_doc_filed = priority_doc_filed
        self.projected_publication_date = projected_publication_date
        self.actual_publication_date = actual_publication_date
        self.allowed_date = allowed_date
        self.pct_application_date = pct_application_date
        self.designated_countries = designated_countries
        self.other_countries = other_countries
        self.search_authority = search_authority
        self.rce_occured = rce_occured
        self.export_controlled = export_controlled
        self.self_classified = self_classified
        self.independent_claims = independent_claims
        self.dependent_claims = dependent_claims
        self.total_claims = total_claims
        self.total_classes = total_classes
        self.multiple_designs_count = multiple_designs_count
        self.designated_states_count = designated_states_count
        self.national_filing_date = national_filing_date
        self.patent_term_adjustment = patent_term_adjustment
        self.correspondence_customer_number = correspondence_customer_number
        self.power_of_attorney_customer_number = power_of_attorney_customer_number
        self.maintenance_fee_customer_number = maintenance_fee_customer_number
        self.parent_application_date = parent_application_date
        self.parent_application_number = parent_application_number
        self.patent_class = patent_class
        self.patent_sub_class = patent_sub_class
        self.parent_grant_date = parent_grant_date
        self.parent_expiry_date = parent_expiry_date
        self.opi_publication_date = opi_publication_date
        self.marketing_application_date = marketing_application_date
        self.pct_receiving_office = pct_receiving_office
        # patent_v6 fields
        self.patent_term_extension = patent_term_extension
        self.earliest_effective_app_no = earliest_effective_app_no
        self.earliest_effective_date = earliest_effective_date
        # patent_v7 fields
        self.upc_opt_out = upc_opt_out
    
    def _get_matter_type(self) -> str:
        """Return the matter type identifier for patents."""
        return "Patent"
    
    @classmethod
    def from_zeep(cls, data: Any) -> Optional['PatentMatter']:
        """Create PatentMatter instance from zeep object or dictionary."""
        if data is None:
            return None
        
        # Parse common fields
        common_fields = cls._parse_common_fields(data)
        
        # Parse patent-specific fields
        def get_val(key, default=None):
            if isinstance(data, dict):
                return data.get(key, default)
            return getattr(data, key, default)
        
        return cls(
            # patent_v5 fields
            type=get_val('type'),
            sub_type=get_val('subType'),
            patent_number=get_val('patentNumber'),
            issue_date=get_val('issueDate'),
            first_filing_date=get_val('firstFilingDate'),
            pct_application_number=get_val('pctApplicationNumber'),
            pct_publication_number=get_val('pctPublicationNumber'),
            publication_number=get_val('publicationNumber'),
            publication_date=get_val('publicationDate'),
            priority_country=get_val('priorityCountry'),
            priority_date=get_val('priorityDate'),
            abandoned_date=get_val('abandonedDate'),
            reissue=get_val('reissue'),
            deadline_date=get_val('deadlineDate'),
            priority_application_number=get_val('priorityApplicationNumber'),
            priority_application_date=get_val('priorityApplicationDate'),
            priority_publication_number=get_val('priorityPublicationNumber'),
            priority_publication_date=get_val('priorityPublicationDate'),
            pct_publication_date=get_val('pctPublicationDate'),
            expiration_date=get_val('expirationDate'),
            entity_status=get_val('entityStatus'),
            art_unit_number=get_val('artUnitNumber'),
            priority_doc_filed=get_val('priorityDocFiled'),
            projected_publication_date=get_val('projectedPublicationDate'),
            actual_publication_date=get_val('actualPublicationDate'),
            allowed_date=get_val('allowedDate'),
            pct_application_date=get_val('pctApplicationDate'),
            designated_countries=get_val('designatedCountries'),
            other_countries=get_val('otherCountries'),
            search_authority=get_val('searchAuthority'),
            rce_occured=get_val('RCEOccured'),
            export_controlled=get_val('exportControlled'),
            self_classified=get_val('selfClassified'),
            independent_claims=get_val('independentClaims'),
            dependent_claims=get_val('dependentClaims'),
            total_claims=get_val('totalClaims'),
            total_classes=get_val('totalClasses'),
            multiple_designs_count=get_val('multipleDesignsCount'),
            designated_states_count=get_val('designatedStatesCount'),
            national_filing_date=get_val('nationalFilingDate'),
            patent_term_adjustment=get_val('patentTermAdjustment'),
            correspondence_customer_number=get_val('correspondenceCustomerNumber'),
            power_of_attorney_customer_number=get_val('powerOfAttorneyCustomerNumber'),
            maintenance_fee_customer_number=get_val('maintenanceFeeCustomerNumber'),
            parent_application_date=get_val('parentApplicationDate'),
            parent_application_number=get_val('parentApplicationNumber'),
            patent_class=get_val('patentClass'),
            patent_sub_class=get_val('patentSubClass'),
            parent_grant_date=get_val('parentGrantDate'),
            parent_expiry_date=get_val('parentExpiryDate'),
            opi_publication_date=get_val('opiPublicationDate'),
            marketing_application_date=get_val('marketingApplicationDate'),
            pct_receiving_office=get_val('pctReceivingOffice'),
            # patent_v6 fields
            patent_term_extension=get_val('patentTermExtension'),
            earliest_effective_app_no=get_val('earliestEffectiveAppNo'),
            earliest_effective_date=get_val('earliestEffectiveDate'),
            # patent_v7 fields
            upc_opt_out=get_val('upcOptOut'),
            **common_fields
        )
    
    def fip_format(self, factory=None):
        """
        Generate an object for FIP service calls.
        Uses zeep factory to create the correct matter type object (patent_v7).
        """

        # Get base matter fields
        result = super().fip_format()
        
        # Add patent-specific fields (patent_v5)
        if self.type is not None:
            result['type'] = self.type
        if self.sub_type is not None:
            result['subType'] = self.sub_type
        if self.patent_number is not None:
            result['patentNumber'] = self.patent_number
        if self.issue_date is not None:
            result['issueDate'] = self.issue_date
        if self.first_filing_date is not None:
            result['firstFilingDate'] = self.first_filing_date
        if self.pct_application_number is not None:
            result['pctApplicationNumber'] = self.pct_application_number
        if self.pct_publication_number is not None:
            result['pctPublicationNumber'] = self.pct_publication_number
        if self.publication_number is not None:
            result['publicationNumber'] = self.publication_number
        if self.publication_date is not None:
            result['publicationDate'] = self.publication_date
        if self.priority_country is not None:
            result['priorityCountry'] = self.priority_country
        if self.priority_date is not None:
            result['priorityDate'] = self.priority_date
        if self.abandoned_date is not None:
            result['abandonedDate'] = self.abandoned_date
        if self.reissue is not None:
            result['reissue'] = self.reissue
        if self.deadline_date is not None:
            result['deadlineDate'] = self.deadline_date
        if self.priority_application_number is not None:
            result['priorityApplicationNumber'] = self.priority_application_number
        if self.priority_application_date is not None:
            result['priorityApplicationDate'] = self.priority_application_date
        if self.priority_publication_number is not None:
            result['priorityPublicationNumber'] = self.priority_publication_number
        if self.priority_publication_date is not None:
            result['priorityPublicationDate'] = self.priority_publication_date
        if self.pct_publication_date is not None:
            result['pctPublicationDate'] = self.pct_publication_date
        if self.expiration_date is not None:
            result['expirationDate'] = self.expiration_date
        if self.entity_status is not None:
            result['entityStatus'] = self.entity_status
        if self.art_unit_number is not None:
            result['artUnitNumber'] = self.art_unit_number
        if self.priority_doc_filed is not None:
            result['priorityDocFiled'] = self.priority_doc_filed
        if self.projected_publication_date is not None:
            result['projectedPublicationDate'] = self.projected_publication_date
        if self.actual_publication_date is not None:
            result['actualPublicationDate'] = self.actual_publication_date
        if self.allowed_date is not None:
            result['allowedDate'] = self.allowed_date
        if self.pct_application_date is not None:
            result['pctApplicationDate'] = self.pct_application_date
        if self.designated_countries is not None:
            result['designatedCountries'] = self.designated_countries
        if self.other_countries is not None:
            result['otherCountries'] = self.other_countries
        if self.search_authority is not None:
            result['searchAuthority'] = self.search_authority
        if self.rce_occured is not None:
            result['RCEOccured'] = self.rce_occured
        if self.export_controlled is not None:
            result['exportControlled'] = self.export_controlled
        if self.self_classified is not None:
            result['selfClassified'] = self.self_classified
        if self.independent_claims is not None:
            result['independentClaims'] = self.independent_claims
        if self.dependent_claims is not None:
            result['dependentClaims'] = self.dependent_claims
        if self.total_claims is not None:
            result['totalClaims'] = self.total_claims
        if self.total_classes is not None:
            result['totalClasses'] = self.total_classes
        if self.multiple_designs_count is not None:
            result['multipleDesignsCount'] = self.multiple_designs_count
        if self.designated_states_count is not None:
            result['designatedStatesCount'] = self.designated_states_count
        if self.national_filing_date is not None:
            result['nationalFilingDate'] = self.national_filing_date
        if self.patent_term_adjustment is not None:
            result['patentTermAdjustment'] = self.patent_term_adjustment
        if self.correspondence_customer_number is not None:
            result['correspondenceCustomerNumber'] = self.correspondence_customer_number
        if self.power_of_attorney_customer_number is not None:
            result['powerOfAttorneyCustomerNumber'] = self.power_of_attorney_customer_number
        if self.maintenance_fee_customer_number is not None:
            result['maintenanceFeeCustomerNumber'] = self.maintenance_fee_customer_number
        if self.parent_application_date is not None:
            result['parentApplicationDate'] = self.parent_application_date
        if self.parent_application_number is not None:
            result['parentApplicationNumber'] = self.parent_application_number
        if self.patent_class is not None:
            result['patentClass'] = self.patent_class
        if self.patent_sub_class is not None:
            result['patentSubClass'] = self.patent_sub_class
        if self.parent_grant_date is not None:
            result['parentGrantDate'] = self.parent_grant_date
        if self.parent_expiry_date is not None:
            result['parentExpiryDate'] = self.parent_expiry_date
        if self.opi_publication_date is not None:
            result['opiPublicationDate'] = self.opi_publication_date
        if self.marketing_application_date is not None:
            result['marketingApplicationDate'] = self.marketing_application_date
        if self.pct_receiving_office is not None:
            result['pctReceivingOffice'] = self.pct_receiving_office
        
        # Add patent_v6 fields
        if self.patent_term_extension is not None:
            result['patentTermExtension'] = self.patent_term_extension
        if self.earliest_effective_app_no is not None:
            result['earliestEffectiveAppNo'] = self.earliest_effective_app_no
        if self.earliest_effective_date is not None:
            result['earliestEffectiveDate'] = self.earliest_effective_date
        
        # Add patent_v7 fields
        if self.upc_opt_out is not None:
            result['upcOptOut'] = self.upc_opt_out
        
        # Create a patent_v7 object using the factory if provided
        fip_obj = None
        if factory:
            fip_obj = factory.patent_v7()

        # populate the patent_v7 object with the result dictionary values
        if fip_obj:
            for key, value in result.items():
                setattr(fip_obj, key, value)

        return fip_obj


class InventionMatter(MatterData):
    """
    Represents an Invention Disclosure matter (inventionDisclosure_v4).
    
    Inherits all fields from MatterData and adds invention-specific fields from inventionDisclosure_v4:
        disclosed: Disclosed flag (default: False)
        product: Product name
        key_words: Keywords
        disclosure_recv_date: Disclosure received date
        approval_date: Approval date
        background_desc: Background description
        submit_date: Submit date
        gov_contract_conceived_desc: Government contract conceived description
        built_when: Built when date
        tested_desc: Tested description
        released_desc: Released description
        released_when: Released when date
        exposed_desc: Exposed description
        comments: Comments
        detailed_desc: Detailed description
        date_invention_conceived: Date invention conceived
        solution_desc: Solution description
        review_committee_summary: Review committee summary
        disclosure_date: Disclosure date
        improvement_desc: Improvement description
        score_scope: Score scope
        score_infringement: Score infringement
        score_potential: Score potential
        score_strategy: Score strategy
        score_values: Score values
        score_advantage: Score advantage
        score_feasibility: Score feasibility
        score_total: Score total
        built: Built status (int)
        built_desc: Built description
        advertised: Advertised status (int)
        advertised_when: Advertised when date
        advertised_desc: Advertised description
        exposed: Exposed status (int)
        exposed_when: Exposed when date
        reference: Reference
    
    Use fip_format() to convert to dictionary format for FIP service calls.
    Use from_zeep() to create an InventionMatter instance from a zeep object or dictionary.
    """
    
    def __init__(
        self,
        # inventionDisclosure fields
        disclosed: Optional[bool] = False,
        product: Optional[str] = None,
        key_words: Optional[str] = None,
        disclosure_recv_date: Optional[date] = None,
        approval_date: Optional[date] = None,
        background_desc: Optional[str] = None,
        submit_date: Optional[date] = None,
        # inventionDisclosure_v2 fields
        gov_contract_conceived_desc: Optional[str] = None,
        built_when: Optional[date] = None,
        tested_desc: Optional[str] = None,
        released_desc: Optional[str] = None,
        released_when: Optional[date] = None,
        exposed_desc: Optional[str] = None,
        comments: Optional[str] = None,
        detailed_desc: Optional[str] = None,
        date_invention_conceived: Optional[date] = None,
        solution_desc: Optional[str] = None,
        review_committee_summary: Optional[str] = None,
        # inventionDisclosure_v3 fields
        disclosure_date: Optional[date] = None,
        improvement_desc: Optional[str] = None,
        score_scope: Optional[int] = None,
        score_infringement: Optional[int] = None,
        score_potential: Optional[int] = None,
        score_strategy: Optional[int] = None,
        score_values: Optional[int] = None,
        score_advantage: Optional[int] = None,
        score_feasibility: Optional[int] = None,
        score_total: Optional[int] = None,
        built: Optional[int] = None,
        built_desc: Optional[str] = None,
        advertised: Optional[int] = None,
        advertised_when: Optional[date] = None,
        advertised_desc: Optional[str] = None,
        exposed: Optional[int] = None,
        exposed_when: Optional[date] = None,
        reference: Optional[str] = None,
        **kwargs
    ):
        super().__init__(**kwargs)
        # inventionDisclosure fields
        self.disclosed = disclosed
        self.product = product
        self.key_words = key_words
        self.disclosure_recv_date = disclosure_recv_date
        self.approval_date = approval_date
        self.background_desc = background_desc
        self.submit_date = submit_date
        # inventionDisclosure_v2 fields
        self.gov_contract_conceived_desc = gov_contract_conceived_desc
        self.built_when = built_when
        self.tested_desc = tested_desc
        self.released_desc = released_desc
        self.released_when = released_when
        self.exposed_desc = exposed_desc
        self.comments = comments
        self.detailed_desc = detailed_desc
        self.date_invention_conceived = date_invention_conceived
        self.solution_desc = solution_desc
        self.review_committee_summary = review_committee_summary
        # inventionDisclosure_v3 fields
        self.disclosure_date = disclosure_date
        self.improvement_desc = improvement_desc
        self.score_scope = score_scope
        self.score_infringement = score_infringement
        self.score_potential = score_potential
        self.score_strategy = score_strategy
        self.score_values = score_values
        self.score_advantage = score_advantage
        self.score_feasibility = score_feasibility
        self.score_total = score_total
        self.built = built
        self.built_desc = built_desc
        self.advertised = advertised
        self.advertised_when = advertised_when
        self.advertised_desc = advertised_desc
        self.exposed = exposed
        self.exposed_when = exposed_when
        self.reference = reference
    
    def _get_matter_type(self) -> str:
        """Return the matter type identifier for inventions."""
        return "Invention"
    
    @classmethod
    def from_zeep(cls, data: Any) -> Optional['InventionMatter']:
        """Create InventionMatter instance from zeep object or dictionary."""
        if data is None:
            return None
        
        # Parse common fields
        common_fields = cls._parse_common_fields(data)
        
        # Parse invention-specific fields
        def get_val(key, default=None):
            if isinstance(data, dict):
                return data.get(key, default)
            return getattr(data, key, default)
        
        return cls(
            # inventionDisclosure fields
            disclosed=get_val('disclosed', False),
            product=get_val('product'),
            key_words=get_val('keyWords'),
            disclosure_recv_date=get_val('disclosureRecvDate'),
            approval_date=get_val('approvalDate'),
            background_desc=get_val('backgroundDesc'),
            submit_date=get_val('submitDate'),
            # inventionDisclosure_v2 fields
            gov_contract_conceived_desc=get_val('govContractConceivedDesc'),
            built_when=get_val('builtWhen'),
            tested_desc=get_val('testedDesc'),
            released_desc=get_val('releasedDesc'),
            released_when=get_val('releasedWhen'),
            exposed_desc=get_val('exposedDesc'),
            comments=get_val('comments'),
            detailed_desc=get_val('detailedDesc'),
            date_invention_conceived=get_val('dateInventionConceived'),
            solution_desc=get_val('solutionDesc'),
            review_committee_summary=get_val('reviewCommitteeSummary'),
            # inventionDisclosure_v3 fields
            disclosure_date=get_val('disclosureDate'),
            improvement_desc=get_val('improvementDesc'),
            score_scope=get_val('scoreScope'),
            score_infringement=get_val('scoreInfringement'),
            score_potential=get_val('scorePotential'),
            score_strategy=get_val('scoreStrategy'),
            score_values=get_val('scoreValues'),
            score_advantage=get_val('scoreAdvantage'),
            score_feasibility=get_val('scoreFeasibility'),
            score_total=get_val('scoreTotal'),
            built=get_val('built'),
            built_desc=get_val('builtDesc'),
            advertised=get_val('advertised'),
            advertised_when=get_val('advertisedWhen'),
            advertised_desc=get_val('advertisedDesc'),
            exposed=get_val('exposed'),
            exposed_when=get_val('exposedWhen'),
            reference=get_val('reference'),
            **common_fields
        )
    
    def fip_format(self, factory):
        """
        Create a zeep object for FIP service calls.  
        Uses factory to generate the correct matter type object (inventionDisclosure_v4).
        """
        # Get base matter fields
        result = super().fip_format()
        
        # Add invention-specific fields
        # inventionDisclosure fields
        if self.disclosed is not None:
            result['disclosed'] = self.disclosed
        if self.product is not None:
            result['product'] = self.product
        if self.key_words is not None:
            result['keyWords'] = self.key_words
        if self.disclosure_recv_date is not None:
            result['disclosureRecvDate'] = self.disclosure_recv_date
        if self.approval_date is not None:
            result['approvalDate'] = self.approval_date
        if self.background_desc is not None:
            result['backgroundDesc'] = self.background_desc
        if self.submit_date is not None:
            result['submitDate'] = self.submit_date
        
        # inventionDisclosure_v2 fields
        if self.gov_contract_conceived_desc is not None:
            result['govContractConceivedDesc'] = self.gov_contract_conceived_desc
        if self.built_when is not None:
            result['builtWhen'] = self.built_when
        if self.tested_desc is not None:
            result['testedDesc'] = self.tested_desc
        if self.released_desc is not None:
            result['releasedDesc'] = self.released_desc
        if self.released_when is not None:
            result['releasedWhen'] = self.released_when
        if self.exposed_desc is not None:
            result['exposedDesc'] = self.exposed_desc
        if self.comments is not None:
            result['comments'] = self.comments
        if self.detailed_desc is not None:
            result['detailedDesc'] = self.detailed_desc
        if self.date_invention_conceived is not None:
            result['dateInventionConceived'] = self.date_invention_conceived
        if self.solution_desc is not None:
            result['solutionDesc'] = self.solution_desc
        if self.review_committee_summary is not None:
            result['reviewCommitteeSummary'] = self.review_committee_summary
        
        # inventionDisclosure_v3 fields
        if self.disclosure_date is not None:
            result['disclosureDate'] = self.disclosure_date
        if self.improvement_desc is not None:
            result['improvementDesc'] = self.improvement_desc
        if self.score_scope is not None:
            result['scoreScope'] = self.score_scope
        if self.score_infringement is not None:
            result['scoreInfringement'] = self.score_infringement
        if self.score_potential is not None:
            result['scorePotential'] = self.score_potential
        if self.score_strategy is not None:
            result['scoreStrategy'] = self.score_strategy
        if self.score_values is not None:
            result['scoreValues'] = self.score_values
        if self.score_advantage is not None:
            result['scoreAdvantage'] = self.score_advantage
        if self.score_feasibility is not None:
            result['scoreFeasibility'] = self.score_feasibility
        if self.score_total is not None:
            result['scoreTotal'] = self.score_total
        if self.built is not None:
            result['built'] = self.built
        if self.built_desc is not None:
            result['builtDesc'] = self.built_desc
        if self.advertised is not None:
            result['advertised'] = self.advertised
        if self.advertised_when is not None:
            result['advertisedWhen'] = self.advertised_when
        if self.advertised_desc is not None:
            result['advertisedDesc'] = self.advertised_desc
        if self.exposed is not None:
            result['exposed'] = self.exposed
        if self.exposed_when is not None:
            result['exposedWhen'] = self.exposed_when
        if self.reference is not None:
            result['reference'] = self.reference
        
        # create an inventionDisclosure_v4 object using the factory if provided
        fip_obj = None
        if factory:
            fip_obj = factory.inventionDisclosure_v4()
        # set the object attributes from the result dictionary
        if fip_obj:
            for key, value in result.items():
                setattr(fip_obj, key, value)

        return fip_obj


class MatterParticipant:
    """
    Represents a matter participant.
    
    Attributes:
        contact_fip_id: FIP ID of the contact
        role: Role of the participant in the matter
        primary: Whether this is the primary participant for this role

    Use fip_format() to convert to dictionary format for FIP service calls.
    Use from_zeep() to create a MatterParticipant instance from a zeep object or dictionary.
    """
    
    def __init__(
        self,
        contact_fip_id: int,
        role: str,
        primary: bool = False
    ):
        self.contact_fip_id = contact_fip_id
        self.role = role
        self.primary = primary
    
    @classmethod
    def from_zeep(cls, data: Any) -> Optional['MatterParticipant']:
        """Create MatterParticipant instance from zeep object or dictionary."""
        if data is None:
            return None
        
        if isinstance(data, dict):
            contact_fip_id = data.get('contactFipId')
            role = data.get('role')
            primary = data.get('primary', False)
        else:
            contact_fip_id = getattr(data, 'contactFipId', None)
            role = getattr(data, 'role', None)
            primary = getattr(data, 'primary', False)
        
        # Extract numeric ID if in FIPID: format
        if isinstance(contact_fip_id, str) and contact_fip_id.startswith('FIPID:'):
            contact_fip_id = int(contact_fip_id.split(':')[1])
        
        if contact_fip_id and role:
            return cls(contact_fip_id=contact_fip_id, role=role, primary=primary)
        return None
    
    def fip_format(self) -> Dict[str, Any]:
        """Convert to dictionary format for FIP service calls."""
        return {
            'contactFipId': f'FIPID:{self.contact_fip_id}',
            'role': self.role,
            'primary': self.primary
        }


class RelatedMatter:
    """
    Represents a related matter relationship.
    
    Attributes:
        matter_fip_id: FIP ID of the related matter
        relationship_type: Type of relationship between matters

    Use fip_format() to convert to dictionary format for FIP service calls.
    Use from_zeep() to create a RelatedMatter instance from a zeep object or dictionary.
    """
    
    def __init__(
        self,
        matter_fip_id: int,
        relationship_type: str
    ):
        self.matter_fip_id = matter_fip_id
        self.relationship_type = relationship_type
    
    @classmethod
    def from_zeep(cls, data: Any) -> Optional['RelatedMatter']:
        """Create RelatedMatter instance from zeep object or dictionary."""
        if data is None:
            return None
        
        if isinstance(data, dict):
            matter_fip_id = data.get('matterFipId')
            relationship_type = data.get('relationshipType')
        else:
            matter_fip_id = getattr(data, 'matterFipId', None)
            relationship_type = getattr(data, 'relationshipType', None)
        
        # Extract numeric ID if in FIPID: format
        if isinstance(matter_fip_id, str) and matter_fip_id.startswith('FIPID:'):
            matter_fip_id = int(matter_fip_id.split(':')[1])
        
        if matter_fip_id and relationship_type:
            return cls(matter_fip_id=matter_fip_id, relationship_type=relationship_type)
        return None
    
    def fip_format(self) -> Dict[str, Any]:
        """Convert to dictionary format for FIP service calls."""
        return {
            'matterFipId': f'FIPID:{self.matter_fip_id}',
            'relationshipType': self.relationship_type
        }
