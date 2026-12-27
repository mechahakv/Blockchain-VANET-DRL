

from dataclasses import dataclass


@dataclass
class Feedback:

    feedback_id: str
    reporter_id: str
    target_vehicle_id: str
    timestamp: float
    
    actual_feedback: float
    reported_feedback: float
    
    feedback_type: str
    attack_label: str=None
    attack_active: bool= False


def generate_actual_feedback(rng):
    """
    Generates genuine feedback about a vehicle.
    Range: -1 to +1
    """

    actual_feedback = rng.uniform(-1.0, 1.0)

    return actual_feedback
