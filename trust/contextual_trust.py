
"""
Contextual Trust Calculation

Evaluates event category validity, event-location
plausibility and independent corroboration.
"""


def calculate_contextual_trust(
    event_is_valid,
    location_is_plausible,
    corroboration=None
):

    score = 1.0

    if not event_is_valid:
        score -= 0.5

    if not location_is_plausible:
        score -= 0.5

    if corroboration is None:
        score = 0.5 * score + 0.25

    else:
        if not 0.0 <= corroboration <= 1.0:
            raise ValueError("Corroboration must be between 0 and 1.")

        score = 0.5 * score + 0.5 * corroboration

    return max(0.0, min(1.0, score))
