
# import csv
# import os
# from dataclasses import asdict, is_dataclass


# class CSVLogger:

#     def __init__(self, output_dir="outputs"):

#         self.output_dir = output_dir
#         os.makedirs(self.output_dir, exist_ok=True)

#         self.messages_file = os.path.join(
#             self.output_dir, "messages.csv"
#         )

#         self.feedback_file = os.path.join(
#             self.output_dir, "feedback.csv"
#         )

#         self.vehicle_states_file = os.path.join(
#             self.output_dir, "vehicle_states.csv"
#         )
        
#         self.feedback_counter = 0

#         # Message CSV
#         self._create_file(
#             self.messages_file,
#             [
#                 "timestamp",
#                 "message_id",
#                 "sender_id",
#                 "physical_source_id",
#                 "receiver_id",
#                 "sender_position",
#                 "event_type",
#                 "event_location",
#                 "actual_event_type",
#                 "ground_truth",
#                 "confidence",
#                 "message_type",
#                 "is_malicious",
#                 "attack_type",
#                 "attack_active",
#                 "behavior_state"
#             ],
#         )

#         # Feedback CSV
#         self._create_file(
#             self.feedback_file,
#             [
#                 "feedback_id",
#                 "reporter_id",
#                 "target_vehicle_id",
#                 "timestamp",
#                 "actual_feedback",
#                 "reported_feedback",
#                 "feedback_type",
#                 "attack_label",
#                 "attack_active"
#             ],
#         )

#         # Vehicle states CSV
#         self._create_file(
#             self.vehicle_states_file,
#             [
#                 "timestamp",
#                 "vehicle_id",
#                 "x",
#                 "y",
#                 "speed",
#                 "acceleration",
#                 "is_malicious",
#             ],
#         )

#     def _create_file(self, filepath, fieldnames):

#         with open(filepath, "w", newline="") as file:

#             writer = csv.DictWriter(
#                 file,
#                 fieldnames=fieldnames
#             )

#             writer.writeheader()

#     def _append_row(self, filepath, row):

#         with open(filepath, "a", newline="") as file:

#             writer = csv.DictWriter(
#                 file,
#                 fieldnames=row.keys()
#             )

#             writer.writerow(row)

#     def log_message(self, message):

#         if is_dataclass(message):
#             message = asdict(message)

#         self._append_row(
#             self.messages_file,
#             {
#                 "timestamp": message.get("timestamp"),
#                 "message_id": message.get("message_id"),
#                 "sender_id": message.get("sender_id"),
#                 "physical_source_id": message.get("physical_source_id"),
#                 "receiver_id": message.get("receiver_id"),
#                 "sender_position": message.get("sender_position"),
#                 "event_type": message.get("event_type"),
#                 "event_location": message.get("event_location"),
#                 "actual_event_type": message.get("actual_event_type"),
#                 "ground_truth": message.get("ground_truth"),
#                 "confidence": message.get("confidence"),
#                 "message_type": message.get("message_type"),
                
#                 # Attack information
#                 "is_malicious": message.get("is_malicious"),
#                 "attack_type": message.get("attack_type"),
#                 "attack_active": message.get("attack_active"),
#                 "behavior_state": message.get("behavior_state"),
#             },
#         )

#     def log_feedback(self, feedback):

#         if is_dataclass(feedback):
#             feedback = asdict(feedback)

#         self._append_row(
#             self.feedback_file,
#             {
#                 "feedback_id": feedback.get("feedback_id"),
#                 "reporter_id": feedback.get("reporter_id"),
#                 "target_vehicle_id": feedback.get("target_vehicle_id"),
#                 "timestamp": feedback.get("timestamp"),
#                 "actual_feedback": feedback.get("actual_feedback"),
#                 "reported_feedback": feedback.get("reported_feedback"),
#                 "feedback_type": feedback.get("feedback_type"),
#                 "attack_label": feedback.get("attack_label"),
#                 "attack_active": feedback.get("attack_active"),
#             },
#         )

#     def log_vehicle_state(self, vehicle, timestamp):

#         self._append_row(
#             self.vehicle_states_file,
#             {
#                 "timestamp": timestamp,
#                 "vehicle_id": vehicle.vehicle_id,
#                 "x": vehicle.x,
#                 "y": vehicle.y,
#                 "speed": vehicle.speed,
#                 "acceleration": vehicle.acceleration,
#                 "is_malicious": vehicle.is_malicious,
#             },
#         )


import csv
import json
import os
from dataclasses import asdict, is_dataclass


