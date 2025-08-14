import requests
import json
import os
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"

def cancel_reservation(reservation_id):

    # Payload to cancel active reservation
    payload = """
    mutation cancelReservation($id: String){
            cancelReservation(id:$id) { id isActive startDate endDate } }
    """

    variables = {
            "id": reservation_id
            }

    # Copy default headers, then embed the access token
    headers = default_headers.copy()
    headers["Authorization"] = f"Bearer {auth.access_token}"

    try:

        # Send the request
        response = requests.post(
            f"{config.API_URL}/api", headers = headers,
            json={'query': payload, 'variables': variables}
        )

        # Raise exception if any
        response.raise_for_status()

        # Get data from response
        response_body = response.json()
        data = response_body['data']['cancelReservation']

        # Return data
        return data

    except requests.HTTPError:

        raise Exception(
            f"HTTP Error {response.status_code}:\n"
            f"Response: {response.text}\n"
            f"Request: {response.request.body}"
        )