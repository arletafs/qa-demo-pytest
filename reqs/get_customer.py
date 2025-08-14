import requests
import json
import os
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"

def get_customer(customer_email):
    
    # Payload to get customer ID of the given email
    payload = """
    query users($email: String!) {
        users(page: 1, perPage: 1, filter: $email) {
            nodes {
                id
                firstName
                middleName
                lastName
                email
                phone
                name
            }
        }
    }
    """
    variables = {"email": customer_email}

    # Copy default headers, then embed the access token
    headers = default_headers.copy()
    headers["Authorization"] = f"Bearer {auth.access_token}"

    try:

        # Send the request
        response = requests.post(
            f"{config.API_URL}/api", headers=headers,
            json={'query': payload, 'variables': variables}
        )

        # Raise exception if any
        response.raise_for_status()

        # Return the customer ID
        customer_data = response.json()

        # Return the test data customer_id
        return customer_data['data']['users']['nodes'][0]
    
    except requests.HTTPError:
        
        raise Exception(
            f"HTTP Error {response.status_code}:\n"
            f"Response: {response.text}\n"
            f"Request: {response.request.body}"
        )