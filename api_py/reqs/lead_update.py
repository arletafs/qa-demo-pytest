import requests
import json
import os
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"

def update_lead(lead_id, comment, state):

    # Payload to update lead
    payload = """
    mutation updateLead($payload: LeadInput!){
    updateLead(id: %s input: $payload) {
        id state comments } }
    """ % lead_id

    variables = {
            "payload":{
                "comments": comment,
                "state": state
                }}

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

        # Get lead data from response
        response_body = response.json()
        lead_data = response_body['data']['updateLead']

        # Return lead data
        return lead_data

    except requests.HTTPError:

        raise Exception(
            f"HTTP Error {response.status_code}:\n"
            f"Response: {response.text}\n"
            f"Request: {response.request.body}"
        )