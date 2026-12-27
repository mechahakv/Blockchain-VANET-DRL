
from environment.vehicle import Vehicle
from environment.rsu import RSU
from environment.communication import find_neighbours
from environment.message import generate_message, unicast_message

# Create vehicles
v1 = Vehicle("V1", 0, 0)
v2 = Vehicle("V2", 100, 0)
v3 = Vehicle("V3", 200, 0)
v4 = Vehicle("V4", 300, 0)

# Create RSU
r1 = RSU("R1", 150, 50)

vehicles = [v1, v2, v3, v4]
rsus = [r1]

# Discover neighbours
find_neighbours(vehicles, rsus, 150)

# Generate unicast message from V1 to V4
message = generate_message(
    message_id="M2",
    sender=v1,
    receiver=v4,
    timestamp=2.0,
    event_type="accident",
    event_location=(300, 0),
    message_type="unicast"
)

# Send message
path, hops = unicast_message(
    message,
    v1,
    v4,
    max_hops=3
)

# Display results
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
    print("Receiver not reachable within hop limit.")
