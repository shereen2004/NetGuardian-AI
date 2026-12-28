
def generate_troubleshooting(problem, results):

    recommendations = []
    possible_causes = []

    problem = problem.lower()

    gateway = results.get("check_gateway")
    internet = results.get("check_internet")
    dns = results.get("check_dns")
    speed = results.get("check_speed", {})
    website = results.get("check_website")

    # 1. Gateway problem

    if gateway is False:
        possible_causes.append(
            "Your device may have a connection problem with the router."
        )

        recommendations.append(
            "Check Wi-Fi connection, network cable and router power."
        )

    # 2. Internet connectivity problem

    if internet is False:
        possible_causes.append(
            "Your local network may not have internet connectivity."
        )

        recommendations.append(
            "Restart your router and check your internet service provider."
        )

    # 3. DNS problem

    if dns is False:
        possible_causes.append(
            "DNS resolution is failing."
        )

        recommendations.append(
            "Check your DNS settings and try a trusted DNS server."
        )

    # 4. Slow network

    if isinstance(speed, dict) and speed.get("status") == "SLOW":

        possible_causes.append(
            "High latency or limited network bandwidth."
        )

        ping = speed.get("ping_ms")
        download = speed.get("download_mbps")
        upload = speed.get("upload_mbps")

        if isinstance(ping, (int, float)) and ping > 150:
            recommendations.append(
                "High latency detected. Check Wi-Fi signal strength and network congestion."
            )

        if isinstance(download, (int, float)) and download < 10:
            recommendations.append(
                "Low download speed detected. Check other connected devices."
            )

        if isinstance(upload, (int, float)) and upload < 3:
            recommendations.append(
                "Low upload speed detected. Check background uploads and cloud backups."
            )

    # 5. HTTPS website connectivity

    if isinstance(website, dict):

        website_status = website.get("status")

        if website_status == "FAILED":

            possible_causes.append(
                "The HTTPS connection to the tested website failed."
            )

            website_message = website.get("message", "")

            if "SSL" in website_message.upper():

                recommendations.append(
                    "Check your device date and time, SSL certificate validity "
                    "and network security settings."
                )

            elif "TIMEOUT" in website_message.upper():

                recommendations.append(
                    "Check network latency and try accessing the website again."
                )

            else:

                recommendations.append(
                    "Try another website and check whether a firewall, proxy "
                    "or network restriction is blocking the connection."
                )

        elif website_status == "CONNECTED":

            possible_causes.append(
                "The tested website is reachable through HTTPS."
            )

            if (
                "website" in problem
                or "websites" in problem
                or "no internet" in problem
                or "internet access" in problem
                or "without internet" in problem
            ):

                recommendations.append(
                    "If another website is not working, test its exact URL "
                    "and check browser settings."
                )

        else:

            possible_causes.append(
                "HTTPS website connectivity could not be verified."
            )

            recommendations.append(
                "Run the HTTPS test again and check your network connection."
            )

    # 6. User complaint and actual results do not match

    if (
        "no internet" in problem
        or "without internet" in problem
        or "internet access" in problem
    ):

        if gateway is True and internet is True and dns is True:

            if not isinstance(website, dict):

                possible_causes.append(
                    "Basic connectivity tests passed, but the reported "
                    "internet problem remains unverified."
                )

                recommendations.append(
                    "Test the affected website using another browser "
                    "and check HTTPS connectivity."
                )

    # 7. Website access problem

    if "website" in problem or "websites" in problem:

        if internet is True and dns is True and not isinstance(website, dict):

            possible_causes.append(
                "The issue may be specific to a website, browser or application."
            )

            recommendations.append(
                "Try another website and browser. Check whether the affected website is available."
            )

    # 8. No issue detected

    if not recommendations:

        possible_causes.append(
            "No major issue was identified by the available diagnostic tests."
        )

        recommendations.append(
            "Continue monitoring the network and run additional tests if the problem continues."
        )

    return {
        "possible_causes": possible_causes,
        "recommendations": recommendations
    }
