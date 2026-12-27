
from environment.vehicle import Vehicle
from environment.rsu import RSU
from environment.communication import find_neighbours
from environment.message import generate_message, broadcast_message


# Create vehicles
v1 = Vehicle("V1", 0, 0)
v2 = Vehicle("V2", 100, 0)
v3 = Vehicle("V3", 200, 0)
v4 = Vehicle("V4", 300, 0)

# Create RSUs
r1 = RSU("R1", 150, 50)

vehicles = [v1, v2, v3, v4]
rsus = [r1]

# Discover neighbours
find_neighbours(vehicles, rsus, 150)

# Generate broadcast message
message = generate_message(
    message_id="M1",
    sender=v1,
    timestamp=1.0,
    event_type="accident",
    event_location=(50, 0),
    message_type="broadcast"
)

# Broadcast the message
reached_nodes, hop_counts= broadcast_message(
    message,
    v1,
    max_hops=3
)

# Display results
# print("Broadcast reached:")

# for node in reached_nodes:
#     print(node.vehicle_id if hasattr(node, "vehicle_id") else node.rsu_id)

print("\nHop count distribution:")

for node_id, hops in hop_counts.items():
    print(node_id, "->", hops, "hops")
