
def apply_false_information(
    actual_event,
    possible_events,
    rng,
    attack_probability=0.7
):
    """
    Makes a malicious vehicle report an incorrect event.
    """

    # Decide whether the attack activates
    random_value = rng.random()

    if random_value >= attack_probability:
        return actual_event, False

    # Select events different from the actual event
    incorrect_events = [
        event
        for event in possible_events
        if event != actual_event
    ]

    # Select one incorrect event
    reported_event = rng.choice(incorrect_events)

    return reported_event, True
