
import os
import json
import subprocess
import speedtest
from datetime import datetime

from dotenv import load_dotenv
from google import genai
from website_diagnostics import check_website


# 1. Initialize Gemini safely

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
client = None

if api_key:
    try:
        client = genai.Client(api_key=api_key)
    except Exception as error:
        print("Gemini initialization failed:", error)


# 2. Network diagnostic tools

def check_gateway():
    try:
        gateway = "192.168.229.103"

        print(f"Checking gateway: {gateway}")

        result = subprocess.run(
            ["ping", "-n", "4", gateway],
            capture_output=True,
            text=True,
            timeout=20
        )

        return result.returncode == 0

    except Exception as error:
        print("Gateway check failed:", error)
        return False


def check_internet():
    try:
        result = subprocess.run(
            ["ping", "-n", "4", "8.8.8.8"],
            capture_output=True,
            text=True,
            timeout=15
        )

        return result.returncode == 0

    except Exception as error:
        print("Internet check failed:", error)
        return False


def check_dns():
    try:
        result = subprocess.run(
            ["nslookup", "google.com"],
            capture_output=True,
            text=True,
            timeout=15
        )

        return result.returncode == 0

    except Exception as error:
        print("DNS check failed:", error)
        return False


# 3. Internet speed test

def check_speed():
    try:
        tester = speedtest.Speedtest()

        print("\nFinding the best speed test server...")
        tester.get_best_server()

        print("Measuring download speed...")
        download = round(
            tester.download() / 1_000_000, 2
        )

        print("Measuring upload speed...")
        upload = round(
            tester.upload() / 1_000_000, 2
        )

        ping = round(tester.results.ping, 2)

        if download < 10 or upload < 3 or ping > 150:
            status = "SLOW"
        else:
            status = "GOOD"

        return {
            "download_mbps": download,
            "upload_mbps": upload,
            "ping_ms": ping,
            "status": status
        }

    except Exception as error:
        print("Speed test failed:", error)

        return {
            "error": str(error),
            "status": "UNAVAILABLE"
        }


# 4. Available diagnostic tools

TOOLS = {
    "check_gateway": check_gateway,
    "check_internet": check_internet,
    "check_dns": check_dns,
    "check_website": check_website,
    "check_speed": check_speed
}


# 5. Select diagnostic tools

def select_tools(user_problem):

    problem = user_problem.lower()

    selected = [
        "check_gateway",
        "check_internet",
        "check_dns",
        "check_website"
    ]

    slow_keywords = [
        "slow",
        "lag",
        "buffering",
        "speed",
        "latency",
        "poor performance"
    ]

    if any(word in problem for word in slow_keywords):
        selected.append("check_speed")

    return selected


# 6. Calculate incident severity

def calculate_severity(results):

    gateway = results.get("check_gateway")
    internet = results.get("check_internet")
    dns = results.get("check_dns")

    website = results.get("check_website")
    speed = results.get("check_speed")

    # Internet failure

    if internet is False:
        return "HIGH"

    # DNS failure

    if dns is False:
        return "MEDIUM"

    # Website connection failure

    if isinstance(website, dict):

        if website.get("status") == "FAILED":
            return "MEDIUM"

        if website.get("status") == "ERROR":
            return "INCOMPLETE"

    # Speed test result

    if isinstance(speed, dict):

        if speed.get("status") == "SLOW":
            return "MEDIUM"

        if speed.get("status") == "UNAVAILABLE":
            return "INCOMPLETE"

    if (
        gateway is True
        and internet is True
        and dns is True
    ):
        return "LOW"

    if (
        gateway is False
        and internet is True
        and dns is True
    ):
        return "LOW - GATEWAY PING WARNING"

    if (
        internet is True
        and dns is True
    ):
        return "LOW - BASIC CONNECTIVITY OK"

    return "INCOMPLETE"


# 7. Rule-based diagnosis

