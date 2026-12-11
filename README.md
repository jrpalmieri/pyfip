# PyFip - Python FoundationIP Web Services API Client

PyFip is a python implementation of a client library that enables communication with the FoundationIP (FIP) Web Services API (SOAP version). The provided classes encapsulate the service endpoints, security protocols and message encoding/decoding. This library can be used in Python-based automation tooling to fetch FIP data from FIP instances and write new/modified data to FIP instances.  A sample type-mapping class collection is provided which can be useful in implementing an ORM system for local database persistence and data analysis.

## Key Features

- **Service wrappers** – Provides wrapper classes for access to the available FIP service endpoints, making each service callable from Python.  These wrappers handle the necessary SOAP messaging requirements of the FIP WS, including the encryption and signature requirements of the FIP security model. (Requires a valid certificate for the FIP instance.)

- **Data models and helpers** – Contains classes that provide Pythonic representations for FIP payloads (matters, persons, activities, etc.), and helper methods to convert to/from FIP payloads.  These are optional, and can be used as samples to implement a custom object system for local processing, such as an Object-Relational Mapping (ORM) system that can be persisted to a local RDBMS. 

## Why To Use this Library (and Why to Not Use this Library)

FIP has a significant user base in the IP community, particularly among law firms with patent and/or trademark practices and large corporate legal departments.  Existing tooling and example SDKs provided by the FIP development team are based on Java and .NET platforms (and in the .NET case, rely on frameworks that are no longer supported).  This library intends to provide a fully functional interface to the FIP WS API using contemporary Python libraries, which may be useful in developing custom tooling.

That said, this library is not supported by the FIP development team, and has been developed solely by an outside source based on real-world interaction with the WS API (last interaction 2025).  It is possible this API may change, and this library may require updating to address those changes (either to add new features or fix breaking changes).  Use at your own risk.

## Background - The FIP Web Services Interface

FIP provides a SOAP-based web services API that exposes certain services that allow data to be extracted from and written to FIP instances according to credentials provided by a requester.  The available endpoints:


- **Authentication** - Allows a requester to obtain an authentication token (auth_token) usable to make requests to other services.  The authentication model requires credentials for the user (user name, password) and the FIP instance the user is authorized to access.  It also requires a user certificate file to sign requests.

- **Matters** - provides services that perform CRUD operation on Matter types.  The following are some of the Matter types that are supported: Patent Applications, Inventions, Trademarks, Design Registrations, Agreements
    
- **Activities** - provides services to perform CRUD operations on Activities associated with Matters.  Activities include static event information (e.g., receipt of a mailing) and docketing tasks (e.g., due dates for official responses).

- **Contacts** - provides services to perform CRUD operations on the different specific Contacts types available in FIP: Persons and Organizations
    
- **References** - provides services to perform CRUD operations on prior art references, and to modify relationships between references and Matters.

- **Reports** - provides services to run existing reports and download report results.

- **Billing** - provides services to manage billing records associated with Matters. *(Not yet implemented in pyfip.)*

- **Messaging** - a collection of services that allow for control of the FIP messaging (email) facilities. *(Not yet implemented in pyfip.)*

- **Ping** - a diagnostic service to test connectivity to a FIP instance.


## Installation

Install directly from GitHub:

```bash
pip install git+https://github.com/jrpalmieri/pyfip.git
```

Or clone the repository and install from source:

```bash
git clone https://github.com/jrpalmieri/pyfip.git
cd pyfip
pip install .
```

For development (editable install with test dependencies):

```bash
pip install -e ".[dev]"
```

Python dependencies (`zeep`, `lxml`, `xmlsec`, `cryptography`) are installed automatically.

### System dependency: libxmlsec1

The `xmlsec` package (used to sign SOAP messages) compiles against the system libxmlsec1 library. If `pip install` fails while building `xmlsec`, install the system library first and retry:

```bash
# Debian / Ubuntu
sudo apt install libxmlsec1-dev pkg-config

# Fedora / RHEL
sudo dnf install xmlsec1-devel libtool-ltdl-devel pkgconf-pkg-config

# macOS (Homebrew)
brew install libxmlsec1 pkg-config
```

On Windows, `pip` normally installs a prebuilt `xmlsec` wheel, so no extra step is needed.

## Quick Start

You need FIP Web Services credentials (company GUID, user name, password, organization ID) and the client certificate (`.pfx`) issued for your FIP instance.

```python
import os
from pyfip import AuthenticateService, PingService, ContactsService
from pyfip.ping_service import PingRequest
from pyfip.contacts_service import PersonReadRequest

pfx_file = os.environ["FIP_PFX_FILE"]
pfx_pswd = os.environ["FIP_PFX_PASSWORD"]

# 1. Authenticate to get a token (valid for about 60 minutes)
auth = AuthenticateService(pfx_file=pfx_file, pfx_pswd=pfx_pswd)
token, error = auth.authenticate(
    username=os.environ["FIP_USERNAME"],
    password=os.environ["FIP_PASSWORD"],
    org_id=os.environ["FIP_ORG_ID"],
    company_guid=os.environ["FIP_COMPANY_GUID"],
)
if error:
    raise SystemExit(f"Authentication failed: {error}")

# 2. Check connectivity
ping = PingService(pfx_file=pfx_file, pfx_pswd=pfx_pswd, auth_token=token)
response, error = ping.send_ping(PingRequest(text="Hello, FIP"))
print(response)

# 3. Look up a person by FIP ID
contacts = ContactsService(pfx_file=pfx_file, pfx_pswd=pfx_pswd, auth_token=token)
response, error = contacts.retrieve(PersonReadRequest(fip_id=12345))
if error is None:
    print(response.person_data.person_details.last_name)
```

