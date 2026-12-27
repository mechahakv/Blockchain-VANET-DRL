
from environment.vehicle import Vehicle
from environment.communication import find_neighbours
from environment.message import generate_message, unicast_message

# Create five vehicles in a straight line
v1 = Vehicle("V1", 0, 0)
v2 = Vehicle("V2", 100, 0)
v3 = Vehicle("V3", 200, 0)
v4 = Vehicle("V4", 300, 0)
v5 = Vehicle("V5", 400, 0)

vehicles = [v1, v2, v3, v4, v5]
rsus = []

# Communication range = 150
find_neighbours(vehicles, rsus, 150)

# Generate message from V1 to V5
message = generate_message(
    message_id="M3",
    sender=v1,
    receiver=v5,
    timestamp=3.0,
    event_type="accident",
    event_location=(400, 0),
    message_type="unicast"
)

# Try sending with maximum 3 hops
path, hops = unicast_message(
    message,
    v1,
    v5,
    max_hops=3
)

if path:
    print("Message successfully delivered!")
    print("Total hops:", hops)
else:
    print("Message delivery failed!")
    print("Reason: Receiver is beyond maximum hop limit.")
