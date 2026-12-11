"""pyfip: Python client for the FoundationIP (FIP) Web Services SOAP API.

Service clients and data models are exported here. Request/response classes
for each service live in their service module, for example
``from pyfip.contacts_service import PersonCreateRequest``.
"""

__version__ = "0.1.0"

import logging

# Library convention: emit nothing unless the application configures logging.
logging.getLogger(__name__).addHandler(logging.NullHandler())

from .fipwsclient import FipWebServiceClient

# Service clients
from .activities_service import ActivitiesService
from .authenticate_service import AuthenticateService
from .contacts_service import ContactsService
from .matters_service import MattersService
from .ping_service import PingService
from .references_service import ReferencesService
from .reports_service import ReportsService

# Data models
from .activities_data import ActivityInfo
from .contacts_data import (
    Address,
    ContactCustomField,
    OrgData,
    OrgDetails,
    OrgMembership,
    PersonData,
    PersonDetails,
    Phone,
)
from .matters_data import (
    InventionMatter,
    MatterAttribute,
    MatterCustomField,
    MatterData,
    MatterParticipant,
    PatentMatter,
    RelatedMatter,
)

__all__ = [
    "__version__",
    "FipWebServiceClient",
    # Service clients
    "ActivitiesService",
    "AuthenticateService",
    "ContactsService",
    "MattersService",
    "PingService",
    "ReferencesService",
    "ReportsService",
    # Data models
    "ActivityInfo",
    "Address",
    "ContactCustomField",
    "OrgData",
    "OrgDetails",
    "OrgMembership",
    "PersonData",
    "PersonDetails",
    "Phone",
    "InventionMatter",
    "MatterAttribute",
    "MatterCustomField",
    "MatterData",
    "MatterParticipant",
    "PatentMatter",
    "RelatedMatter",
]
