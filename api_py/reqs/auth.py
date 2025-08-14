import requests
import json
import os
import urllib.parse
from requests.structures import CaseInsensitiveDict
from config.config_loader import config

# Global variables to store access token and refresh token for Dealer
access_token = None
refresh_token = None

# Global variables to store access token and refresh token for Buyer
access_token_buyer = None
refresh_token_buyer = None

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"

def authenticate(email, user_type, language=None):

    headers = default_headers.copy()

    # If user type = buyer, add base url to the header (to indentify the target site)
    if user_type == "buyer":
        headers["Origin"] = config.BASE_URL
        headers["Referer"] = config.BASE_URL

    try:

        # Encode the email
        encoded_email = urllib.parse.quote(email, safe='')

        # Define base URL for the authentication request
        url = f"{config.SEEZPAD_API}/auth/otp?email={encoded_email}"

        # Add language parameter only if it's provided (when user is a buyer)
        if language:
            url += f"&language={language}"

        # Send a request to authenticate user
        response = requests.get(url, headers=headers)

        # Raise exception if any
        response.raise_for_status()

        if response.ok:
            return True

    except requests.HTTPError:

        # Print response text in case of an error
        raise Exception(f"{response.status_code} - {response.text} - {response.request.url}")

def get_refresh_token(email, otp_code, user_type="dealer"):

    headers = default_headers.copy()

    # If user type = buyer, add base url to the header (to indentify the target site)
    if user_type == "buyer":
        headers["Origin"] = config.BASE_URL
        headers["Referer"] = config.BASE_URL

    try:
    
        # Payload to obtain a refresh token
        payload = {
            "email": email,
            "otp": otp_code,
            "marketing": True
        }

        # Send the request
        response = requests.post(f"{config.SEEZPAD_API}/auth/authenticate/", headers = headers, data=json.dumps(payload))

        # Raise exception if any
        response.raise_for_status()

        # Return the refresh token
        if response.ok:
            return response.json().get('refreshToken')
       
    except requests.HTTPError:
        # Print response text in case of an error
        raise Exception(f"{response.status_code} - {response.text} - {response.request.url}")

def get_access_token(refresh_token, user_type="dealer"):

    headers = default_headers.copy()

    # If user type = buyer, add base url to the header (to indentify the target site)
    if user_type == "buyer":
        headers["Origin"] = config.BASE_URL
        headers["Referer"] = config.BASE_URL

    try:

        # Payload to obtain access token
        payload = {
            "refreshToken": refresh_token
        }

        # Send the request
        response = requests.post(f"{config.SEEZPAD_API}/auth/refresh", headers=headers, data=json.dumps(payload))

        # Raise exception if any
        response.raise_for_status()

        # Return the access token
        if response.ok:
            return response.json().get('accessToken')
    
    except requests.HTTPError:
        # Print response text in case of an error
        raise Exception(f"{response.status_code} - {response.text} - {response.request.url}")

def login(email, otp_code, user_type="dealer", language=None):

    # Use global variables
    global access_token, refresh_token, access_token_buyer, refresh_token_buyer

    # If auth returns error, throws an exception
    if not authenticate(email, user_type, language):
        raise Exception("Failed to request OTP")

    # If user is a dealer, update dealer's global access token
    if user_type == "dealer":

        refresh_token = get_refresh_token(email, otp_code)
        access_token = get_access_token(refresh_token)

        return access_token
    
    # If user is a buyer, update buyer's global access token
    elif user_type == "buyer":

        refresh_token_buyer = get_refresh_token(email, otp_code)
        access_token_buyer = get_access_token(refresh_token_buyer)
        
        return access_token_buyer