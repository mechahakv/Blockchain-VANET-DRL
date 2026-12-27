
from collections import defaultdict, deque
from dataclasses import dataclass, asdict
from datetime import datetime
import math

# Import individual trust calculation modules
from .direct_trust import calculate_direct_trust
from .behaviour_trust import calculate_behavioural_trust
from .contextual_trust import calculate_contextual_trust
from .historical_trust import update_historical_trust


@dataclass
class TrustRecord:
    vehicle_id: str
    direct_trust: float = 0.5
    behavioural_trust: float = 0.5
    contextual_trust: float = 0.5
    historical_trust: float = 0.5
    trust_score: float = 0.5
    consistent_interactions: int = 0
    inconsistent_interactions: int = 0


class TrustManager:
    """
    Global trust management for VANET vehicles.

    - One global trust record per physical vehicle.
    - Evidence from multiple receivers is aggregated.
    - Each independent physical source counts only once per message.
    - Each message updates global trust at most once.
    - Ground truth and attack-related labels are never used.
    """

    VALID_EVENTS = {
        "Accident",
        "Traffic Congestion",
        "Road Blockage",
        "Emergency Vehicle",
        "Road Hazard",
    }

    def __init__(
        self,
        weights=None,
        history_alpha=0.8,
        corroboration_window=5.0,
        location_tolerance=50.0,
    ):

        self.weights = weights or {
            "direct": 0.30,
            "behavioural": 0.25,
            "contextual": 0.25,
            "historical": 0.20,
        }

        required_weights = {
            "direct", "behavioural",
            "contextual", "historical"
        }

        if set(self.weights) != required_weights:
            raise ValueError("Exactly four trust weights are required.")

        if any(weight < 0 for weight in self.weights.values()):
            raise ValueError("Trust weights cannot be negative.")

        if not math.isclose(
            sum(self.weights.values()), 1.0, abs_tol=1e-9
        ):
            raise ValueError("Trust weights must sum to 1.0.")

        if self.weights["direct"] + self.weights["behavioural"] + self.weights["contextual"] == 0:
            raise ValueError("At least one evidence weight must be positive.")

        if not 0.0 <= history_alpha <= 1.0:
            raise ValueError("history_alpha must be between 0 and 1.")

        self.history_alpha = history_alpha
        self.corroboration_window = corroboration_window
        self.location_tolerance = location_tolerance

        # One global record per physical vehicle.
        self.records = {}

        # Observation history maintained separately for each receiver.
        self.observations = defaultdict(
            lambda: deque(maxlen=200)
        )

        # Last 10 corroborated outcomes per physical vehicle.
        self.behaviour_history = defaultdict(
            lambda: deque(maxlen=10)
        )

        # Prevent duplicate processing of messages.
        self.processed_messages = set()

    @staticmethod
    def _entity_id(entity):
        if hasattr(entity, "vehicle_id"):
            return entity.vehicle_id

        return entity.rsu_id

    @staticmethod
    def _distance(point_a, point_b):
        return math.sqrt(
            (point_a[0] - point_b[0]) ** 2
            + (point_a[1] - point_b[1]) ** 2
        )

    @staticmethod
    def _normalise_timestamp(timestamp):
        """Convert supported timestamps into seconds."""

        if isinstance(timestamp, (int, float)):
            return float(timestamp)

        if isinstance(timestamp, datetime):
            return timestamp.timestamp()

        if isinstance(timestamp, str):
            parsed = datetime.strptime(
                timestamp, "%Y-%m-%d %H:%M:%S"
            )
            return parsed.timestamp()

        raise ValueError("Unsupported timestamp format.")

    def _record_for(self, vehicle_id):

        if vehicle_id not in self.records:
            self.records[vehicle_id] = TrustRecord(
                vehicle_id=vehicle_id
            )

        return self.records[vehicle_id]

    def _collect_corroboration(
        self, receivers, message, current_timestamp
    ):
        """
        Collect independent evidence from all receivers.

        A physical source is counted only once,
        even if multiple receivers observed its report.
        """

        current_location = tuple(message.event_location)

        independent_evidence = {}

        for receiver in receivers:

            receiver_id = self._entity_id(receiver)

            for old in self.observations[receiver_id]:

                time_difference = (
                    current_timestamp - old["timestamp"]
                )

                if not 0 <= time_difference <= self.corroboration_window:
                    continue

                if old["source_id"] == message.physical_source_id:
                    continue

                if self._distance(
                    old["event_location"], current_location
                ) > self.location_tolerance:
                    continue

                source_id = old["source_id"]

                # Retain the newest observation from each source.
                if (
                    source_id not in independent_evidence
                    or old["timestamp"]
                    > independent_evidence[source_id]["timestamp"]
                ):
                    independent_evidence[source_id] = old

        if not independent_evidence:
            return None

        outcomes = [
            1.0 if old["event_type"] == message.event_type else 0.0
            for old in independent_evidence.values()
        ]

        return sum(outcomes) / len(outcomes)

    def _contextual_score(
        self, receivers, message, corroboration
    ):

        event_is_valid = (
            message.event_type in self.VALID_EVENTS
        )

        location_is_plausible = False

        if receivers:

            distances = [
                self._distance(
                    tuple(message.event_location),
                    (receiver.x, receiver.y),
                )
                for receiver in receivers
            ]

            location_is_plausible = (
                min(distances) <= self.location_tolerance
            )

        return calculate_contextual_trust(
            event_is_valid=event_is_valid,
            location_is_plausible=location_is_plausible,
            corroboration=corroboration,
        )

    def process_message(
        self, sender, receivers, message, timestamp=None
    ):
        """
        Process one delivered message and update global sender trust.

        All receivers contribute evidence, but the sender's
        global trust record is updated only once per message.
        """

        vehicle_id = (
            message.physical_source_id or message.sender_id
        )

        if message.message_id in self.processed_messages:
            return self._record_for(vehicle_id)

        if not receivers:
            return None

        current_timestamp = self._normalise_timestamp(
            message.timestamp if timestamp is None else timestamp
        )

        record = self._record_for(vehicle_id)

        # Collect independent corroboration.
        corroboration = self._collect_corroboration(
            receivers, message, current_timestamp
        )

        # Update interaction counters only when evidence exists.
        if corroboration is not None:

            self.behaviour_history[vehicle_id].append(
                corroboration
            )

            if corroboration >= 0.5:
                record.consistent_interactions += 1
            else:
                record.inconsistent_interactions += 1

        # 1. Direct trust
        record.direct_trust = calculate_direct_trust(
            record.consistent_interactions,
            record.inconsistent_interactions,
        )

        # 2. Behavioural trust
        record.behavioural_trust = calculate_behavioural_trust(
            list(self.behaviour_history[vehicle_id])
        )

        # 3. Contextual trust
        record.contextual_trust = self._contextual_score(
            receivers, message, corroboration
        )

        # 4. Historical trust
        # Normalize the first three weights so that neutral
        # evidence produces an instantaneous score of 0.5.
        evidence_weight_sum = (
            self.weights["direct"]
            + self.weights["behavioural"]
            + self.weights["contextual"]
        )

        instantaneous = (
            self.weights["direct"] * record.direct_trust
            + self.weights["behavioural"] * record.behavioural_trust
            + self.weights["contextual"] * record.contextual_trust
        ) / evidence_weight_sum

        record.historical_trust = update_historical_trust(
            previous_trust=record.historical_trust,
            current_trust=instantaneous,
            alpha=self.history_alpha,
        )

        # Final weighted global trust score.
        record.trust_score = (
            self.weights["direct"] * record.direct_trust
            + self.weights["behavioural"] * record.behavioural_trust
            + self.weights["contextual"] * record.contextual_trust
            + self.weights["historical"] * record.historical_trust
        )

        record.trust_score = max(
            0.0, min(1.0, record.trust_score)
        )

        # Store this message as future evidence for each receiver.
        observation = {
            "message_id": message.message_id,
            "timestamp": current_timestamp,
            "source_id": vehicle_id,
            "event_type": message.event_type,
            "event_location": tuple(message.event_location),
        }

        for receiver in receivers:
            receiver_id = self._entity_id(receiver)
            self.observations[receiver_id].append(observation)

        # Expose global trust on the physical sender.
        sender.trust_score = record.trust_score

        sender.trust_components = {
            "direct": record.direct_trust,
            "behavioural": record.behavioural_trust,
            "contextual": record.contextual_trust,
            "historical": record.historical_trust,
        }

        self.processed_messages.add(message.message_id)

        return record

    def get_trust(self, vehicle_id):
        return self._record_for(vehicle_id)

    def get_all_records(self):
        return [
            asdict(record)
            for record in self.records.values()
        ]
