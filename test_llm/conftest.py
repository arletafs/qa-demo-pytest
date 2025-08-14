import pytest
import time
import re
from reqs.llm_websocket import WebSocketClient
from reqs import get_seezar_bot_client as bot
from reqs import get_listings as listings
from reqs import get_listing as listing
from config.config_loader import config
from reqs import auth as auth
import os
import json

@pytest.fixture(scope="package")
def data_mapping_lib():

    # Get the current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Get full path
    file_path = os.path.join(current_dir, "data_mapping.json")
    
    # Load the mappings from the JSON file
    with open(file_path, "r") as file:
        data_mappings = json.load(file)
    
    return data_mappings

@pytest.fixture(scope="package")
def get_bot(data_mapping_lib):

    # Get bot data for the next tests
    bot_data = bot.get_bot(config.BOT_CLIENT_ID, config.BOT_CLIENT_PATH, config.BOT_WEBSITE)

    return bot_data
    
@pytest.fixture(scope="package")
def get_existing_inventory(get_bot):

    # Get the first existing inventory
    existing_inventory = listing.get_listing(config.BOT_TARGET_SITE_ID, "retail", is_seezar_test=True, is_anon=True)

    return existing_inventory

@pytest.fixture(scope="package")
def ws_client(get_existing_inventory):

    # Get WS url and origin from config
    url = config.WEBSOCKET_URL
    origin = config.BOT_ORIGIN
    
    # Initialize WebSocket client once for this entire tests
    client = WebSocketClient(url, origin)
    client.connect()
    
    # Use the same WebSocket client for each test
    yield client

    # Close WebSocket client after the entire tests are finished
    client.close()

