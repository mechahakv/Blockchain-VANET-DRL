
import os
import pandas as pd


# -----------------------------------------
# 1. Define file locations
# -----------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(
    BASE_DIR,
    "results",
    "100_vehicles",
    "run_1"
)

messages_path = os.path.join(DATA_DIR, "messages.csv")
feedback_path = os.path.join(DATA_DIR, "feedback.csv")
trust_path = os.path.join(DATA_DIR, "trust.csv")
vehicles_path = os.path.join(DATA_DIR, "vehicle_states.csv")

output_path = os.path.join(
    DATA_DIR,
    "vanet_trust_dataset.csv"
)


# -----------------------------------------
# 2. Load existing CSV files
# -----------------------------------------

messages = pd.read_csv(messages_path)
feedback = pd.read_csv(feedback_path)
trust = pd.read_csv(trust_path)
vehicles = pd.read_csv(vehicles_path)

print("All CSV files loaded successfully!")

print("Messages:", len(messages))
print("Feedback:", len(feedback))
print("Trust:", len(trust))
print("Vehicle states:", len(vehicles))


# -----------------------------------------
# 3. Prepare message records
# -----------------------------------------

messages["record_type"] = "message"

# Match trust using message ID and physical vehicle ID.
messages = messages.merge(
    trust.drop(columns=["timestamp"], errors="ignore"),
    left_on=["message_id", "physical_source_id"],
    right_on=["message_id", "vehicle_id"],
    how="left",
    suffixes=("", "_trust"),
    validate="many_to_one"
)

# Remove the extra vehicle_id from trust after matching.
messages.drop(
    columns=["vehicle_id"],
    errors="ignore",
    inplace=True
)

# Match vehicle state using timestamp and physical vehicle ID.
vehicles_for_merge = vehicles.rename(
    columns={
        "vehicle_id": "physical_source_id",
        "x": "vehicle_x",
        "y": "vehicle_y"
    }
)
# Resolve duplicate keys for this merge only.
# Original vehicle_states.csv remains unchanged.
vehicles_for_merge = vehicles_for_merge.drop_duplicates(
    subset=["timestamp", "physical_source_id"],
    keep="first"
)

messages = messages.merge(
    vehicles_for_merge,
    on=["timestamp", "physical_source_id"],
    how="left",
    suffixes=("", "_vehicle"),
    validate="many_to_one"
)


# -----------------------------------------
# 4. Prepare feedback records
# -----------------------------------------

feedback["record_type"] = "feedback"


# -----------------------------------------
# 5. Combine message and feedback records
# -----------------------------------------

final_dataset = pd.concat(
    [messages, feedback],
    ignore_index=True,
    sort=False
)


# -----------------------------------------
# 6. Save final dataset
# -----------------------------------------

final_dataset.to_csv(
    output_path,
    index=False
)

print("\nFinal dataset created successfully!")
print("Saved at:", output_path)

print("\nFinal dataset shape:", final_dataset.shape)

print("\nRecord distribution:")
print(final_dataset["record_type"].value_counts())

print("\nDataset preview:")
print(final_dataset.head())


print("\n========== DATASET VALIDATION ==========")

print("Total rows:", len(final_dataset))

print(
    "Messages with trust:",
    final_dataset["trust_score"].notna().sum()
)

print(
    "Messages without trust:",
    final_dataset["trust_score"].isna().sum()
)

print(
    "Messages with vehicle state:",
    final_dataset["vehicle_x"].notna().sum()
)

print(
    "Duplicate message IDs:",
    final_dataset[
        final_dataset["record_type"] == "message"
    ]["message_id"].duplicated().sum()
)

print("========================================")