def generate_sybil_identities(
    physical_vehicle_id,
    identity_count=3
):
    """
    Generates multiple fake identities
    for one physical malicious vehicle.
    """

    sybil_identities = []

    for i in range(1, identity_count + 1):
        fake_id = f"{physical_vehicle_id}_S{i}"
        sybil_identities.append(fake_id)

    return sybil_identities