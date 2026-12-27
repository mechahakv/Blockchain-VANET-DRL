
import math
import random

from .vehicle import Vehicle
from .rsu import RSU
from .communication import find_neighbours
from .mobility import update_vehicle
from datetime import datetime, timedelta
from attacks.attack_manager import AttackManager
from attacks.false_information import apply_false_information
from .feedback import Feedback, generate_actual_feedback
from attacks.bad_mouthing import apply_bad_mouthing
from attacks.on_off import get_on_off_state


from .message import (
    generate_message,
    broadcast_message,
    unicast_message
)

from .csv_logger import CSVLogger
from trust.trust_manager import TrustManager

class VANETEnvironment:

    def __init__(self, vehicle_count, communication_range=150, seed=None,output_dir="outputs",malicious_rate=10,
    attack_type="random"):

        # Simulation configuration
        self.vehicle_count = vehicle_count
        self.road_length = 1000 * vehicle_count
        self.rsu_count = math.ceil(vehicle_count / 10)
        self.communication_range = communication_range
        self.logger = CSVLogger(output_dir)
        self.malicious_rate = malicious_rate
        self.attack_type = attack_type
        
        # Message generation
        self.event_types = [
            "Accident",
            "Traffic Congestion",
            "Road Blockage",
            "Emergency Vehicle",
            "Road Hazard"
        ]
        # Random number generator
        self.rng = random.Random(seed)
        
        self.message_counter = 0
        self.message_timer = self.rng.randint(1, 10)
        self.current_step = 0
        self.start_time = datetime(2026, 1, 1, 8, 0, 0)
        self.simulation_time = 0.0
        self.feedback_counter = 0
        # Entity collections
        self.vehicles = []
        self.rsus = []

    def initialize_vehicles(self):

        self.vehicles = []

        for i in range(self.vehicle_count):

            vehicle = Vehicle(
                vehicle_id=f"V{i + 1}",
                x=self.rng.uniform(0, self.road_length),
                y=0,
                speed=self.rng.uniform(10, 70),
                acceleration=self.rng.uniform(-2, 2),
                trust_score=1.0,
                is_malicious=False
            )

            self.vehicles.append(vehicle)

    def initialize_rsus(self):

        self.rsus = []

        section_length = self.road_length / self.rsu_count

        for i in range(self.rsu_count):

            rsu_position = (i + 0.5) * section_length

            rsu = RSU(
                rsu_id=f"R{i + 1}",
                x=rsu_position,
                y=0
            )

            self.rsus.append(rsu)


    def initialize_network(self):
            
            self.vehicles, self.rsus = find_neighbours(
                self.vehicles,
                self.rsus,
                self.communication_range
        )
            
    def initialize(self):

        # Step 1: Create vehicles
        self.initialize_vehicles()

        # Step 2: Create attack manager
        self.attack_manager = AttackManager(
            vehicles=self.vehicles,
            rng=self.rng,
            malicious_rate=self.malicious_rate,
            attack_type=self.attack_type
        )

        # Step 3: Select malicious vehicles and assign attacks
        malicious_vehicles = self.attack_manager.assign_malicious_vehicles()
        self.attack_manager.assign_sybil_identities()

        print("\nMalicious Vehicle Assignments")
        print("-----------------------------")

        for vehicle in malicious_vehicles:
            print(f"{vehicle.vehicle_id} -> {vehicle.attack_type}")

        print("\nSybil Identity Assignments")
        print("--------------------------")

        for vehicle in self.vehicles:
            if vehicle.sybil_identities:
                print(
                    f"{vehicle.vehicle_id} -> "
                    f"{vehicle.sybil_identities}"
                )
        
        
        
        # Step 4: Initialize RSUs
        self.initialize_rsus()

        # Step 5: Establish communication network
        self.initialize_network()
        
        # Step 6: Initialize global trust manager
        self.trust_manager = TrustManager()

        print("\nAttack Configuration")
        print("--------------------")
        print(f"Total vehicles     : {self.vehicle_count}")
        print(f"Malicious vehicles : {len(malicious_vehicles)}")
        print(f"Malicious rate     : {self.malicious_rate}%")

    
    
    
    
    
    def update_mobility(self, dt=1.0, max_speed=70.0):

        # Update the position of every vehicle
        for vehicle in self.vehicles:

            update_vehicle(
                vehicle,
                dt=dt,
                max_speed=max_speed,
                road_length=self.road_length
            )

        # Refresh the communication network
        self.initialize_network()
                
        # Generate formatted simulation timestamp
        timestamp = self.start_time + timedelta(
            seconds=self.simulation_time
        )
        timestamp = timestamp.strftime("%Y-%m-%d %H:%M:%S")
        
        

        for vehicle in self.vehicles:
    
            self.logger.log_vehicle_state(
            vehicle,
            timestamp
        )
        
        
        
    def step(self, dt=1.0):
        self.simulation_time += dt
        self.current_step += 1
        self.update_mobility(dt=dt)
        self.update_message_generation()
        self.generate_random_feedback()
        
    
    def generate_random_message(self):

        # Select a random sender
        sender = self.rng.choice(self.vehicles)
        
        claimed_sender_id = None
        physical_source_id = sender.vehicle_id

        if sender.is_malicious and sender.attack_type == "sybil":
            claimed_sender_id = self.rng.choice(sender.sybil_identities)

        behavior_state = None

        if sender.is_malicious and sender.attack_type == "on_off":
            behavior_state = get_on_off_state(self.current_step)
        
        # Randomly select broadcast or unicast
        message_type = self.rng.choice(["broadcast", "unicast"])

        # Select a receiver for unicast
        receiver = None

        if message_type == "unicast":

            possible_receivers = [
                vehicle for vehicle in self.vehicles
                if vehicle != sender
            ]

            receiver = self.rng.choice(possible_receivers)

        # Generate a unique message ID
        self.message_counter += 1
        message_id = f"M{self.message_counter}"

        # Generate the actual event (ground truth)
        actual_event_type = self.rng.choice(self.event_types)

        # Initially, reported event is the same as actual event
        reported_event_type = actual_event_type
        attack_active = False

        # Apply false information attack if assigned
        if sender.is_malicious and sender.attack_type == "false_information":

            reported_event_type, attack_active = apply_false_information(
                actual_event=actual_event_type,
                possible_events=self.event_types,
                rng=self.rng,
                attack_probability=0.7
            )
            
        elif sender.is_malicious and sender.attack_type == "on_off":
    
            if behavior_state == "M":
                reported_event_type, attack_active = apply_false_information(
                    actual_event=actual_event_type,
                    possible_events=self.event_types,
                    rng=self.rng,
                    attack_probability=1.0
            )

        else:
            reported_event_type = actual_event_type
            attack_active = False
        
        
        # Sybil Attack
        if sender.is_malicious and sender.attack_type == "sybil":
            attack_active = True
            
        if attack_active:
            print(
                f"{sender.attack_type.upper()} ATTACK: {sender.vehicle_id} | "
                f"State: {behavior_state} | "
                f"Actual: {actual_event_type} | "
                f"Reported: {reported_event_type}"
            )
        
        
        event_location = (
            self.rng.uniform(0, self.road_length),
            0
        )

        confidence = self.rng.uniform(0, 1)
        timestamp = self.start_time + timedelta(seconds=self.simulation_time)

        # Create the message
        # Create the message
        message = generate_message(
            message_id=message_id,
            sender=sender,
            receiver=receiver,
            timestamp=timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            event_type=reported_event_type,
            event_location=event_location,
            confidence=confidence,
            message_type=message_type,
            actual_event_type=actual_event_type,
            ground_truth=True,
            is_malicious=sender.is_malicious,
            attack_type=sender.attack_type,
            attack_active=attack_active,
            claimed_sender_id=claimed_sender_id,
            physical_source_id=physical_source_id,
            behavior_state=behavior_state
        )

        self.logger.log_message(message)
        
        # Transmit the message
        
        # Transmit the message
        if message_type == "broadcast":

            reached_nodes, hop_counts = broadcast_message(
                message,
                sender,
                max_hops=3
            )

            # Every reached node contributes evidence.
            recipients = reached_nodes

        else:

            path, hops = unicast_message(
                message,
                sender,
                receiver,
                max_hops=3
            )

            # Exclude the sender from the receiving nodes.
            recipients = path[1:] if path else []

        # Update global trust once per message.
        trust_record = None
        if recipients:
            trust_record = self.trust_manager.process_message(
                sender=sender,
                receivers=recipients,
                message=message
            )

        # Log the already-calculated trust values
        if trust_record is not None:
            
            self.logger.log_trust(
                trust_record=trust_record,
                message_id=message.message_id,
                timestamp=message.timestamp
            )

            print(
                f"TRUST UPDATE: {sender.vehicle_id} | "
                f"Trust Score: {trust_record.trust_score:.3f}"
            )


        if message_type == "broadcast":
            return message, reached_nodes

        return message, path


    def update_message_generation(self):
    
        self.message_timer -= 1

        if self.message_timer <= 0:

            self.generate_random_message()

            # Schedule the next message
            self.message_timer = self.rng.randint(1, 10)
            
    def run(self, total_steps=1000, dt=1.0):
    
        for _ in range(total_steps):
            self.step(dt=dt)

        print("Simulation completed!")
        
        
    def generate_random_feedback(self):
        # Select malicious vehicles assigned to bad-mouthing
        attackers = [
            vehicle for vehicle in self.vehicles
            if vehicle.is_malicious
            and vehicle.attack_type == "bad_mouthing"
        ]

        # Select legitimate vehicles as feedback targets
        targets = [
            vehicle for vehicle in self.vehicles
            if not vehicle.is_malicious
        ]

        # Stop if no suitable attacker or target exists
        if not attackers or not targets:
            return None

        # Select reporter and target
        reporter = self.rng.choice(attackers)
        target = self.rng.choice(targets)

        # Generate genuine feedback
        actual_feedback = generate_actual_feedback(self.rng)

        # Apply bad-mouthing manipulation
        reported_feedback = apply_bad_mouthing(
            actual_feedback=actual_feedback,
            manipulation_amount=1.5
        )

        # Create feedback record
        feedback = Feedback(
            feedback_id=f"F{self.feedback_counter + 1}",
            reporter_id=reporter.vehicle_id,
            target_vehicle_id=target.vehicle_id,
            timestamp=str(self.start_time + timedelta(seconds=self.simulation_time)),
            actual_feedback=actual_feedback,
            reported_feedback=reported_feedback,
            feedback_type="reputation",
            attack_label="bad_mouthing",
            attack_active=True
        )

        self.feedback_counter += 1

        # Save feedback to CSV
        self.logger.log_feedback(feedback)

        print(
            f"BAD-MOUTHING ATTACK: {reporter.vehicle_id} -> {target.vehicle_id} | "
            f"Actual: {actual_feedback:.2f} | "
            f"Reported: {reported_feedback:.2f}"
        )

        return feedback