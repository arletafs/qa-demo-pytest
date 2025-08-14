import requests
import json
import os
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"
default_headers["Client-Id"] = "pad"

def assign_lead(lead_id, new_sales_id):

    # Payload to assign a new sales rep to given lead id
    payload = """
    mutation setDealerSalesRepLead {
    setDealerSalesRepLead(leadId: %s userId: %s) {
        salesPerson {
            email
            name
            language
        }
    }
    }
    """ % (lead_id, new_sales_id)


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
        lead_data = response_body['data']['setDealerSalesRepLead']['salesPerson']

        # Return lead data
        return lead_data

    except requests.HTTPError:
        
        raise Exception(
            f"HTTP Error {response.status_code}:\n"
            f"Response: {response.text}\n"
            f"Request: {response.request.body}"
        )