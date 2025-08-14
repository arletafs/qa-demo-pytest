import requests
import json
import os
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"

def update_listing(listing_id, state="available"):

    # Payload to update listing state
    payload = """
    mutation setListingStatus($listingId:ID! $status:ListingStatus!) { 
        setListingStatus(id: $listingId status: $status) { 
            id status } }
    """

    variables = {
            "listingId": listing_id,
            "status": state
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
        data = response_body['data']['setListingStatus']

        # Return data
        return data

    except requests.HTTPError:

        raise Exception(
            f"HTTP Error {response.status_code}:\n"
            f"Response: {response.text}\n"
            f"Request: {response.request.body}"
        )