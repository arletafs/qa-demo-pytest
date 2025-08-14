import requests
import json
import os
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"

def convert_lead(lead_id, listing_id, customer_id):

    # Payload to convert lead
    payload = """
    mutation createOrderFromLead{
    createOrderFromLead(leadId: %s listingId: %s customerId: %s) {
        id } }
    """ % (lead_id, listing_id, customer_id)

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
        order_data = response_body['data']['createOrderFromLead']

        # Return order_data
        return order_data

    except requests.HTTPError:

        raise Exception(
            f"HTTP Error {response.status_code}:\n"
            f"Response: {response.text}\n"
            f"Request: {response.request.body}"
        )