# from trust.direct_trust import calculate_direct_trust

# print(calculate_direct_trust(0, 0))
# print(calculate_direct_trust(5, 0))
# print(calculate_direct_trust(0, 5))

# from trust.behaviour_trust import calculate_behavioural_trust

# print(calculate_behavioural_trust([]))
# print(calculate_behavioural_trust([1, 1, 0, 1, 0]))
# print(calculate_behavioural_trust([1, 1, 1, 1, 1]))


# from trust.contextual_trust import calculate_contextual_trust

# print(calculate_contextual_trust(True, True))
# print(calculate_contextual_trust(True, True, 1.0))
# print(calculate_contextual_trust(True, True, 0.0))
# print(calculate_contextual_trust(False, False))


from trust.historical_trust import update_historical_trust

print(update_historical_trust(0.5, 0.8))
print(update_historical_trust(0.5, 0.5))
print(update_historical_trust(0.8, 0.2))