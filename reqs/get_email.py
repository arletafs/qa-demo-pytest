import requests
import json
import os
import time
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"

def find_email(notification_id, test_id=None, recipient=None, max_retries=30):

    # Set the maximum number of retries of polling email
    max_retries = max_retries
    retry_count = 0
    is_email_found = False

    # Payload to find email, if recipient is None:
    if recipient is None:
        payload = """
        query getNotifications {
            getNotifications(
                notificationIds: ["%s"],
                testIds: ["%s"],
                page: 1,
                perPage: 1
            ) {
                nodes {
                    id
                    notificationId
                    type
                    sender
                    recipient
                    text
                    targetSiteId
                    data {
                        email {
                            subject
                            html
                        }
                    }
                }
            }
        }
        """ % (notification_id, test_id)

    # Payload to find email, if recipient is provided:
    else:
        payload = """
        query getNotifications {
            getNotifications(
                recipients: ["%s"],
                notificationIds: ["%s"],
                page: 1,
                perPage: 1
            ) {
                nodes {
                    id
                    notificationId
                    type
                    sender
                    recipient
                    text
                    targetSiteId
                    data {
                        email {
                            subject
                            html
                        }
                    }
                }
            }
        }
        """ % (recipient, notification_id)

    # Loop the request until email is received
    while not is_email_found and retry_count < max_retries:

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

            # Parse the response body
            notifications = response.json().get('data', {}).get('getNotifications', {}).get('nodes', [])

            # If email is found, return email data
            if notifications:
                is_email_found = True
                email_data = notifications[0]
                email_id = notifications[0]['id']

                print(f'Email is found, ID: {email_id}')

                return {
                    'sender': email_data['sender'],
                    'recipient': email_data['recipient'][0],
                    'subject': email_data['data']['email']['subject'],
                    'content': email_data['data']['email']['html']
                    }

            # If email is not found and the poll has been ran less than max_retries, retry the request
            else:
                retry_count += 1

                # Wait for 5 seconds before retrying
                time.sleep(5) 
                
        except requests.HTTPError:
        
            # Print response text in case of an error
            raise Exception(f"{response.status_code} - {response.text}")
            
    # If email is not found and the poll has been ran = max_retries, show an error
    if not is_email_found:
        print(f'Max retries reached. Email not found for test data id {test_id}')

        return None