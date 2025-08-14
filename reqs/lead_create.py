import requests
import json
import os
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"
default_headers["Client-Id"] = f"{config.CLIENT_ID}"

def create_lead(listing_id=None, type=None, customer_id=None, anon_data=None, postal_code=None, national_id=None):

    email = first_name = middle_name = last_name = phone = ''

    # If user is logged in, set anon_data dictionary empty, and pass the access token
    if anon_data is None:
        anon_data = {}
        
        # Copy default headers, then embed the access token
        headers = default_headers.copy()
        headers["Authorization"] = f"Bearer {auth.access_token}"

    # If user is NOT logged in, retrieve anon_data from dictionary, and pass empty access token
    else:
        email = anon_data.get('email', '')
        first_name = anon_data.get('first_name', '')
        middle_name = anon_data.get('middle_name', '')
        last_name = anon_data.get('last_name', '')
        phone = anon_data.get('phone', '')
        
        # Copy default headers, do not embed the access token
        headers = default_headers.copy()

    # Payload to create a lead
    payload = """
    mutation createLead($payload:LeadInput!){
        createLead(input:$payload){ 
            id
        } }
    """

    # Default variables
    variables = {
            "payload": {
                "type": type
                }
        }

    # Add fields based on user login status
    if customer_id is None:
        variables["payload"].update({
            "email": email,
            "firstName": first_name,
            "middleName": middle_name,
            "lastName": last_name,
            "phone": phone,
            "comments": "automation test for anon user",
        })
    else:
        variables["payload"].update({
            "customerId": customer_id,
            "comments": "automation test for logged in user",
        })

    # Add postal code if provided
    if postal_code is not None:
        variables["payload"].update({
            "postalCode": postal_code,
        })
    
    # Add national ID if provided
    if national_id is not None:
        variables["payload"].update({
            "nationalID": national_id,
        })

    # Add specific comment if listing ID is null
    if listing_id is None:
        variables["payload"].update({
            "comments": "automation tests for lead without listing",
        })

    # Add listing ID if provided
    else:
        variables["payload"].update({
            "listingId": listing_id
        })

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
        lead_data = response_body['data']['createLead']

        # Return lead data
        return lead_data

    except requests.HTTPError:

        raise Exception(
            f"HTTP Error {response.status_code}:\n"
            f"Response: {response.text}\n"
            f"Request: {response.request.body}"
        )