import subprocess

from diagnosis import diagnose_network


def check_internet():

    result = subprocess.run(
        ["ping", "-n", "4", "8.8.8.8"],
        capture_output=True,
        text=True
    )

    return result.returncode == 0


status = check_internet()

diagnosis = diagnose_network(status)

print("NETGUARDIAN AI")
print("--------------------")

print("Internet Status:", status)

print("Diagnosis:", diagnosis)