class CSVLogger:

    def __init__(self, output_dir="outputs"):

        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

        # Individual CSV files
        self.messages_file = os.path.join(
            self.output_dir, "messages.csv"
        )

        self.feedback_file = os.path.join(
            self.output_dir, "feedback.csv"
        )

        self.vehicle_states_file = os.path.join(
            self.output_dir, "vehicle_states.csv"
        )

        self.trust_file = os.path.join(
            self.output_dir, "trust.csv"
        )

        # Message CSV
        self._create_file(
            self.messages_file,
            [
                "timestamp",
                "message_id",
                "sender_id",
                "physical_source_id",
                "receiver_id",
                "sender_position",
                "event_type",
                "event_location",
                "actual_event_type",
                "ground_truth",
                "confidence",
                "message_type",
                "is_malicious",
                "attack_type",
                "attack_active",
                "behavior_state"
            ]
        )

        # Feedback CSV
        self._create_file(
            self.feedback_file,
            [
                "feedback_id",
                "reporter_id",
                "target_vehicle_id",
                "timestamp",
                "actual_feedback",
                "reported_feedback",
                "feedback_type",
                "attack_label",
                "attack_active"
            ]
        )

        # Vehicle states CSV
        self._create_file(
            self.vehicle_states_file,
            [
                "timestamp",
                "vehicle_id",
                "x",
                "y",
                "speed",
                "acceleration",
                "is_malicious"
            ]
        )

        # Trust CSV
        self._create_file(
            self.trust_file,
            [
                "timestamp",
                "message_id",
                "vehicle_id",
                "consistent_interactions",
                "inconsistent_interactions",
                "direct_trust",
                "behavioural_trust",
                "contextual_trust",
                "historical_trust",
                "trust_score"
            ]
        )

    # -------------------------------------------------
    # Common helper methods
    # -------------------------------------------------

    @staticmethod
    def _create_file(filepath, fieldnames):

        # Create header only if file does not exist or is empty.
        file_is_empty = (
            not os.path.exists(filepath)
            or os.path.getsize(filepath) == 0
        )

        if file_is_empty:
            with open(
                filepath, "w", newline="", encoding="utf-8"
            ) as file:

                writer = csv.DictWriter(
                    file,
                    fieldnames=fieldnames
                )

                writer.writeheader()

    @staticmethod
    def _convert_to_dict(data):

        if is_dataclass(data):
            return asdict(data)

        if isinstance(data, dict):
            return data

        raise TypeError("Expected a dataclass or dictionary.")

    @staticmethod
    def _serialize(value):

        if isinstance(value, (tuple, list, dict)):
            return json.dumps(value)

        return value

    @staticmethod
    def _append_row(filepath, fieldnames, row):

        # Keep every row aligned with the CSV header.
        complete_row = {
            field: CSVLogger._serialize(row.get(field, ""))
            for field in fieldnames
        }

        with open(
            filepath, "a", newline="", encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writerow(complete_row)

    # -------------------------------------------------
    # 1. MESSAGE LOGGING
    # -------------------------------------------------

    def log_message(self, message):

        message = self._convert_to_dict(message)

        fields = [
            "timestamp",
            "message_id",
            "sender_id",
            "physical_source_id",
            "receiver_id",
            "sender_position",
            "event_type",
            "event_location",
            "actual_event_type",
            "ground_truth",
            "confidence",
            "message_type",
            "is_malicious",
            "attack_type",
            "attack_active",
            "behavior_state"
        ]

        row = {
            field: message.get(field, "")
            for field in fields
        }

        self._append_row(
            self.messages_file,
            fields,
            row
        )

    # -------------------------------------------------
    # 2. FEEDBACK LOGGING
    # -------------------------------------------------

    def log_feedback(self, feedback):

        feedback = self._convert_to_dict(feedback)

        fields = [
            "feedback_id",
            "reporter_id",
            "target_vehicle_id",
            "timestamp",
            "actual_feedback",
            "reported_feedback",
            "feedback_type",
            "attack_label",
            "attack_active"
        ]

        row = {
            field: feedback.get(field, "")
            for field in fields
        }

        self._append_row(
            self.feedback_file,
            fields,
            row
        )

    # -------------------------------------------------
    # 3. VEHICLE STATE LOGGING
    # -------------------------------------------------

    def log_vehicle_state(self, vehicle, timestamp):

        fields = [
            "timestamp",
            "vehicle_id",
            "x",
            "y",
            "speed",
            "acceleration",
            "is_malicious"
        ]

        row = {
            "timestamp": timestamp,
            "vehicle_id": vehicle.vehicle_id,
            "x": vehicle.x,
            "y": vehicle.y,
            "speed": vehicle.speed,
            "acceleration": vehicle.acceleration,
            "is_malicious": vehicle.is_malicious
        }

        self._append_row(
            self.vehicle_states_file,
            fields,
            row
        )

    # -------------------------------------------------
    # 4. TRUST LOGGING
    # -------------------------------------------------

    def log_trust(self, trust_record, message_id=None, timestamp=None):

        fields = [
            "timestamp",
            "message_id",
            "vehicle_id",
            "consistent_interactions",
            "inconsistent_interactions",
            "direct_trust",
            "behavioural_trust",
            "contextual_trust",
            "historical_trust",
            "trust_score"
        ]

        row = {
            "timestamp": timestamp if timestamp is not None else "",
            "message_id": message_id if message_id is not None else "",
            "vehicle_id": getattr(trust_record, "vehicle_id", ""),
            "consistent_interactions": getattr(
                trust_record, "consistent_interactions", ""
            ),
            "inconsistent_interactions": getattr(
                trust_record, "inconsistent_interactions", ""
            ),
            "direct_trust": getattr(
                trust_record, "direct_trust", ""
            ),
            "behavioural_trust": getattr(
                trust_record, "behavioural_trust", ""
            ),
            "contextual_trust": getattr(
                trust_record, "contextual_trust", ""
            ),
            "historical_trust": getattr(
                trust_record, "historical_trust", ""
            ),
            "trust_score": getattr(
                trust_record, "trust_score", ""
            )
        }

        self._append_row(
            self.trust_file,
            fields,
            row
        )

