
import os
import glob
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# =========================================
# 1. CONFIGURATION
# =========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MONTE_CARLO_DIR = os.path.join(
    BASE_DIR, "results", "monte_carlo"
)

GRAPH_DIR = os.path.join(
    MONTE_CARLO_DIR, "graphs"
)

os.makedirs(GRAPH_DIR, exist_ok=True)


# =========================================
# 2. LOAD DATA FROM ALL RUNS
# =========================================

all_vehicles = []
all_messages = []
all_trust = []

run_folders = sorted(
    glob.glob(os.path.join(MONTE_CARLO_DIR, "run_*"))
)

if not run_folders:
    raise FileNotFoundError(
        "No Monte Carlo run folders found."
    )

for folder in run_folders:

    run_id = os.path.basename(folder)

    vehicle_path = os.path.join(
        folder, "vehicle_states.csv"
    )

    message_path = os.path.join(
        folder, "messages.csv"
    )

    trust_path = os.path.join(
        folder, "trust.csv"
    )

    if not all(
        os.path.exists(path)
        for path in [vehicle_path, message_path, trust_path]
    ):
        print(f"Skipping incomplete folder: {run_id}")
        continue

    vehicles = pd.read_csv(vehicle_path)
    messages = pd.read_csv(message_path)
    trust = pd.read_csv(trust_path)

    vehicles["run_id"] = run_id
    messages["run_id"] = run_id
    trust["run_id"] = run_id

    all_vehicles.append(vehicles)
    all_messages.append(messages)
    all_trust.append(trust)


if not all_vehicles:
    raise ValueError("No complete run data found.")

vehicle_df = pd.concat(
    all_vehicles, ignore_index=True
)

message_df = pd.concat(
    all_messages, ignore_index=True
)

trust_df = pd.concat(
    all_trust, ignore_index=True
)

print("Monte Carlo data loaded successfully!")
print("Vehicle records:", len(vehicle_df))
print("Message records:", len(message_df))
print("Trust records:", len(trust_df))


# =========================================
# 3. DATA CLEANING
# =========================================

vehicle_df["timestamp"] = pd.to_datetime(
    vehicle_df["timestamp"], errors="coerce"
)

message_df["timestamp"] = pd.to_datetime(
    message_df["timestamp"], errors="coerce"
)

trust_df["timestamp"] = pd.to_datetime(
    trust_df["timestamp"], errors="coerce"
)

numeric_vehicle_cols = [
    "x", "y", "speed", "acceleration"
]

for col in numeric_vehicle_cols:
    vehicle_df[col] = pd.to_numeric(
        vehicle_df[col], errors="coerce"
    )

trust_cols = [
    "direct_trust",
    "behavioural_trust",
    "contextual_trust",
    "historical_trust",
    "trust_score"
]

for col in trust_cols:
    trust_df[col] = pd.to_numeric(
        trust_df[col], errors="coerce"
    )

vehicle_df["is_malicious"] = (
    vehicle_df["is_malicious"]
    .astype(str)
    .str.lower()
    .map({"true": True, "false": False})
)

message_df["is_malicious"] = (
    message_df["is_malicious"]
    .astype(str)
    .str.lower()
    .map({"true": True, "false": False})
)

message_df["attack_type"] = (
    message_df["attack_type"].fillna("legitimate")
)

vehicle_df = vehicle_df.dropna(
    subset=["timestamp", "speed"]
)


# =========================================
# GRAPH 1: AVERAGE SPEED OVER TIME
# =========================================

avg_speed = (
    vehicle_df.groupby("timestamp")["speed"]
    .mean()
    .reset_index()
)

plt.figure(figsize=(11, 5))

sns.lineplot(
    data=avg_speed,
    x="timestamp",
    y="speed"
)

plt.title("Monte Carlo: Average Vehicle Speed Over Time")
plt.xlabel("Simulation Time")
plt.ylabel("Average Speed (m/s)")
plt.xticks(rotation=30)
plt.grid(True)

plt.tight_layout()

plt.savefig(
    os.path.join(GRAPH_DIR, "graph_1_speed.png")
)

plt.close()


# =========================================
# GRAPH 2: MESSAGE DISTRIBUTION BY ATTACK
# =========================================

plt.figure(figsize=(10, 5))

sns.countplot(
    data=message_df,
    x="attack_type",
    order=message_df["attack_type"].value_counts().index
)

plt.title("Message Distribution by Attack Type")
plt.xlabel("Attack Type")
plt.ylabel("Number of Messages")
plt.xticks(rotation=30)
plt.grid(axis="y")

plt.tight_layout()

plt.savefig(
    os.path.join(GRAPH_DIR, "graph_2_attacks.png")
)

plt.close()


# =========================================
# GRAPH 3: TRUST - MALICIOUS VS HONEST
# =========================================

# Obtain malicious status for each physical sender.
sender_labels = (
    message_df[
        ["run_id", "physical_source_id", "is_malicious"]
    ]
    .dropna(subset=["physical_source_id"])
    .drop_duplicates(
        subset=["run_id", "physical_source_id"]
    )
)

# Associate trust records with their sender.
trust_analysis = trust_df.merge(
    sender_labels,
    left_on=["run_id", "vehicle_id"],
    right_on=["run_id", "physical_source_id"],
    how="left",
    validate="many_to_one"
)

trust_analysis = trust_analysis.dropna(
    subset=["trust_score", "is_malicious"]
)

trust_analysis["vehicle_type"] = (
    trust_analysis["is_malicious"]
    .map({
        True: "Malicious",
        False: "Honest"
    })
)

plt.figure(figsize=(9, 5))

sns.boxplot(
    data=trust_analysis,
    x="vehicle_type",
    y="trust_score"
)

plt.title("Trust Score: Malicious vs Honest Vehicles")
plt.xlabel("Vehicle Type")
plt.ylabel("Final Trust Score")
plt.grid(axis="y")

plt.tight_layout()

plt.savefig(
    os.path.join(GRAPH_DIR, "graph_3_trust.png")
)

plt.close()


# =========================================
# 4. SUMMARY
# =========================================

print("\nGraph generation completed!")

print("Graphs saved in:", GRAPH_DIR)

print("\nGenerated graphs:")
print("1. Average vehicle speed")
print("2. Message distribution by attack type")
print("3. Trust score: malicious vs honest")
