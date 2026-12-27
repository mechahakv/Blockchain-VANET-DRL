
ON_OFF_PATTERN = [
    "L", "L", "L",
    "M", "M",
    "L", "L",
    "M", "M"
]


def get_on_off_state(current_step):
    """
    Returns the behaviour state of an On-Off attacker.

    L = Legitimate
    M = Malicious
    """

    pattern_index = (current_step - 1) % len(ON_OFF_PATTERN)

    return ON_OFF_PATTERN[pattern_index]
