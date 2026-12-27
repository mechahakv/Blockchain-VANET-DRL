#----------TESTING vehicle.py--------------#
# from environment.vehicle import Vehicle

# car1 = Vehicle("V1", 10, 20, speed=15)
# car2 = Vehicle("V2", 40, 20, speed=12)
# car3 = Vehicle("V3", 80, 30, speed=20, is_malicious=True)

# print("Vehicle 1:", car1.vehicle_id, car1.x, car1.y, car1.speed)
# print("Vehicle 2:", car2.vehicle_id, car2.x, car2.y, car2.speed)
# print("Vehicle 3:", car3.vehicle_id, car3.x, car3.y, car3.speed)

# print("Vehicle 3 malicious?", car3.is_malicious)
# print("Vehicle 1 neighbours:", car1.neighbours)

#-------------TESTING mobility.py--------------#


# from environment.vehicle import Vehicle
# from environment.mobility import update_vehicle

# # Create a vehicle at position (10, 20)
# car1 = Vehicle(
#     "V1",
#     10,
#     20,
#     speed=10,
#     acceleration=2
# )

# print("Before movement:")
# print("Position:", (car1.x, car1.y))
# print("Speed:", car1.speed)

# # Move the vehicle for one second
# update_vehicle(car1, dt=1.0)

# print("\nAfter 1 second:")
# print("Position:", (car1.x, car1.y))
# print("Speed:", car1.speed)

# for step in range(5):
#     update_vehicle(car1, dt=1.0)

#     print(
#         f"Step {step + 1}: "
#         f"Position=({car1.x:.2f}, {car1.y:.2f}), "
#         f"Speed={car1.speed:.2f}"
#     )


#-------------TESTING communication.py--------------#

# from environment.vehicle import Vehicle
# from environment.communication import (
#     calculate_distance,
#     find_neighbours
# )

# # Create three vehicles
# car1 = Vehicle("V1", 10, 20)
# car2 = Vehicle("V2", 40, 20)
# car3 = Vehicle("V3", 100, 20)

# vehicles = [car1, car2, car3]

# # Set the communication range
# communication_range = 50

# # Test the distance function
# print("Distance between V1 and V2:",
#       calculate_distance(car1, car2))

# # Detect neighbours
# find_neighbours(vehicles, communication_range)

# # Display the results
# for vehicle in vehicles:

#     neighbour_ids = [
#         neighbour.vehicle_id
#         for neighbour in vehicle.neighbours
#     ]

#     print(vehicle.vehicle_id, "neighbours:", neighbour_ids)



#-------------TESTING message.py--------------#

# from environment.vehicle import Vehicle
# from environment.communication import find_neighbours
# from environment.message import generate_message



# # Create vehicles
# car1 = Vehicle("V1", 10, 20)
# car2 = Vehicle("V2", 40, 20)
# car3 = Vehicle("V3", 100, 20)

# vehicles = [car1, car2, car3]

# # Detect neighbours
# find_neighbours(vehicles, communication_range=50)

# # Generate a message from V1 to V2
# if car2 in car1.neighbours:

#     message = generate_message(
#         message_id="M1",
#         sender=car1,
#         receiver=car2,
#         timestamp=1.0,
#         event_type="accident",
#         event_location=(25, 20),
#         confidence=0.9
#     )

#     print("Message generated successfully!")
#     print(message)

#     print("\nSender message history:")
#     print(car1.message_history)

# else:
#     print("V2 is outside V1's communication range.")

# from environment.message import (
#     generate_message,
#     deliver_message
# )
# delivered = deliver_message(message, car1, car2)

# print("\nMessage delivered:", delivered)
# print("V1 history length:", len(car1.message_history))
# print("V2 history length:", len(car2.message_history))


#-------------TESTING vanet_env.py--------------#

# from environment.vanet_env import VANETEnvironment


