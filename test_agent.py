from agent import run_agent

result = run_agent()

print("\nNETGUARDIAN AI RESULTS")
print("----------------------")

print("Gateway:", result["gateway"])
print("Internet:", result["internet"])
print("DNS:", result["dns"])

print("\nDiagnosis:")
print(result["diagnosis"]["problem"])

print("\nRecommendations:")
for action in result["diagnosis"]["recommendation"]:
    print("-", action)