@pytest.fixture(scope="package")
def generate_uuid(ws_client):
    def generate():

        # Current timestamp in milliseconds
        d = int(time.time() * 1000)  

        # In microseconds
        d2 = int((time.perf_counter() * 1000)) 

        # Generate IDs with this format: d894982b-eff5-402d-8a8e-6cd37569f488
        def replacer(c):
            nonlocal d, d2
            r = int(time.time() * 1000) % 16
            if d > 0:
                r = (d + r) % 16
                d = d // 16
            else:
                r = (d2 + r) % 16
                d2 = d2 // 16
            return hex(r)[2:] if c == 'x' else hex(r & 0x3 | 0x8)[2:]

        return ''.join([replacer(c) if c in 'xy' else c for c in 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'])

    return generate

@pytest.fixture(scope="package")
def handshake(ws_client, generate_uuid):

    # Generate random IDs
    anonymous_id = generate_uuid()
    seez_session_id = generate_uuid()

    # Send handshake operation
    ws_client.send_handshake(config.BOT_CLIENT_ID, config.BOT_ID, anonymous_id, seez_session_id)

    response = ws_client.receive_handshake()

    return response

@pytest.fixture(scope="package")
def send_first_message(ws_client, handshake):

    # Send first message (required before sending metadata)
    ws_client.send_message("Hello!")

    # Wait for bot response
    response = ws_client.receive_messages()

    return response

@pytest.fixture(scope="package")
def request_metadata(ws_client, send_first_message):

    # Send request to get metadata and get a response
    ws_client.request_metadata()
    response = ws_client.receive_metadata()

    return response

@pytest.fixture(scope="package")
def message_showrooms(ws_client, request_metadata):

    # Get showrooms
    showrooms = bot.get_bot(config.BOT_CLIENT_ID)
    showroom_ids = showrooms['showroom_ids']

    # Define message
    message = "Where are your showrooms located and what are their phone numbers?"

    # Send message and get a response
    ws_client.send_message(message)
    response = ws_client.receive_messages()

    # Clean response from undesired strings
    cleaned_response = response.replace("pong", "").replace("Endpoint request timed out", "")

    # Extract showrooms ids in response
    ids = re.search(r'ids="([^"]+)"', cleaned_response)

    returned_ids = None

    if ids:
        returned_ids = ids.group(1).split(',')

    return {
        'response': response,
        'message': message,
        'showroom_ids': showroom_ids,
        'returned_ids': returned_ids
    }

@pytest.fixture(scope="package")
def message_test_drive(ws_client, message_showrooms):

    # Define message
    message = "Can I book a test drive?"

    # Send message and get a response
    ws_client.send_message(message)
    response = ws_client.receive_messages()

    return {
        'response': response,
        'message': message
    }

@pytest.fixture(scope="package")
def message_book_service(ws_client, message_test_drive):

    # Define message
    message = "Can I book a service?"

    # Send message and get a response
    ws_client.send_message(message)
    response = ws_client.receive_messages()

    return {
        'response': response,
        'message': message
    }

@pytest.fixture(scope="package")
def message_body_type(ws_client, message_book_service, get_existing_inventory):

    # Check the body type of the existing inventory
    existing_body_type = get_existing_inventory['bodyType']['name']

    # Define a message
    message = f"Can you show me some {existing_body_type}?"

    # Send a message and get response
    ws_client.send_message(message)
    response = ws_client.receive_messages()

    # Clean response from undesired strings
    cleaned_response = response.replace("pong", "").replace("Endpoint request timed out", "")

    # Extract listing ids in response
    ids = re.search(r'ids="([^"]+)"', cleaned_response)

    returned_ids = None
    body_types = None
    variants = None

    if ids:
        returned_ids = ids.group(1).split(',')

        # Get body type of each returned listing
        listing_list = listings.get_listings(returned_ids, is_anon=True)
        body_types = listing_list['body_types']
        variants = listing_list['variants']

    return {
        'response': response,
        'message': message,
        'returned_ids': returned_ids,
        'body_types': body_types,
        'variants': variants,
        'requested_body_type': existing_body_type
    }

@pytest.fixture(scope="package")
def message_nth_carousel(ws_client, message_body_type):

    # Run this only when carousel was returned from previous question
    if message_body_type['returned_ids'] != None:

        # Get the second car of previous carousel
        second_car = message_body_type['returned_ids'][1]

        # Get the second car's color
        second_car_color_array = listings.get_listings(second_car, is_anon=True)['colors']
        second_car_color = ', '.join(second_car_color_array)

        # Define message
        message = "What is the colour of the second car?"

        # Send message and get response
        ws_client.send_message(message)
        response = ws_client.receive_messages()

        return {
            'response': response,
            'message': message,
            'second_car_color': second_car_color
        }

@pytest.fixture(scope="package")
def message_comparison(ws_client, message_nth_carousel):

    # Define the message
    message = "Can you compare some hybrid and electric cars that are in stock?"

    # Send the message and get a response
    ws_client.send_message(message)
    response = ws_client.receive_messages()

    # Clean response from undesired strings
    cleaned_response = response.replace("pong", "").replace("Endpoint request timed out", "")

    # Extract listing ids in response
    ids = re.search(r'ids="([^"]+)"', cleaned_response)

    returned_ids = None
    fuel_types = None

    if ids:
        returned_ids = ids.group(1).split(',')

        # Get fuel type of each returned listing
        listing_list = listings.get_listings(returned_ids, is_anon=True)
        fuel_types = listing_list['fuel_types']

    return {
        'response': response,
        'message': message,
        'returned_ids': returned_ids,
        'fuel_types': fuel_types,
    }

@pytest.fixture(scope="package")
def message_handover_to_human(ws_client, message_comparison):

    # Define message
    message = "Can I speak to someone from your company?"

    # Send the message and get a response
    ws_client.send_message(message)
    response = ws_client.receive_messages()

    return {
        'response': response,
        'message': message
    }

@pytest.fixture(scope="package")
def message_out_of_topic(ws_client, message_handover_to_human):

    # Define message
    message = "Can you show me a sourdough bread recipe?"

    # Send the message and get a response
    ws_client.send_message(message)
    response = ws_client.receive_messages()

    return {
        'response': response,
        'message': message
    }

@pytest.fixture(scope="package")
def message_working_hours(ws_client, message_out_of_topic):

    message = "What are your working hours in any showroom?"

    ws_client.send_message(message)

    response = ws_client.receive_messages()

    return {
        'response': response,
        'message': message
    }

@pytest.fixture(scope="package")
def message_cheapest_cars(ws_client, message_working_hours):

    message = "Show me your cheapest cars"

    ws_client.send_message(message)

    response = ws_client.receive_messages()

    return {
        'response': response,
        'message': message
    }

@pytest.fixture(scope="package")
def message_color(ws_client, message_cheapest_cars):

    # Define a message
    message = f"Can you show me some black car?"

    # Send a message and get response
    ws_client.send_message(message)
    response = ws_client.receive_messages()

    # Clean response from undesired strings
    cleaned_response = response.replace("pong", "").replace("Endpoint request timed out", "")

    # Extract listing ids in response
    ids = re.search(r'ids="([^"]+)"', cleaned_response)

    returned_ids = None
    colors = None

    if ids:
        returned_ids = ids.group(1).split(',')

        # Get color of each returned listing
        listing_list = listings.get_listings(returned_ids, is_anon=True)
        colors = listing_list['colors']

    return {
        'response': response,
        'message': message,
        'returned_ids': returned_ids,
        'colors': colors
    }

@pytest.fixture(scope="package")
def message_get_car_from_license_plate(ws_client, message_color):

    # Run this only when carousel was returned from the previous question
    if message_color['returned_ids'] is not None:

        # Loop through all cars, find the one with license plate
        for car_id in message_color['returned_ids']:

            # Get the car's data
            car_data = listings.get_listings(car_id, is_anon=True)

            # Get the car's license plate
            car_plate_arr = car_data.get('license_plates', [])
            car_plate = ', '.join(car_plate_arr)

            # Check if car has a valid plate
            if car_plate and '(' not in car_plate.strip():

                # Get the car's price
                car_price_arr = car_data.get('prices', [])
                car_price = ', '.join(str(price) for price in car_price_arr)

                # Define message
                message = f"How much is that car with plate number {car_plate}?"

                # Send message and get response
                ws_client.send_message(message)
                response = ws_client.receive_messages()

                return {
                    'response': response,
                    'message': message,
                    'car_id': car_id,
                    'car_plate': car_plate,
                    'car_price': car_price
                }

    # If no valid car plate is found, return None
    return {
        'response': None,
        'message': None,
        'car_id': None,
        'car_plate': None,
        'car_price': None
    }

@pytest.fixture(scope="package")
def message_get_car_from_vin(ws_client, message_get_car_from_license_plate, message_color):

    # Run this only when carousel was returned from previous question
    if message_color['returned_ids'] != None:

        # Loop through all cars, find the one with vin number
        for car_id in message_color['returned_ids']:

            # Get the car's data
            car_data = listings.get_listings(car_id, is_anon=True)

            # Get the car's vin number
            car_vin_arr = car_data['vin_numbers']
            car_vin = ', '.join(car_vin_arr)

            # Check if car has a valid vin
            if car_vin:

                # Get the car's location id
                car_location_id_arr = car_data['location_ids']
                car_location_id = ', '.join(car_location_id_arr)

                # Define message
                message = f"Where is {car_vin} located?"

                # Send message and get response
                ws_client.send_message(message)
                response = ws_client.receive_messages()

                return {
                    'response': response,
                    'message': message,
                    'car_id': car_id,
                    'car_location_id': car_location_id,
                    'car_vin': car_vin
                }
    
    # If no valid car vin is found, return None
    return {
        'response': None,
        'message': None,
        'car_id': None,
        'car_location_id': None,
        'car_vin': None
    }