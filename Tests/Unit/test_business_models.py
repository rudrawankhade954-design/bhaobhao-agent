from __future__ import annotations

from app.Services.knowledge import load_evidence_ledger, load_knowledge, load_sources


def test_profile_loads_verified_business_identity() -> None:
    profile = load_knowledge()

    assert profile.name == "Bhao Bhao"
    assert profile.website == "https://bhaobhao.in/"
    assert "official" in profile.website_status.casefold()

    location = profile.fact("location")
    assert location is not None
    assert "Lotus House" in location.value
    assert "New Marine Lines" in location.value
    assert "400020" in location.value
    assert location.safe_to_state is True

    identity = profile.fact("identity")
    assert identity is not None
    assert "in-home" in identity.value.casefold()


def test_every_fact_has_provenance_and_a_source_date() -> None:
    profile = load_knowledge()

    assert profile.facts
    for fact in profile.facts:
        assert fact.key, "fact key missing"
        assert fact.value, fact.key
        assert fact.confidence, fact.key
        assert fact.source_url and fact.source_url.startswith("https://"), fact.key
        assert fact.source_date == "2026-12-14", fact.key
        assert isinstance(fact.safe_to_state, bool)


def test_contact_facts_are_safe_to_state() -> None:
    profile = load_knowledge()

    for key in (
        "phone",
        "whatsapp",
        "email",
        "website",
        "location",
        "hours",
        "services",
        "booking",
        "pricing",
        "cancellation",
    ):
        fact = profile.fact(key)
        assert fact is not None, key
        assert fact.safe_to_state is True, key

    phone = profile.fact("phone")
    assert phone is not None
    assert "+91 7900118109" in phone.value

    whatsapp = profile.fact("whatsapp")
    assert whatsapp is not None
    assert "917900118109" in whatsapp.value

    email = profile.fact("email")
    assert email is not None
    assert "contact@bhaobhao.in" in email.value


def test_appointment_windows_are_recorded_as_a_booking_flow_listing() -> None:
    profile = load_knowledge()

    hours = profile.fact("hours")
    assert hours is not None
    assert "10:00 AM" in hours.value
    assert "6:00 PM" in hours.value
    assert "4 hours" in hours.value
    assert "booking app" in hours.caveat.casefold()


def test_services_cover_the_four_listed_grooming_services() -> None:
    profile = load_knowledge()

    services = profile.fact("services")
    assert services is not None

    text = services.value.casefold()
    for term in (
        "full grooming",
        "hair & hygiene",
        "bath & hygiene",
        "basic shower",
        "anti-tick",
        "de-matting",
    ):
        assert term in text, term

    pets = profile.fact("pets")
    assert pets is not None
    assert "dogs" in pets.value.casefold()
    assert "cats" in pets.value.casefold()


def test_packages_carry_the_published_listed_prices() -> None:
    profile = load_knowledge()

    labels = {item.label for item in profile.packages}
    assert {"Full Grooming", "Hair & Hygiene", "Bath & Hygiene", "Basic shower"} <= labels

    prices = {item.label: item.price for item in profile.packages}
    assert prices["Full Grooming"] == "₹2,199"
    assert prices["Hair & Hygiene"] == "₹1,799"
    assert prices["Bath & Hygiene"] == "₹1,599"
    assert prices["Basic shower"] == "₹999"

    for item in profile.packages:
        assert item.safe_to_state is True, item.label
        assert "app.bhaobhao.in" in (item.source_url or ""), item.label
        assert item.source_date == "2026-12-14", item.label
        assert item.caveat, item.label


def test_pricing_fact_records_listed_prices_and_inclusions() -> None:
    profile = load_knowledge()

    pricing = profile.fact("pricing")
    assert pricing is not None
    assert "₹2,199" in pricing.value
    assert "inclusive of taxes" in pricing.value.casefold()
    assert "final price" in pricing.caveat.casefold()
    assert pricing.safe_to_state is True


def test_booking_fact_describes_the_booking_app_not_a_live_check() -> None:
    profile = load_knowledge()

    booking = profile.fact("booking")
    assert booking is not None
    lowered = booking.value.casefold()
    assert "app.bhaobhao.in" in lowered
    assert "serviceable" in lowered
    assert "cannot" in booking.caveat.casefold()


def test_service_area_fact_records_the_pincode_check() -> None:
    profile = load_knowledge()

    area = profile.fact("service_area")
    assert area is not None
    lowered = area.value.casefold()
    assert "pincode" in lowered
    assert "serviceable" in lowered
    assert "cannot check" in area.caveat.casefold()


def test_cancellation_fact_records_the_published_fees() -> None:
    profile = load_knowledge()

    cancellation = profile.fact("cancellation")
    assert cancellation is not None
    assert "₹200" in cancellation.value
    assert "₹300" in cancellation.value
    assert "cannot" in cancellation.caveat.casefold()


def test_unknown_topics_cover_live_and_sensitive_claims() -> None:
    profile = load_knowledge()
    joined = " ".join(profile.unknown_topics).casefold()

    for term in (
        "availability",
        "refund",
        "payment",
        "pincode",
        "discounts",
        "handoff",
        "medical",
    ):
        assert term in joined, term


def test_sources_are_public_and_dated() -> None:
    sources = load_sources()

    assert len(sources) >= 3
    assert all(source["source"].startswith("https://") for source in sources)
    assert all(source["fetched"] == "2026-12-14" for source in sources)


def test_evidence_ledger_has_public_sources_and_conservative_flags() -> None:
    ledger = load_evidence_ledger()

    assert ledger
    allowed = {"verified", "third_party_editorial", "third_party_directory"}
    for entry in ledger:
        assert entry["source"].startswith("https://")
        assert entry["status"] in allowed
        assert isinstance(entry["safe_to_state"], bool)
