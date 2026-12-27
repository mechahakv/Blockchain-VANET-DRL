
def apply_bad_mouthing(
    actual_feedback,
    manipulation_amount=1.5
):
    """
    Generates misleading negative feedback
    about another vehicle.
    """

    reported_feedback = max(
        -1.0,
        actual_feedback - manipulation_amount
    )

    return reported_feedback
