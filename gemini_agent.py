
import os
from dotenv import load_dotenv
from google import genai
from agent import run_agent

# Load API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Run network diagnostic tools
print("Starting NetGuardian AI Agent...\n")

result = run_agent()

# Collect network results
gateway = result["gateway"]
internet = result["internet"]
dns = result["dns"]
diagnosis = result["diagnosis"]

# Send results to Gemini
prompt = f"""
You are NetGuardian AI, a network troubleshooting assistant.

Analyse these network diagnostic results:

Gateway: {gateway}
Internet: {internet}
DNS: {dns}

Rule-based diagnosis: {diagnosis["problem"]}

Recommended actions:
{diagnosis["recommendation"]}

Your tasks:
1. Explain the network condition in simple English.
2. Identify the likely problem, if any.
3. Suggest practical troubleshooting steps.
4. Do not claim that you fixed anything.
5. If all checks pass, explain that the network appears healthy.

Keep your response clear and concise.
"""

print("\nGemini is analysing network results...\n")

response = client.models.generate_content(
    model="gemini-3.5-flash",
    contents=prompt
)

print("NETGUARDIAN AI - GEMINI ANALYSIS")
print("--------------------------------")
print(response.text)