def fallback_diagnosis(user_problem, results, severity):

    messages = []

    gateway = results.get("check_gateway")
    internet = results.get("check_internet")
    dns = results.get("check_dns")

    if gateway is False and internet is True:
        messages.append(
            "Gateway ping did not respond, but internet is working. "
            "The gateway may be blocking ICMP ping. "
            "This does not prove router failure."
        )

    elif gateway is False:
        messages.append(
            "Gateway is not responding. Check your Wi-Fi or LAN "
            "connection and router."
        )

    elif gateway is True:
        messages.append("Gateway connection is working.")

    if internet is False:
        messages.append(
            "Internet connectivity test failed. "
            "Check router and ISP connectivity."
        )

    elif internet is True:
        messages.append("Internet connectivity is working.")

    if dns is False:
        messages.append(
            "DNS lookup failed. Check DNS settings."
        )

    elif dns is True:
        messages.append("DNS lookup is working.")

    # HTTPS website diagnostic

    website = results.get("check_website")

    if isinstance(website, dict):

        if website.get("status") == "CONNECTED":
            messages.append(
                "HTTPS website connectivity is working. "
                + website.get("message", "")
            )

        elif website.get("status") == "FAILED":
            messages.append(
                "HTTPS website connectivity test failed. "
                + website.get("message", "")
            )

            messages.append(
                "Check whether the website is accessible in your browser "
                "and whether HTTPS traffic is being blocked."
            )

        else:
            messages.append(
                "HTTPS website connectivity could not be verified. "
                + website.get("message", "")
            )

    # Speed test diagnosis

    speed = results.get("check_speed")

    if isinstance(speed, dict):

        if speed.get("status") == "SLOW":

            messages.append(
                f"Slow network performance detected. "
                f"Download: {speed['download_mbps']} Mbps, "
                f"Upload: {speed['upload_mbps']} Mbps, "
                f"Ping: {speed['ping_ms']} ms."
            )

            messages.append(
                "Recommendations: move closer to the Wi-Fi router, "
                "check other connected devices and test again."
            )

        elif speed.get("status") == "GOOD":

            messages.append(
                f"Speed test looks good. "
                f"Download: {speed['download_mbps']} Mbps, "
                f"Upload: {speed['upload_mbps']} Mbps, "
                f"Ping: {speed['ping_ms']} ms."
            )

        else:
            messages.append(
                "Speed test could not be completed. "
                "Network performance is not verified."
            )

    messages.append(f"Incident severity: {severity}")

    return (
        "NetGuardian AI Diagnosis (Rule-Based Fallback)\n\n"
        + "\n".join("- " + message for message in messages)
    )


# 8. Gemini analysis

def ask_gemini(prompt):

    if client is None:
        raise RuntimeError("Gemini API client is unavailable.")

    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return response.text


# 9. Run smart agent

def run_smart_agent(user_problem):

    print("Selecting diagnostic tools...")

    selected_tools = select_tools(user_problem)

    print("Selected tools:", selected_tools)

    results = {}

    for name in selected_tools:

        print(f"\nExecuting tool: {name}")

        results[name] = TOOLS[name]()

        print("Result:", results[name])

    # Calculate severity

    severity = calculate_severity(results)

    print("\nIncident Severity")
    print("------------------")
    print(severity)

    # Prepare Gemini prompt

    analysis_prompt = f"""
You are NetGuardian AI, a network troubleshooting assistant.

User problem:
{user_problem}

Diagnostic results:
{json.dumps(results, indent=4)}

Incident severity:
{severity}

Explain:
1. What is working?
2. What is the possible problem?
3. Is HTTPS website connectivity working?
4. What should the user do next?

Explain speed test values if available.
Do not invent results.
Mention unavailable tests.
Use simple English.

Important:
A failed gateway ping does not automatically mean
the router is disconnected if internet connectivity works.

A successful HTTPS test only confirms that the tested
website responded. It does not prove that every website works.
"""

    print("\nGenerating diagnosis...")

    ai_status = "Gemini"

    try:

        analysis = ask_gemini(analysis_prompt)

    except Exception as error:

        print("\nGemini unavailable:", error)
        print("Switching to rule-based diagnosis...")

        analysis = fallback_diagnosis(
            user_problem,
            results,
            severity
        )

        ai_status = "Rule-Based Fallback"

    print("\nDiagnosis")
    print("------------------")
    print(analysis)

    return {
        "results": results,
        "analysis": analysis,
        "severity": severity,
        "ai_status": ai_status
    }


# 10. Main program and incident report

if __name__ == "__main__":

    problem = input("Describe your network problem: ")

    print("\nNetGuardian AI is starting diagnostics...\n")

    report = run_smart_agent(problem)

    results = report["results"]
    analysis = report["analysis"]
    severity = report["severity"]
    ai_status = report["ai_status"]

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    report_text = f"""
========================================
       NETGUARDIAN AI INCIDENT REPORT
========================================

Date and Time: {timestamp}

User Problem:
{problem}

Incident Severity:
{severity}

Diagnosis Method:
{ai_status}

Diagnostic Results:
-------------------
"""

    for tool, status in results.items():
        report_text += (
            f"{tool}: {json.dumps(status)}\n"
        )

    report_text += f"""

Diagnosis:
----------
{analysis}

========================================

"""

    with open(
        "incident_report.txt",
        "a",
        encoding="utf-8"
    ) as file:

        file.write(report_text)

    print("\nIncident report saved successfully!")
    print("File: incident_report.txt")
