'''
This script demonstrates how to use the pyfip library to interact with the FIP contacts service. 
It includes functions to create, read, update, and delete both persons and organizations.

The tests run through a cycle of creation, reading, updating and deleting of a sample record.

'''

import sys
from pyfip.contacts_service import ContactsService
from pyfip.contacts_service import PersonCreateRequest
from pyfip.contacts_service import PersonReadRequest
from pyfip.contacts_service import PersonUpdateRequest
from pyfip.contacts_service import PersonDeleteRequest
from pyfip.contacts_service import OrgCreateRequest
from pyfip.contacts_service import OrgReadRequest
from pyfip.contacts_service import OrgUpdateRequest
from pyfip.contacts_service import OrgDeleteRequest
from pyfip.contacts_data import PersonData, PersonDetails, Address
from pyfip.contacts_data import OrgData, OrgDetails

from authenticate import get_auth_token
from fip_creds import CREDS


def create_person(contacts):
    
    print("Creating a new person")

    external_id = "TestExternalID"
    work_address = Address(address1="test Address1",
                            address2="test Address2",
                            city="test City",
                            state="test State",
                            postal_code="test Postal Code",
                            country="US",
                            email = "test_email@example.com")
    
    person_details = PersonDetails(first_name="TestFirstName", 
                                   citizenship="US",
                                   work_address=work_address,
                                   last_name="TestLastName",
                                   notes="test person created using pyfip"
                                   )
    person_data = PersonData(person_details=person_details,external_identifier=external_id)

    request = PersonCreateRequest(person_data=person_data)

    response, error = contacts.create(request)

    if error is not None:
        print(error)
        return None, None

    print(f"Created Person: LastName={person_details.last_name}  FIPID={response.contact_fip_id}  ExternalID={external_id}")

    return response.contact_fip_id, external_id


def read_person(contacts, fip_id=None, external_id=None):

    print("Reading an existing person")

    if fip_id is None and external_id is None:
        print("No ID provided.  Returning.")
        return

    # request will pick whichever ID is provided (fip_id takes precedence over external_id)
    request = PersonReadRequest(fip_id=fip_id, external_identifier=external_id)

    response, error = contacts.retrieve(request)

    if error is not None:
        if isinstance(error, IndexError):
            print("Person not found.  Error = 'list index out of range'.")
        else:
            print(error)
        return None

    print(f"Read Person success.  Data sample:")
    print(f"  LastName={response.person_data.person_details.last_name}  email={response.person_data.person_details.work_address.email}  ")

    return response.person_data

def update_person(contacts, fip_id=None, external_id=None, person_data=None):

    print("Updating an existing person")

    if fip_id is None and external_id is None:
        print("No ID provided.  Returning.")
        return None

    if person_data is None:
        print("No data provided for update.  Returning.")
        return None

    # change the email address
    new_email = "changed_email@example.com"
    person_data.person_details.work_address.email = new_email

    request = PersonUpdateRequest(fip_id=fip_id, external_identifier=external_id,  person_details=person_data.person_details)

    response, error = contacts.update(request)

    if error is not None:
        print(error)
        return None
    
    print(f"Updated Person: LastName={person_data.person_details.last_name}  FIPID={fip_id}  ExtId={external_id}  New Email={new_email}")

    return True


def delete_person(contacts, fip_id=None, external_id=None):

    print("Deleting an existing person")
    if fip_id is None and external_id is None:
        print("No ID provided.  Returning.")
        return None

    request = PersonDeleteRequest(fip_id=fip_id, external_identifier=external_id)

    response, error = contacts.delete(request)

    if error is not None:
        print(error)
        return None
    
    print(f"Deleted Person: FIPID={fip_id}  ExtId={external_id}")

    return True


def person_testing(args, contacts):

    # cleanup if requested
    if len(args) > 1:
        # delete the person with the given FIPID
        fip_id = int(args[1])
        print(f"Deleting person with FIPID {fip_id}")
        result = delete_person(contacts, fip_id=fip_id)
        if not result:
            print("Failed to delete person.  Exiting.")
            return
        print("Person deleted successfully.")
    
    # test 1 - create new person
    new_fip_id, new_external_id = create_person(contacts)

    if new_fip_id is None:
        print("Failed to create person.  Exiting.")
        return
    
    # test 2 - read existing person
    person_data = read_person(contacts, new_fip_id)

    if person_data is None:
        print("Failed to read person.  Exiting.")
        return
    
    # test 3 - update existing person
    result = update_person(contacts, new_fip_id, new_external_id, person_data)
    if not result:
        print("Failed to update person.  Exiting.")
        return
    read_person(contacts, new_fip_id, new_external_id)
    
    # test 4 - delete existing person
    result = delete_person(contacts, new_fip_id, new_external_id)
    if not result:
        print("Failed to delete person.  Exiting.")
        return
    read_person(contacts, new_fip_id, new_external_id)


