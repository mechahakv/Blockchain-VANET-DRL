
from dataclasses import dataclass
from collections import deque

@dataclass
class Message:

    # Message identification
    message_id: str
    sender_id: str
    timestamp: float

    # Original sender information
    sender_position: tuple
    
    
    # Event information
    event_type: str
    event_location: tuple
    confidence: float

    # Evaluation information
    actual_event_type: str
    ground_truth: bool

    # Communication information
    receiver_id: str = None
    message_type: str = "broadcast"
    
    # Attack-related information
    is_malicious: bool = False
    attack_type: str = None
    attack_active: bool = False
    
    physical_source_id: str = None
    
    # On-Off attack information
    behavior_state: str = None




def get_entity_id(entity):

    if hasattr(entity, "vehicle_id"):
        return entity.vehicle_id

    return entity.rsu_id


def generate_message(
    message_id,
    sender,
    receiver=None,
    timestamp=0.0,
    event_type=None,
    event_location=None,
    actual_event_type=None,
    confidence=1.0,
    ground_truth=True,
    message_type="broadcast",
    is_malicious=False,
    attack_type=None,
    attack_active=False,
    claimed_sender_id=None,
    physical_source_id=None,
    behavior_state=None
):

    

    message = Message(
        message_id=message_id,
        sender_id=claimed_sender_id or get_entity_id(sender),
        receiver_id=get_entity_id(receiver) if receiver else None,
        timestamp=timestamp,
        sender_position=(sender.x, sender.y),
        event_type=event_type,
        event_location=event_location,
        confidence=confidence,
        actual_event_type=actual_event_type,
        ground_truth=ground_truth,
        message_type=message_type,
        is_malicious=is_malicious,
        attack_type=attack_type,
        attack_active=attack_active,
        physical_source_id=physical_source_id or get_entity_id(sender),
        behavior_state=behavior_state
    )

    sender.message_history.append(message)

    return message



def broadcast_message(message, sender, max_hops=3):

    queue = deque([(sender, 0)])

    visited = {get_entity_id(sender)}
    reached_nodes = []
    hop_counts = {}

    while queue:

        current, current_hops = queue.popleft()

        if current_hops >= max_hops:
            continue

        for neighbour in current.neighbours:

            neighbour_id = get_entity_id(neighbour)

            if neighbour_id in visited:
                continue

            visited.add(neighbour_id)

            neighbour.message_history.append(message)
            reached_nodes.append(neighbour)

            next_hop = current_hops + 1
            hop_counts[neighbour_id] = next_hop

            queue.append((neighbour, next_hop))

    return reached_nodes, hop_counts



def unicast_message(message, sender, receiver, max_hops=3):

    sender_id = get_entity_id(sender)
    receiver_id = get_entity_id(receiver)

    # Validate the intended receiver
    if message.receiver_id != receiver_id:
        raise ValueError("Message receiver_id does not match destination")

    # Queue stores (current node, path taken)
    queue = deque([(sender, [sender])])

    visited = {sender_id}

    while queue:

        current, path = queue.popleft()

        current_hops = len(path) - 1

        if current_hops >= max_hops:
            continue

        for neighbour in current.neighbours:

            neighbour_id = get_entity_id(neighbour)

            if neighbour_id in visited:
                continue

            visited.add(neighbour_id)

            new_path = path + [neighbour]

            # Destination reached
            if neighbour_id == receiver_id:
                neighbour.message_history.append(message)
                return new_path, len(new_path) - 1

            # Intermediate node receives and forwards
            neighbour.message_history.append(message)

            queue.append((neighbour, new_path))

    # Destination not reachable within hop limit
    return None, None


def deliver_message(message, sender, receiver):

    if receiver not in sender.neighbours:
        return False

    receiver.message_history.append(message)

    return True
