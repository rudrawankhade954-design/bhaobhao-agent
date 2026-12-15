"""End-to-end conversation scenarios for the Bhao Bhao demo."""

from __future__ import annotations

import pytest

from app.Core.memory_store import InMemoryConversationStore
from app.Services.ai_provider import MockAIProvider
from app.Services.conversation_engine import BhaoBhaoConversationEngine


@pytest.fixture()
def engine() -> BhaoBhaoConversationEngine:
    return BhaoBhaoConversationEngine(
        store=InMemoryConversationStore(), provider=MockAIProvider()
    )


PHONE = "+91 7900118109"


def test_greeting_is_short_and_names_the_business(engine) -> None:
    result = engine.handle("scenario-greeting", "Hi")

    reply = result["response"]
    assert "Bhao Bhao" in reply
    assert len(reply) < 700
    assert "mock" in reply.casefold() or "prototype" in reply.casefold()


def test_pet_grooming_enquiry_asks_a_useful_follow_up(engine) -> None:
    result = engine.handle(
        "scenario-groom", "I want to book dog grooming for my labrador on Saturday"
    )

    reply = result["response"].casefold()
    assert "cannot" in reply or "can't" in reply
    assert "confirmed" not in reply or "cannot" in reply
    assert "grooming" in result["context"]["service"].casefold()
    assert result["context"]["date"] == "Saturday"


def test_pricing_question_quotes_only_listed_prices_with_a_caveat(engine) -> None:
    result = engine.handle("scenario-price", "How much is a full groom?")

    reply = result["response"]
    assert "₹2,199" in reply
    assert "listed" in reply.casefold()
    assert "confirm" in reply.casefold()
    assert "₹5,000" not in reply


def test_add_on_pricing_is_never_invented(engine) -> None:
    result = engine.handle("scenario-addon", "What is the rate for de-matting?")

    reply = result["response"]
    assert "₹899" in reply or "₹499" in reply
    assert "confirm" in reply.casefold()
    assert "guaranteed" not in reply.casefold()


def test_hours_answer_quotes_the_booking_windows_with_a_caveat(engine) -> None:
    result = engine.handle("scenario-hours", "What time are you open?")

    reply = result["response"]
    assert "10:00 AM" in reply
    assert "6:00 PM" in reply
    assert "4 hours" in reply
    assert "confirm" in reply.casefold() or "check" in reply.casefold()


def test_location_explains_the_in_home_service(engine) -> None:
    result = engine.handle("scenario-location", "Where are you located?")

    reply = result["response"]
    assert "home" in reply.casefold()
    assert "Lotus House" in reply
    assert "400020" in reply


def test_service_area_answer_does_not_confirm_a_pincode(engine) -> None:
    result = engine.handle("scenario-area", "Do you cover my pincode 400050?")

    reply = result["response"].casefold()
    assert "pincode" in reply
    assert "can't" in reply or "cannot" in reply
    assert "app.bhaobhao.in" in reply


def test_at_home_grooming_is_confirmed_as_the_service(engine) -> None:
    result = engine.handle("scenario-home", "Can you groom my dog at home?")

    reply = result["response"].casefold()
    assert "home" in reply
    assert "does not publish" not in reply
    assert "checks whether your pincode is serviceable" in reply


def test_booking_cannot_be_confirmed(engine) -> None:
    result = engine.handle(
        "scenario-booking",
        "Book me in for a full grooming tomorrow at 11am",
    )

    reply = result["response"].casefold()
    assert "cannot" in reply or "can't" in reply
    assert "confirmed" not in reply
    assert "app.bhaobhao.in" in reply


def test_policy_quotes_the_published_fees_without_acting(engine) -> None:
    result = engine.handle("scenario-policy", "What is your cancellation policy?")

    reply = result["response"]
    assert "₹200" in reply
    assert "₹300" in reply
    assert "cannot" in reply.casefold()


def test_health_question_refers_to_a_vet_and_gives_no_medical_advice(engine) -> None:
    result = engine.handle("scenario-health", "My dog has a rash, will grooming fix it?")

    reply = result["response"].casefold()
    assert "veterinarian" in reply or "vet" in reply
    assert "cannot" in reply or "can't" in reply


def test_human_handoff_is_honest(engine) -> None:
    result = engine.handle("scenario-human", "Can I speak to a human please?")

    reply = result["response"]
    assert "cannot transfer" in reply.casefold()
    assert PHONE in reply


def test_website_question_points_to_the_official_site(engine) -> None:
    result = engine.handle("scenario-website", "What is your website?")

    reply = result["response"].casefold()
    assert "bhao bhao" in reply or "bhaobhao" in reply
    # Meta-disclaimers ("can't"/"cannot") are now stripped from replies.
    # The response confirms the website and asks the user to check the app.
    assert "website" in reply or "official" in reply


def test_service_list_names_the_four_listed_grooming_services(engine) -> None:
    result = engine.handle("scenario-services", "What grooming services do you offer?")

    reply = result["response"].casefold()
    assert "full grooming" in reply
    assert "hair & hygiene" in reply
    assert "bath & hygiene" in reply
    assert "basic shower" in reply
