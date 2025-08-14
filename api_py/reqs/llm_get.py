import requests
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth
from test_utils import safe_get

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"

def get_bot(bot_id):

    # Payload to get bot info
    payload = """
    query seezarBot($botId: ID!) { seezarBot(botId: $botId) {
        id
        config {
            botName
            description
            sampleQuestions
            contactURL
            failSafeMessage
            customAttributes { key value }
            language
            termsAndConditions
            leadUrls { type url }
            } } }
    """
    
    variables = {"botId": bot_id}
    
    headers = default_headers.copy()
    headers["Authorization"] = f"Bearer {auth.access_token}"
    
    try:
        response = requests.post(
            f"{config.API_URL}/api", headers=headers,
            json={'query': payload, 'variables': variables}
        )
    
        response.raise_for_status()
        response_body = response.json()

        # Get bot data
        bot_data = response_body['data']['seezarBot']

        # Get all lead urls
        lead_urls = bot_data['config']['leadUrls']

        # Get all custom attributes
        custom_attributes = bot_data['config']['customAttributes']

        if bot_data:

            # Safely get bot data
            bot_config = safe_get(bot_data, 'config')
            contact_url = safe_get(bot_config, 'contactURL')

            # Store default urls
            lead_url_parts = contact_url
            lead_url_service = contact_url
            lead_url_general = contact_url
            lead_url_test_drive = contact_url
            human_handover_url = None
            human_handover_text = None

            # Save lead url if returned
            for url in lead_urls:
                if isinstance(url, dict) and 'type' in url and 'url' in url:
                    if url['type'] == 'parts':
                        lead_url_parts = url['url']
                    elif url['type'] == 'service':
                        lead_url_service = url['url']
                    elif url['type'] == 'general':
                        lead_url_general = url['url']
                    elif url['type'] == 'testDrive':
                        lead_url_test_drive = url['url']

            # Save custom attributes if returned
            for attrib in custom_attributes:
                if isinstance(attrib, dict) and 'key' in attrib and 'value' in attrib:
                    if attrib['key'] == 'humanHandOverURL':
                        human_handover_url = attrib['value']
                    elif attrib['key'] == 'humanHandOverText':
                        human_handover_text = attrib['value']

            # Return bot data
            return {
                'bot_id': bot_data['id'],
                'failsafe_message': safe_get(bot_config, 'failSafeMessage'),
                'contact_url': safe_get(bot_config, 'contactURL'),
                'lead_url_parts': lead_url_parts,
                'lead_url_service': lead_url_service,
                'lead_url_general': lead_url_general,
                'lead_url_test_drive': lead_url_test_drive,
                'human_handover_url': human_handover_url,
                'human_handover_text': human_handover_text
            }
        else:
            raise Exception("No bot data found for the provided bot ID.")

    except requests.HTTPError as e:
        raise Exception(
            f"HTTP Error {e.response.status_code}:\n"
            f"Response: {e.response.text}\n"
            f"Request URL: {e.request.url}\n"
            f"Request Method: {e.request.method}"
        )
    except Exception as e:
        raise Exception(f"An error occurred: {str(e)}")
