import requests
import json
import os
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"

def get_reservation(listing_id):

    # Payload to query active reservation
    payload = """
    query {
                listing(id: %s) {
                    reservation { id isActive }
                }
            }
    """ % listing_id

    # Copy default headers, then embed the access token
    headers = default_headers.copy()
    headers["Authorization"] = f"Bearer {auth.access_token}"

    try:

        # Send the request
        response = requests.post(
            f"{config.API_URL}/api", headers = headers,
            json={'query': payload}
        )

        # Raise exception if any
        response.raise_for_status()

        # Get data from response
        response_body = response.json()
        active_reservation = response_body['data']['listing']['reservation']

        return active_reservation

    except requests.HTTPError:

        raise Exception(
            f"HTTP Error {response.status_code}:\n"
            f"Response: {response.text}\n"
            f"Request: {response.request.body}"
        )