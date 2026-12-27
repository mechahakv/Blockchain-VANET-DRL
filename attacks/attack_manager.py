from attacks.sybil import generate_sybil_identities

class AttackManager:

    ATTACK_TYPES = [
        "false_information",
        "bad_mouthing",
        "sybil",
        "on_off",
        "mixed"
    ]

    def __init__(self, vehicles, rng, malicious_rate=10, attack_type="random",sybil_identity_count=3):

        self.vehicles = vehicles
        self.rng = rng
        self.malicious_rate = malicious_rate
        self.attack_type = attack_type
        self.sybil_identity_count = sybil_identity_count

        # Validate malicious percentage
        if not 0 <= malicious_rate <= 100:
            raise ValueError("Malicious rate must be between 0 and 100")

        # Validate attack type
        if attack_type != "random" and attack_type not in self.ATTACK_TYPES:
            raise ValueError("Invalid attack type")

    def assign_malicious_vehicles(self):

        # Calculate number of malicious vehicles
        malicious_count = round(
            len(self.vehicles) * self.malicious_rate / 100
        )

        # Randomly select vehicles without replacement
        malicious_vehicles = self.rng.sample(
            self.vehicles,
            malicious_count
        )

        # Assign malicious status and attack type
        for vehicle in self.vehicles:

            vehicle.is_malicious = False
            vehicle.attack_type = None
            vehicle.attack_active = False

        for vehicle in malicious_vehicles:

            vehicle.is_malicious = True

            if self.attack_type == "random":
                vehicle.attack_type = self.rng.choice(self.ATTACK_TYPES)
            else:
                vehicle.attack_type = self.attack_type

        return malicious_vehicles

    def assign_sybil_identities(self):
        for vehicle in self.vehicles:

            vehicle.sybil_identities = []

            if (
                vehicle.is_malicious
                and vehicle.attack_type == "sybil"
            ):
                vehicle.sybil_identities = generate_sybil_identities(
                    physical_vehicle_id=vehicle.vehicle_id,
                    identity_count=self.sybil_identity_count
                )

        return self.vehicles