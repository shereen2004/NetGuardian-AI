
import subprocess
from diagnosis import diagnose_network


# Tool 1: Check router connection
def check_gateway():
    result = subprocess.run(
        ["ping", "-n", "4", "192.168.1.1"],
        capture_output=True,
        text=True
    )
    return result.returncode == 0


# Tool 2: Check internet
def check_internet():
    result = subprocess.run(
        ["ping", "-n", "4", "8.8.8.8"],
        capture_output=True,
        text=True
    )
    return result.returncode == 0


# Tool 3: Check DNS
def check_dns():
    result = subprocess.run(
        ["nslookup", "google.com"],
        capture_output=True,
        text=True
    )
    return result.returncode == 0


# Agent Controller
def run_agent():

    print("Agent started...")
    print("Selecting network diagnostic tools...")

    gateway = check_gateway()
    internet = check_internet()
    dns = check_dns()

    print("All diagnostic tools executed.")

    diagnosis = diagnose_network(
        gateway,
        dns,
        internet
    )

    return {
        "gateway": gateway,
        "internet": internet,
        "dns": dns,
        "diagnosis": diagnosis
    }
