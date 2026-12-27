
from environment.vehicle import Vehicle
from environment.rsu import RSU
from environment.communication import find_neighbours
from environment.message import generate_message, unicast_message

# Create vehicles
v1 = Vehicle("V1", 0, 0)
v2 = Vehicle("V2", 200, 0)

# Create RSU between the vehicles
r1 = RSU("R1", 100, 0)

vehicles = [v1, v2]
rsus = [r1]

# Discover neighbours
find_neighbours(vehicles, rsus, 110)

# Generate unicast message
message = generate_message(
    message_id="M4",
    sender=v1,
    receiver=v2,
    timestamp=4.0,
    event_type="accident",
    event_location=(200, 0),
    message_type="unicast"
)

# Send message through the RSU
path, hops = unicast_message(
    message,
    v1,
    v2,
    max_hops=3
)

if path:
    print("Message successfully delivered!")
    print("\nCommunication path:")

    for node in path:
        node_id = (
            node.vehicle_id
            if hasattr(node, "vehicle_id")
            else node.rsu_id
        )
        print(node_id, end=" -> ")

    print("\n\nTotal hops:", hops)

else:
    print("Message delivery failed!")
