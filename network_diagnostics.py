import subprocess
from datetime import datetime
from diagnosis import diagnose_network

def check_connection(target):
    result = subprocess.run(
        ["ping", "-n", "4", target],
        capture_output=True,
        text=True
    )
    return result.returncode == 0

def check_dns():
    result = subprocess.run(
        ["nslookup", "google.com"],
        capture_output=True,
        text=True
    )
    return result.returncode == 0

# Network checks
gateway = check_connection("192.168.1.1")
internet = check_connection("8.8.8.8")
dns = check_dns()

# Diagnosis
diagnosis = diagnose_network(gateway, dns, internet)

# Create incident report
report = f"""
NETGUARDIAN AI - INCIDENT REPORT
================================

Date and Time: {datetime.now()}

Gateway Status: {gateway}
Internet Status: {internet}
DNS Status: {dns}

Problem: {diagnosis["problem"]}

Recommended Actions:
"""

for action in diagnosis["recommendation"]:
    report += f"- {action}\n"

# Save report
with open("incident_report.txt", "w") as file:
    file.write(report)

print(report)
print("Incident report saved successfully!")