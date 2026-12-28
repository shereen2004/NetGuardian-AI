
import subprocess
import re


def run_latency_test():

    try:
        result = subprocess.run(
            ["ping", "-n", "4", "-w", "2000", "8.8.8.8"],
            capture_output=True,
            text=True,
            timeout=12
        )

        output = result.stdout + result.stderr

        # Extract average latency from Windows ping output
        match = re.search(
            r"Average\s*=\s*(\d+)ms",
            output,
            re.IGNORECASE
        )

        if match:
            average_latency = int(match.group(1))

            return {
                "status": "SUCCESS",
                "average_latency_ms": average_latency,
                "message": f"Average latency: {average_latency} ms",
                "details": output
            }

        return {
            "status": "FAILED",
            "average_latency_ms": None,
            "message": "Ping test could not calculate average latency.",
            "details": output
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "TIMEOUT",
            "average_latency_ms": None,
            "message": "Ping test timed out.",
            "details": ""
        }

    except Exception as error:
        return {
            "status": "ERROR",
            "average_latency_ms": None,
            "message": str(error),
            "details": ""
        }
