
"""
Historical Trust Calculation

Uses an Exponential Moving Average (EMA)
to preserve a vehicle's trust history.
"""


def update_historical_trust(
    previous_trust,
    current_trust,
    alpha=0.8
):

    if not 0.0 <= alpha <= 1.0:
        raise ValueError("Alpha must be between 0 and 1.")

    if not 0.0 <= previous_trust <= 1.0:
        raise ValueError("Previous trust must be between 0 and 1.")

    if not 0.0 <= current_trust <= 1.0:
        raise ValueError("Current trust must be between 0 and 1.")

    return (
        alpha * previous_trust
        + (1.0 - alpha) * current_trust
    )
