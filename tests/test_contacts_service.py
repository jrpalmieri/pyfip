"""Tests for the Contacts service client, using canned SOAP responses."""

import pytest

from pyfip.contacts_data import Address, PersonData, PersonDetails
from pyfip.contacts_service import (
    ContactsService,
    PersonCreateRequest,
    PersonDeleteRequest,
    PersonReadRequest,
    PersonUpdateRequest,
)


@pytest.fixture
def contacts(make_service):
    return make_service(ContactsService, auth_token="token")


@pytest.fixture
def person():
    return PersonData(
        person_details=PersonDetails(
            first_name="Ada",
            last_name="Lovelace",
            citizenship="GB",
            work_address=Address(city="London", country="GB", email="ada@example.com"),
        ),
        external_identifier="EXT-1",
    )


def test_create_person_sends_person_data_and_parses_new_id(contacts, person):
    contacts.client.responses["createPerson_v3"] = "FIPID:12345"

    response, error = contacts.create(PersonCreateRequest(person_data=person))

    assert error is None
    assert response.contact_fip_id == 12345
    call = contacts.client.calls[0]
    assert call.operation == "createPerson_v3"
    assert call.kwargs["externalIdentifier"] == "EXT-1"
    assert call.kwargs["personDetails"]["firstName"] == "Ada"
    assert call.kwargs["personDetails"]["workAddress"]["email"] == "ada@example.com"


@pytest.mark.parametrize(
    "request_kwargs, expected_reference",
    [
        ({"fip_id": 42}, "FIPID:42"),
        ({"external_identifier": "EXT-1"}, "EXT-1"),
        ({"fip_id": 42, "external_identifier": "EXT-1"}, "FIPID:42"),  # fip_id wins
    ],
)
def test_retrieve_person_reference_format(contacts, request_kwargs, expected_reference):
    contacts.retrieve(PersonReadRequest(**request_kwargs))

    call = contacts.client.calls[0]
    assert call.operation == "findPerson_v3"
    assert call.args == (expected_reference,)


def test_retrieve_person_converts_response_to_person_data(contacts, person):
    # the fake returns a plain dict; real zeep objects expose the same field names
    contacts.client.responses["findPerson_v3"] = person.fip_format()

    response, error = contacts.retrieve(PersonReadRequest(fip_id=42))

    assert error is None
    assert isinstance(response.person_data, PersonData)
    assert response.person_data.person_details.last_name == "Lovelace"
    assert response.person_data.person_details.work_address.city == "London"


def test_retrieve_person_not_found_returns_error(contacts):
    contacts.client.responses["findPerson_v3"] = RuntimeError("person not found")

    response, error = contacts.retrieve(PersonReadRequest(fip_id=999))

    assert response.person_data is None
    assert "not found" in str(error)


def test_delete_person_calls_delete_operation(contacts):
    _, error = contacts.delete(PersonDeleteRequest(fip_id=42))

    assert error is None
    assert contacts.client.calls[0].operation == "deletePerson"


# --- request validation: invalid requests return (None, str) and never reach FIP ---

@pytest.mark.parametrize("method", ["retrieve", "delete", "create", "update"])
def test_wrong_request_type_returns_error_without_calling_fip(contacts, method):
    response, error = getattr(contacts, method)({"fip_id": 42})

    assert response is None
    assert isinstance(error, str) and "Invalid request type dict" in error
    assert contacts.client.calls == []


def test_read_request_without_identifier_returns_error(contacts):
    response, error = contacts.retrieve(PersonReadRequest())

    assert response is None
    assert isinstance(error, str)
    assert contacts.client.calls == []


def test_create_with_unsupported_record_and_no_converter_returns_error(contacts):
    response, error = contacts.create(PersonCreateRequest(person_data={"firstName": "Ada"}))

    assert response is None
    assert "converter" in error
    assert contacts.client.calls == []


def test_update_without_identifier_returns_error(contacts, person):
    response, error = contacts.update(PersonUpdateRequest(person_details=person.person_details))

    assert response is None
    assert "fip_id or external_identifier" in error
    assert contacts.client.calls == []


def test_create_with_converter_uses_converted_record(contacts):
    class DictConverter:
        def to_fip(self, record, factory):
            return {"personDetails": {"firstName": record["first"]}}

    contacts.client.responses["createPerson_v3"] = "FIPID:7"
    response, error = contacts.create(PersonCreateRequest(person_data={"first": "Ada"}, converter=DictConverter()))

    assert error is None
    assert response.contact_fip_id == 7
    assert contacts.client.calls[0].kwargs == {"personDetails": {"firstName": "Ada"}}
