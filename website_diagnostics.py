
import requests


def check_website(url="https://www.google.com"):

    try:
        response = requests.get(
            url,
            timeout=10
        )

        return {
            "status": "CONNECTED",
            "http_status": response.status_code,
            "message": f"Website is reachable. HTTP status: {response.status_code}"
        }

    except requests.exceptions.SSLError:
        return {
            "status": "FAILED",
            "http_status": None,
            "message": "SSL certificate verification failed."
        }

    except requests.exceptions.Timeout:
        return {
            "status": "FAILED",
            "http_status": None,
            "message": "Website connection timed out."
        }

    except requests.exceptions.ConnectionError:
        return {
            "status": "FAILED",
            "http_status": None,
            "message": "Could not establish a connection to the website."
        }

    except requests.exceptions.RequestException as error:
        return {
            "status": "ERROR",
            "http_status": None,
            "message": str(error)
        }
