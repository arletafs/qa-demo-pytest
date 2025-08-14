import requests
import json
import os
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth
from test_utils import safe_get

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"

def get_lead(email, type, targetsite):

    # Payload to create a lead
    payload = """
    query leads { leads(type: %s page: 1 perPage: 1 sortField: byId sortDirection: descending 
    filter: "%s" targetSiteIds: [%s]) { nodes { 
        id 
        comments
        state
        salesPerson { email name language } 
        customer { id name phone email }
        listing { id referenceNumber name targetSite { name } } } } }
    """ % (type, email, targetsite)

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

        # Get lead data from response
        response_body = response.json()
        leads = safe_get(response_body, 'data', 'leads', 'nodes')

        lead_data = leads[0] if leads else None

        return lead_data

    except requests.HTTPError:

        raise Exception(
            f"HTTP Error {response.status_code}:\n"
            f"Response: {response.text}\n"
            f"Request: {response.request.body}"
        )