# # Create the environment
# env = VANETEnvironment(
#     num_vehicles=10,
#     communication_range=50,
#     dt=1.0,
#     seed=42,
#     malicious_rate=0.2,
#     attack_type="bad_mouthing",
#     # attack_type="sybil",
#     sybil_identity_count=3
# )

# print("Initial environment:")
# env.display_state()


# # Run three simulation steps
# for step_number in range(3):

#     messages = env.step()
    
#     for feedback in env.feedback_records:
#         print(
#         f"{feedback.feedback_id}: "
#         f"{feedback.reporter_id} -> "
#         f"{feedback.target_vehicle_id}, "
#         f"value={feedback.feedback_value}, "
#         f"attack={feedback.attack_label}"
#     )

#     print(f"\nMessages delivered: {len(messages)}")

#     for message in messages:
#         print(
#             f"{message.message_id}: "
#             f"{message.sender_id} -> {message.receiver_id}, "
#             f"event={message.event_type}",
#             f"actual={message.actual_event_type}, "
#             f"attack={message.attack_label}"
#             f"{message.message_id}: "
#             f"claimed_sender={message.sender_id}, "
#             f"physical_source={message.physical_source_id}, "
#             f"receiver={message.receiver_id}, "
#             f"attack={message.attack_label}"
#         )

#     env.display_state()



import os

from environment.vanet_env import VANETEnvironment


# Experiment configuration


VEHICLE_COUNTS = [100]
NUM_RUNS = 1
TOTAL_STEPS = 1000


# VEHICLE_COUNTS = [10, 50, 100, 500]

# NUM_RUNS = 3
# TOTAL_STEPS = 1000

COMMUNICATION_RANGE = 150
BASE_SEED = 42


def display_network_stats(env):

    all_nodes = env.vehicles + env.rsus

    total_nodes = len(all_nodes)

    isolated_nodes = sum(
        1 for node in all_nodes
        if len(node.neighbours) == 0
    )

    total_connections = sum(
        len(node.neighbours) for node in all_nodes
    )

    average_degree = (
        total_connections / total_nodes
        if total_nodes > 0 else 0
    )

    print("\nInitial Network Statistics")
    print("--------------------------")
    print(f"Total nodes       : {total_nodes}")
    print(f"Vehicles          : {len(env.vehicles)}")
    print(f"RSUs              : {len(env.rsus)}")
    print(f"Isolated nodes    : {isolated_nodes}")
    print(f"Average degree    : {average_degree:.2f}")


def run_experiments():

    for vehicle_count in VEHICLE_COUNTS:

        print("\n" + "=" * 45)
        print(f"EXPERIMENT: {vehicle_count} VEHICLES")
        print("=" * 45)

        for run_id in range(1, NUM_RUNS + 1):

            print(f"\nStarting Run {run_id}")

            seed = BASE_SEED + vehicle_count * 100 + run_id

            output_dir = os.path.join(
                "results",
                f"{vehicle_count}_vehicles",
                f"run_{run_id}"
            )

            env = VANETEnvironment(
                vehicle_count=vehicle_count,
                communication_range=COMMUNICATION_RANGE,
                seed=seed,
                output_dir=output_dir,
                malicious_rate=10,
                attack_type="on_off"
            )

            # Initialize the environment
            env.initialize()

            # Inspect initial network connectivity
            display_network_stats(env)
            
            inspect_network(env)

            # Run the simulation
            env.run(total_steps=TOTAL_STEPS)

            print(f"Results saved in: {output_dir}")
            
def inspect_network(env):
    
    print("\n--- NETWORK INSPECTION ---")

    for vehicle in env.vehicles:
        print(
            vehicle.vehicle_id,
            "Position:", round(vehicle.x, 2),
            "Neighbours:", [
                n.vehicle_id if hasattr(n, "vehicle_id")
                else n.rsu_id
                for n in vehicle.neighbours
            ]
        )

    print("\nRSU Positions:")

    for rsu in env.rsus:
        print(rsu.rsu_id, round(rsu.x, 2))


if __name__ == "__main__":
    run_experiments()
