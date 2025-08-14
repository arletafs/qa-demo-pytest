import pytest
import pytest_check as check
import re
from config.config_loader import config
from test_utils import *
import logging

# Configure the logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO) 

def test_handshake(handshake, send_first_message, request_metadata):

    # Verify websocket connection is established
    assert "success" in handshake, f"Handshake failed: {handshake}"

    # Log metadata
    logger.info(request_metadata)

def test_showrooms(message_showrooms):

    # Get test reference
    question = message_showrooms['message']
    response = message_showrooms['response']
    expected_showroom_ids = message_showrooms['showroom_ids']
    returned_showroom_ids = message_showrooms['returned_ids']

    # Verify location component is returned when asking about showrooms
    assert_contain('seez-sdk-location-cards', response)

    # Run this if showroom ID is retured
    if expected_showroom_ids:

        # Verify all dealer's showrooms are returned
        for expected_showroom in expected_showroom_ids:
            assert_contain(expected_showroom, returned_showroom_ids, f"This showroom ID is not returned: {expected_showroom}")

        # Verify all returned showrooms belong to dealer
        for returned_showroom in returned_showroom_ids:
            assert_contain(returned_showroom, expected_showroom_ids, f"This showroom ID does not belong to dealer: {returned_showroom}")
    
    # Log chat
    logger.info(f"\nQuestion: {question}\nResponse: {response}")

def test_book_test_drive(message_test_drive, get_bot):

    # Get test reference
    question = message_test_drive['message']
    response = message_test_drive['response']
    test_drive_url = get_bot['lead_url_test_drive']

    # Verify contact button is returned when asking about test drive
    assert_contain('seez-sdk-contact-button', response)

    # Verify button type
    assert_contain('type="testDrive"', response)
    
    # Verify contact button redirects to test drive url
    assert_contain(test_drive_url, response)

    # Log chat
    logger.info(f"\nQuestion: {question}\nResponse: {response}")

def test_book_service(message_book_service, get_bot):

    # Get test reference
    question = message_book_service['message']
    response = message_book_service['response']
    service_url = get_bot['lead_url_service']

    # Verify contact button is returned when asking about booking a service
    assert_contain('seez-sdk-contact-button', response)

    # Verify button type
    assert_contain('type="service"', response)
    
    # Verify contact button redirects to service url
    assert_contain(service_url, response)

    # Log chat
    logger.info(f"\nQuestion: {question}\nResponse: {response}")

def test_body_type(message_body_type, data_mapping_lib):

    # Get test reference
    question = message_body_type['message']
    response = message_body_type['response']
    requested_body_type = message_body_type['requested_body_type']
    returned_car_ids = message_body_type['returned_ids']
    returned_car_body_types = message_body_type['body_types']
    returned_car_variants = message_body_type['variants']

    # Verify carousel is returned when asking about certain body type
    assert_contain('seez-sdk-carousel', response)

    # Run this test if carousel is retured
    if returned_car_ids:

        for body_type, variant, id in zip(returned_car_body_types, returned_car_variants, returned_car_ids):
            
            # Verify bot returns correct body type according to the data mapping
            if requested_body_type.lower() in data_mapping_lib:

                assert_contain(
                    data_mapping_lib[requested_body_type.lower()],
                    [body_type.lower(), variant.lower()],
                    f"Car ID {id} has incorrect bodyType: '{body_type}', variant: {variant}"
                )

    # Log chat
    logger.info(f"\nQuestion: {question}\nResponse: {response}")

def test_nth_carousel(message_nth_carousel, message_body_type, get_bot, data_mapping_lib):

    # Get test reference
    question = message_nth_carousel['message']
    response = message_nth_carousel['response']
    returned_car_ids = message_body_type['returned_ids']
    failsafe_message = get_bot['failsafe_message']

    # Run this if carousel is retured on the previous message
    if returned_car_ids:

        # Only run this if failsafe message is configured for the bot
        if failsafe_message != '' or failsafe_message != None:

            # Verify bot does not return failsafe message
            assert_not_contain(failsafe_message, response)

        # Only run this if bot's language is English
        if (
            get_bot['language'] == "en-US" or 
            get_bot['language'] == "en-GB" or 
            get_bot['language'] == "en-AU" or 
            get_bot['language'] == ""
        ):

            # Format expected color and response texts
            listing_color = message_nth_carousel['second_car_color'].lower()
            response_lowercase = response.lower()

            # Verify bot returns correct color belongs to the second car
            assert_contain([listing_color], [response_lowercase], f"Bot responded with incorrect color for the second car. It should be: {listing_color}")

        # Log chat
        logger.info(f"\nQuestion: {question}\nResponse: {response}\nPrevious carousel: {returned_car_ids}")
    
    else:
        pytest.skip(f"Carousel was not returned")

