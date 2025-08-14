import requests
import json
import os
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"

def get_listings(listing_ids, is_anon=False):

    # Payload to get listing details for the given listing IDs
    payload = """
    query listings($ids: [ID!]) {listingsByIds(ids: $ids) {
        id
        vinNumber
        kilometrage
        name
        variant
        bodyType { name }
        fuelType { name }
        color
        fullColor
        year
        licensePlate
        vinNumber
        retailPrice { value }
        locatedAt { id name }
    } }
    """

    # Pass list of listing IDs as filter
    variables = {"ids": listing_ids}

    # Copy default headers, then embed the access token
    headers = default_headers.copy()

    # Embed access token only if is_anon = False
    if is_anon == False:
        headers["Authorization"] = f"Bearer {auth.access_token}"

    try:
        # Send the request
        response = requests.post(
            f"{config.API_URL}/api",
            headers=headers,
            json={'query': payload, 'variables': variables}
        )

        # Raise exception if the request failed
        response.raise_for_status()

        # Parse the response data
        response_body = response.json()
        listings = response_body.get('data', {}).get('listingsByIds', {})

        if listings:

            # Return listing data
            return {
                'showroom_ids': [listing['id'] for listing in listings],
                'body_types': [listing.get('bodyType', {}).get('name') if listing.get('bodyType') is not None else '' for listing in listings],
                'variants': [listing.get('variant') if listing.get('variant') is not None else '' for listing in listings],
                'fuel_types': [listing.get('fuelType', {}).get('name') if listing.get('fuelType') is not None else '' for listing in listings],
                'colors': [listing.get('color') if listing.get('color') is not None else '' for listing in listings],
                'full_colors': [listing.get('fullColor') if listing.get('fullColor') is not None else '' for listing in listings],
                'license_plates': [listing.get('licensePlate') if listing.get('licensePlate') is not None else '' for listing in listings],
                'names': [listing.get('name') if listing.get('name') is not None else '' for listing in listings],
                'prices': [listing.get('retailPrice', {}).get('value') if listing.get('retailPrice') is not None else '' for listing in listings],
                'vin_numbers': [listing.get('vinNumber') if listing.get('vinNumber') is not None else '' for listing in listings],
                'location_ids': [listing.get('locatedAt', {}).get('id') if listing.get('locatedAt') is not None else '' for listing in listings],
            }

        else:
            return {'showroom_ids': None}

    except requests.HTTPError:
        raise Exception(
            f"HTTP Error {response.status_code}:\n"
            f"Response: {response.text}\n"
            f"Request: {response.request.body}"
        )
