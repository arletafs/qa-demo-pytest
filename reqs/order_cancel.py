import requests
import json
import os
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"

def cancel_order(order_id):

    # Payload to cancel order
    payload = """
        mutation cancelOrder { cancelOrder(orderId: "%s" cancellationReason: test ) { 
        id
        state
        listing { id status published statusReason }
    } }
    """ % order_id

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

        # Get order data from response
        response_body = response.json()
        order_data = response_body['data']['cancelOrder']

        # Return order data
        return order_data

    except requests.HTTPError:

        raise Exception(
            f"HTTP Error {response.status_code}:\n"
            f"Response: {response.text}\n"
            f"Request: {response.request.body}"
        )