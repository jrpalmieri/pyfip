"""Tests for the contact data models' conversion to and from FIP format."""

from pyfip.contacts_data import Address, ContactCustomField, PersonData, PersonDetails, Phone


def test_address_fip_format_uses_fip_field_names_and_omits_none():
    address = Address(address1="1 Main St", postal_code="12345", primary_phone=Phone(number="555-0100"))

    assert address.fip_format() == {
        "address1": "1 Main St",
        "postalCode": "12345",
        "primaryPhone": {"number": "555-0100"},
    }


def test_person_data_round_trip():
    original = PersonData(
        person_details=PersonDetails(
            first_name="Grace",
            last_name="Hopper",
            citizenship="US",
            work_address=Address(city="Arlington", country="US", email="grace@example.com"),
            custom_field=[ContactCustomField(name="Department", value="Engineering")],
        ),
        external_identifier="EXT-2",
    )

    restored = PersonData.from_zeep(original.fip_format())

    assert restored.external_identifier == "EXT-2"
    assert restored.person_details.first_name == "Grace"
    assert restored.person_details.last_name == "Hopper"
    assert restored.person_details.work_address.email == "grace@example.com"
    assert [(cf.name, cf.value) for cf in restored.person_details.custom_field] == [("Department", "Engineering")]
    assert restored.fip_format() == original.fip_format()


def test_person_details_from_zeep_requires_mandatory_fields():
    # citizenship and workAddress are required by FIP
    assert PersonDetails.from_zeep({"firstName": "NoAddress"}) is None
    assert PersonData.from_zeep(None) is None
