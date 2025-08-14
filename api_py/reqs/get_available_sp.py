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

def get_available_sales(listing_id, old_sales_email):

    # Payload to get list of sales person for given listing id
    payload = """
    query {
                dealerSalesReps(listingId: %s) {
                    id
                    email
                    name
                    language
                }
            }
    """ % (listing_id)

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

        # Get list of sales person from response
        response_body = response.json()

        # Initialise new_sales_email
        new_sales_email = old_sales_email

        # Loop through the dealerSalesReps array in the response
        for sales_rep in response_body['data']['dealerSalesReps']:
            # Get a sales rep whose email is not the same as the currently assigned sales rep
            # and has either @seez.co or @seez.dk domain
            if (sales_rep['email'] != old_sales_email and 
                (sales_rep['email'].endswith('@seez.co') or sales_rep['email'].endswith('@seez.dk'))):

                # Return the sales rep's data
                return {
                    'id': sales_rep['id'],
                    'email': sales_rep['email'],
                    'name': sales_rep['name'],
                    'language': sales_rep['language']
                }

        # If no new sales rep is found, return the old sales_email
        return {
            'email': old_sales_email,
        }

    except requests.HTTPError:
        
        raise Exception(
            f"HTTP Error {response.status_code}:\n"
            f"Response: {response.text}\n"
            f"Request: {response.request.body}"
        )