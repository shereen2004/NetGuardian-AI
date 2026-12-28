import subprocess

def check_internet():

    result = subprocess.run(
        ["ping", "-n", "4", "8.8.8.8"],
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        print("Internet connectivity is working")

    else:
        print("Internet connectivity problem detected")


check_internet()