Every service method returns a `(response, error)` tuple instead of raising exceptions. `error` is `None` on success. Otherwise it is one of two types:

- a **`str`** when the request is rejected before anything is sent (wrong request type, missing identifier, unsupported record), or
- the **exception** raised by the FIP call (a SOAP fault such as `zeep.exceptions.Fault`, a network error, a timeout, and so on).

`print(error)` or `str(error)` works for both.

See [`examples/`](examples/) for complete scripts, including create/update/delete.

## Usage

1. **Authentication** – use `AuthenticateService` to obtain a token. The token must be provided as part of each service request.  The library provides an easy method to automatically include the auth token in requests by storing the currently valid token in each endpoint client using set_auth_token().

2. **Service calls** – Each `*_service.py` module wraps a particular FIP endpoint. They build XML payloads, send HTTP requests, parse the response XML, and populate python objects with the results.  The XML parsing is handled by the `zeep` library.  To make the usage as Pythonic as possible, each service method access is mediated through request/response Python classes that expose the relevant data as class attributes. To make a service method call, create the service method's Request class object and pass it to the service method.  The response will be the service method's Response class object.  Method names follow Python's snake_case convention: each FIP operation is exposed as a snake_case method (for example, FIP's `closeActivity` operation is `ActivitiesService.close_activity()`, and `getRelatedMatters` is `MattersService.get_related_matters()`).

3. **Conversion & storage** – The provided Request/Response classes provide only basic functionality and follow the FIP data type structures, which are not very ergonomic for use.  However, they can be overridden using passed-in type converter functions to generate custom objects.  One use for this is to enable ORM with local database schemas.

## Logging

pyfip uses Python's standard `logging` module and produces no output unless your application configures logging. Each module logs under its own name in the `pyfip` hierarchy (for example `pyfip.fipwsclient`), at DEBUG level: the FIP operation being called, failed calls with their traceback, and Activities request/response data.

```python
import logging

logging.basicConfig(level=logging.INFO)
logging.getLogger("pyfip").setLevel(logging.DEBUG)
```

To see the raw SOAP envelopes sent and received, also enable zeep's transport logger with `logging.getLogger("zeep.transports").setLevel(logging.DEBUG)`. Those envelopes include your authentication token, and the Authentication request includes your password, so don't enable it where logs are shared or stored.

## Running the Tests

The test suite runs entirely offline. It never contacts a FIP server, so no credentials or certificate are needed. Service tests use a fake zeep client (`FakeSoapClient` in `tests/conftest.py`) that records each SOAP operation call and returns canned responses, and a throwaway self-signed certificate generated at test time.

```bash
pip install -e ".[dev]"
pytest
```

To add tests for another service, use the `make_service` fixture: set `service.client.responses["<operation>"]` to the value (or exception) the operation should return, call the service method, and check `service.client.calls` for the request that was sent.

## Directories

- `pyfip`:  library files
- `examples`:  basic usage examples (see `examples/README.md` for credential setup)
- `tests`:  offline test suite (see [Running the Tests](#running-the-tests))
- `wsdl`:  reference list of the FIP SOAP services, methods, and endpoints (`wsdl/README.md`)

The service clients load each WSDL directly from the FIP server at runtime, so no local schema files are needed. To inspect a service definition, open its WSDL URL, for example `https://webservices.foundationip.com/FIPWebServices/services/Matters?wsdl`.

## Implementation Status

**Tested services**: Authenticate, Ping, Matters (Inventions and Patent Applications, CRUD methods only), Activities, Contacts, Reports

**Untested services**: Matters (non-Patent/Invention matter types and relationship methods), References

**Unimplemented services**: Billing, all Messaging services

## License

pyfip is dedicated to the public domain under the [CC0 1.0 Universal](LICENSE) Public Domain Dedication. To the extent possible under law, the author has waived all copyright and related rights to this work. You may copy, modify, and distribute it, including for commercial purposes, without asking permission or giving attribution.

Exceptions:

- `pyfip/custom_signature.py` is adapted from [zeep](https://github.com/mvantellingen/python-zeep) and remains under zeep's MIT License, including BSD-licensed portions from py-wsse. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- any FoundationIP Web Services API code documents (e.g., WSDL and XSD schemas), to the extent protectable, are not covered by the CC0 dedication.  They are not distributed in this project. 

## Disclaimer

This project is an independent, community-developed library. It is not affiliated with, endorsed by, sponsored by, or supported by Clarivate or the FoundationIP development team. All product names and trademarks are the property of their respective owners.

This software is provided "as is", without warranty of any kind. The author makes no warranties about the work and disclaims liability for all uses of it, to the fullest extent permitted by law; see [LICENSE](LICENSE).