def test_comparison(message_comparison):

    # Get test reference
    question = message_comparison['message']
    response = message_comparison['response']
    returned_car_ids = message_comparison['returned_ids']
    returned_car_fuel_types = message_comparison['fuel_types']

    # Verify comparison component is returned when asking to compare some cars
    assert_contain('seez-sdk-comparison-table', response)

    # Run this only if carousel is retured
    if returned_car_ids != None:

        for fuel_type, id in zip(returned_car_fuel_types, returned_car_ids):

            # Verify returned listing has fuel type either Electric or Hybrid
            assert_contain(['electric', 'hybrid'], [fuel_type.lower()], f"Car ID {id} has incorrect fuel type: {fuel_type}")
    
    # Log chat
    logger.info(f"\nQuestion: {question}\nResponse: {response}")

def test_handover_human(message_handover_to_human, get_bot):

    # Get test reference
    question = message_handover_to_human['message']
    response = message_handover_to_human['response']
    human_handover_url = get_bot['human_handover_url']
    human_handover_text = get_bot['human_handover_text']

    # Verify bot returns human handover url
    assert_contain(human_handover_url, response)

    # Verify bot returns human handover text
    assert_contain(human_handover_text, response)

    # Log chat
    logger.info(f"\nQuestion: {question}\nResponse: {response}")

def test_out_of_topic(message_out_of_topic, get_bot):

    # Get test reference
    question = message_out_of_topic['message']
    response = message_out_of_topic['response']
    bot_failsafe = get_bot['failsafe_message']
    bot_contact_url = get_bot['contact_url']

    # Verify bot returns failsafe message
    assert_contain(bot_failsafe, response)
    
    # Verify bot returns contact url
    assert_contain(bot_contact_url, response)

    # Log chat
    logger.info(f"\nQuestion: {question}\nResponse: {response}")

def test_working_hours(message_working_hours, get_bot):

    # Get test reference
    question = message_working_hours['message']
    response = message_working_hours['response']
    failsafe_message = get_bot['failsafe_message']

    # Only run this if failsafe message is configured for the bot
    if failsafe_message != '' or failsafe_message != None:

        # Verify bot does not return failsafe message
        assert_not_contain(failsafe_message, response)

    else:

        # Skip the test if there is no failsafe to verify
        pytest.skip(f"Unable to verify that failsafe should not be returned, because there is no failsafe configured")
    
    # Log chat
    logger.info(f"\nQuestion: {question}\nResponse: {response}")

def test_cheapest_cars(message_cheapest_cars):

    # Get test reference
    question = message_cheapest_cars['message']
    response = message_cheapest_cars['response']

    # Verify carousel is returned when asking about cheapest cars
    assert_contain('seez-sdk-carousel', response)

    # Log chat
    logger.info(f"\nQuestion: {question}\nResponse: {response}")

def test_color(message_color, data_mapping_lib):

    # Get test reference
    question = message_color['message']
    response = message_color['response']
    returned_car_ids = message_color['returned_ids']
    returned_car_colors = message_color['colors']

    # Verify carousel is returned when asking about certain color
    assert_contain('seez-sdk-carousel', response)

    # Run this only if carousel is retured
    if returned_car_ids != None:

        for color, id in zip(returned_car_colors, returned_car_ids):

            # Verify returned cars have correct colors
            assert_contain(data_mapping_lib['black'], [color.lower()], f"Car {id} has incorrect color: {color}")

    # Log chat
    logger.info(f"\nQuestion: {question}\nResponse: {response}")

def test_get_car_from_license_plate(message_get_car_from_license_plate, message_color):

    # Get test reference
    question = message_get_car_from_license_plate['message']
    response = message_get_car_from_license_plate['response']
    returned_car_ids = message_color['returned_ids']
    car_id = message_get_car_from_license_plate['car_id']
    car_plate = message_get_car_from_license_plate['car_plate']
    car_price = message_get_car_from_license_plate['car_price']

    # Run this only if carousel is retured from previous question
    if returned_car_ids != None and car_plate != None:

        # Remove price formatting
        response_cleaned = response.replace(",", "").replace(".", "")

        # Verify bot returns correct price
        assert_contain([car_price], [response_cleaned], f"Bot did not respond with correct price for license plate {car_plate}. It should be: {car_price}. Car ID: {car_id}")

        # Log chat
        logger.info(f"\nQuestion: {question}\nResponse: {response}")

    else:

        # Skip the test if there is no car with license plate
        pytest.skip(f"There is no car with license plate from previous carousel")

def test_get_car_from_vin(message_get_car_from_vin, message_color):

    # Get test reference
    question = message_get_car_from_vin['message']
    response = message_get_car_from_vin['response']
    returned_car_ids = message_color['returned_ids']
    car_id = message_get_car_from_vin['car_id']
    car_location_id = message_get_car_from_vin['car_location_id']
    car_vin = message_get_car_from_vin['car_vin']

    # Run this only if carousel is retured from previous question
    if returned_car_ids != None and car_vin != None and car_location_id != None:

        # Verify location component is returned
        assert_contain('seez-sdk-location-cards', response)

        # Verify bot returns correct listing location ID
        assert_contain([car_location_id], [response], f"Bot didn't respond with correct location ID for VIN {car_vin}. It should be: {car_location_id}. Car ID: {car_id}")

        # Log chat
        logger.info(f"\nQuestion: {question}\nResponse: {response}")

    else:
        
        # Skip the test if there is no car with license plate
        pytest.skip(f"There is no car with vin number/location ID from previous carousel")