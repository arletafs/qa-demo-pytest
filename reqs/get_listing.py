import requests
import json
import os
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"

# Function to interate listing properties and return only listing with values in all queried fields
def has_no_null_values(obj):

    # Check if the path is not empty
    if isinstance(obj, dict):
        return all(has_no_null_values(v) for k, v in obj.items())

    if isinstance(obj, list):
        return len(obj) > 0 and all(has_no_null_values(item) for item in obj)

    return obj is not None

def get_listing(targetsite, type, dealer=None, is_seezar_test=False, is_anon=False):

    if config.TARGETSITE == "barchetti" or config.TARGETSITE == "aam" or dealer == "barchetti" or dealer == "aam":

        # Payload to get a listing ID if dealer is Barchetti (query vin instead of referenceNumber as a unique key)
        payload = """
        query listings($filter: ListingFiltersInput) { listings (page: 1 perPage: 50 filter: $filter) {
                        nodes { id state vinNumber emiPrice { value } kilometrage name bodyType { name } fuelType { name } year images }
                    }}
        """

    else:

        if is_seezar_test == False:

            if type == "wholesale":

                # Payload to get a listing ID for other dealers, wholesale
                payload = """
                query listings($filter: ListingFiltersInput) { listings (page: 1 perPage: 40 filter: $filter) {
                                nodes { id status published referenceNumber wholesalePrice { value } kilometrage name bodyType { name } fuelType { name } year images }
                            }}
                """

            else:

                # Payload to get a listing ID for other dealers, retail
                payload = """
                query listings($filter: ListingFiltersInput) { listings (page: 1 perPage: 40 filter: $filter) {
                                nodes { id status published referenceNumber emiPrice { value } kilometrage name bodyType { name } fuelType { name } year images }
                            }}
                """

        else:

            # Payload to get a listing ID to test seezar bot
            payload = """
            query listings($filter: ListingFiltersInput) { listings (page: 1 perPage: 40 filter: $filter) {
                            nodes { id status published referenceNumber kilometrage name bodyType { name } fuelType { name } year images }
                        }}
            """

    # Copy default headers, then embed the access token
    headers = default_headers.copy()

    # Embed access token only if is_anon = False
    if is_anon == False:
        headers["Authorization"] = f"Bearer {auth.access_token}"

    # Default variables
    variables = {"filter":{"targetSiteIds": [targetsite], "status": ["available", "reserved"], "published": True, "kilometrageMin": 1, "sort":"-attractiveness", "prices":{"type":type}},"page":1}

    # Add showroom ID if target site is Seez (search by showroom = Starmark Vejle)
    if config.TARGETSITE == "seez":
        variables["filter"].update({
            "locationIds": [config.SHOWROOM_ID]
        })

    try:

        # Send the request
        response = requests.post(
            f"{config.API_URL}/api", headers=headers,
            json={'query': payload, 'variables': variables}
        )

        # Raise exception if any
        response.raise_for_status()

        # Return the listing ID
        response = response.json()
        listings = response['data']['listings']['nodes']
        
        for listing in listings:

            # Loop through the listing array in the response and look for the one that has no null value in the queried attributes
            if has_no_null_values(listing):

                return listing

    except requests.HTTPError:
        
        raise Exception(
            f"HTTP Error {response.status_code}:\n"
            f"Response: {response.text}\n"
            f"Request: {response.request.body}"
        )