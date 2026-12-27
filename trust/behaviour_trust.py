
"""
Behavioural Trust Calculation

Measures the consistency of a vehicle's recent
reports using independently corroborated outcomes.
"""


def calculate_behavioural_trust(outcomes):

    if not outcomes:
        return 0.5

    if any(outcome not in (0, 1, 0.0, 1.0) for outcome in outcomes):
        raise ValueError("Outcomes must be either 0 or 1.")

    return sum(outcomes) / len(outcomes)
