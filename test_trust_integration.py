
from environment.vehicle import Vehicle
from environment.message import generate_message
from trust.trust_manager import TrustManager


def test_initial_trust():

    sender = Vehicle("V1", 10, 0, speed=10)
    receiver = Vehicle("V2", 20, 0, speed=10)

    manager = TrustManager()

    message = generate_message(
        message_id="M1",
        sender=sender,
        timestamp="2026-01-01 08:00:01",
        event_type="Accident",
        actual_event_type="Accident",
        event_location=(20, 0),
        ground_truth=True
    )

    record = manager.process_message(
        sender,
        [receiver],
        message
    )

    assert record is not None
    assert record.direct_trust == 0.5
    assert 0 <= record.trust_score <= 1

    print("Initial trust test passed!")
    print("Trust score:", record.trust_score)


def test_duplicate_message():

    sender = Vehicle("V1", 10, 0, speed=10)
    receiver = Vehicle("V2", 20, 0, speed=10)

    manager = TrustManager()

    message = generate_message(
        message_id="M1",
        sender=sender,
        timestamp="2026-01-01 08:00:01",
        event_type="Accident",
        event_location=(20, 0),
        actual_event_type="Accident",
        ground_truth=True
    )

    first_record = manager.process_message(
        sender, [receiver], message
    )

    first_score = first_record.trust_score

    second_record = manager.process_message(
        sender, [receiver], message
    )

    assert first_score == second_record.trust_score
    assert second_record.consistent_interactions == 0

    print("Duplicate message test passed!")


if __name__ == "__main__":
    test_initial_trust()
    test_duplicate_message()
    print("\\nAll trust tests passed!")