def create_org(contacts):
    
    print("Creating a new organization")

    org_name = "TestOrgName"
    work_address = Address(address1="test Org Address1",
                            address2="test Org Address2",
                            city="test Org City",
                            state="test Org State",
                            postal_code="test Org Postal Code",
                            country="US",
                            email = "test_org_email@example.com")
    
    org_details = OrgDetails(name=org_name, 
                             primary_address=work_address,
                             notes="test organization created using pyfip"
                             )
    org_data = OrgData(org_details=org_details)

    request = OrgCreateRequest(org_data=org_data)

    response, error = contacts.create(request)

    if error is not None:
        print(error)
        return None, None

    print(f"Created Organization: OrgName={org_details.name}  FIPID={response.contact_fip_id}")

    return response.contact_fip_id, org_name


def read_org(contacts, fip_id=None, org_name=None):

    print("Reading an existing organization")

    if fip_id is None and org_name is None:
        print("No ID provided.  Returning.")
        return

    # request will pick whichever ID is provided (fip_id takes precedence over name)
    request = OrgReadRequest(fip_id=fip_id, name=org_name)

    response, error = contacts.retrieve(request)

    if error is not None:
        if isinstance(error, IndexError):
            print("Organization not found.  Error = 'list index out of range'.")
        else:
            print(error)
        return None

    print(f"Read Organization success.  Data sample:")
    print(f"  OrgName={response.org_data.org_details.name}  email={response.org_data.org_details.primary_address.email}  ")

    return response.org_data

def update_org(contacts, fip_id=None, org_name=None, org_data=None):

    print("Updating an existing organization")

    if fip_id is None and org_name is None:
        print("No ID provided.  Returning.")
        return None

    if org_data is None:
        print("No data provided for update.  Returning.")
        return None

    # change the email address
    new_email = "changed_org_email@example.com"
    org_data.org_details.primary_address.email = new_email

    request = OrgUpdateRequest(fip_id=fip_id, name=org_name, org_details=org_data.org_details)

    response, error = contacts.update(request)

    if error is not None:
        print(error)
        return None
    
    print(f"Updated Organization: OrgName={org_data.org_details.name}  FIPID={fip_id}  New Email={new_email}")

    return True


def delete_org(contacts, fip_id=None, org_name=None):

    print("Deleting an existing organization")
    if fip_id is None and org_name is None:
        print("No ID provided.  Returning.")
        return None

    request = OrgDeleteRequest(fip_id=fip_id, name=org_name)

    response, error = contacts.delete(request)

    if error is not None:
        print(error)
        return None
    
    print(f"Deleted Organization: FIPID={fip_id}  ExtId={org_name}")

    return True


def organization_testing(args, contacts):

    # cleanup if requested
    if len(args) > 1:
        # delete the organization with the given FIPID
        fip_id = int(args[1])
        print(f"Deleting organization with FIPID {fip_id}")
        result = delete_org(contacts, fip_id=fip_id)
        if not result:
            print("Failed to delete organization.  Exiting.")
            return
        print("Organization deleted successfully.")
    
    # test 1 - create new organization
    new_fip_id, new_org_name = create_org(contacts)

    if new_fip_id is None:
        print("Failed to create organization.  Exiting.")
        return
    
    # test 2 - read existing organization
    org_data = read_org(contacts, new_fip_id)

    if org_data is None:
        print("Failed to read organization.  Exiting.")
        return
    
    # test 3 - update existing organization
    result = update_org(contacts, new_fip_id, new_org_name, org_data)
    if not result:
        print("Failed to update organization.  Exiting.")
        return
    read_org(contacts, new_fip_id, new_org_name)
    
    # test 4 - delete existing organization
    result = delete_org(contacts, new_fip_id, new_org_name)
    if not result:
        print("Failed to delete organization.  Exiting.")
        return
    read_org(contacts, new_fip_id, new_org_name)


def main(args):

    contacts = ContactsService(pfx_file=CREDS.enc_file,
                            pfx_pswd=CREDS.password)
    
    # get existing token, or request new one
    token = get_auth_token()
    if not token:
        print("Could not obtain an auth token.  Exiting.")
        return
    contacts.set_auth_token(token)

    choice = input("Select [P]erson or [O]rganization testing: ")
    if choice.lower() == "p":
        person_testing(args, contacts)
    elif choice.lower() == "o":
        organization_testing(args, contacts)
    else:
        print("Invalid choice.  Exiting.")
        return
    
if __name__ == '__main__':
    main(sys.argv)
