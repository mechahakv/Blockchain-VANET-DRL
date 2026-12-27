
import math


def calculate_distance(entity1, entity2):

    dx = entity1.x - entity2.x
    dy = entity1.y - entity2.y

    distance = math.sqrt(dx**2 + dy**2)

    return distance


def find_neighbours(vehicles, rsus, communication_range):

    # Clear previous neighbour lists
    for vehicle in vehicles:
        vehicle.neighbours = []

    for rsu in rsus:
        rsu.neighbours = []

    # V2V and V2I discovery
    for vehicle in vehicles:

        # Check other vehicles (V2V)
        for other_vehicle in vehicles:

            if vehicle.vehicle_id == other_vehicle.vehicle_id:
                continue

            distance = calculate_distance(
                vehicle,
                other_vehicle
            )

            if distance <= communication_range:
                vehicle.neighbours.append(other_vehicle)

        # Check RSUs (V2I)
        for rsu in rsus:

            distance = calculate_distance(vehicle, rsu)

            if distance <= communication_range:
                vehicle.neighbours.append(rsu)
                rsu.neighbours.append(vehicle)

    return vehicles, rsus

