def diagnose_network(gateway, dns, internet):

    if not gateway:
        return {
            "problem": "Router connection problem",
            "recommendation": [
                "Check whether Wi-Fi is enabled.",
                "Check the LAN cable connection.",
                "Restart the router if necessary."
            ]
        }

    elif not internet:
        return {
            "problem": "Internet connectivity problem",
            "recommendation": [
                "Check your router's WAN connection.",
                "Check whether your ISP service is working.",
                "Contact your internet service provider if the issue continues."
            ]
        }

    elif not dns:
        return {
            "problem": "DNS resolution problem",
            "recommendation": [
                "Check your DNS server settings.",
                "Try flushing the DNS cache using ipconfig /flushdns.",
                "Test DNS resolution again."
            ]
        }

    else:
        return {
            "problem": "No network problem detected",
            "recommendation": [
                "Network is working normally.",
                "Continue monitoring the connection."
            ]
        }