import pytest
from config.config_loader import config
from reqs import lead_create as create
from reqs import lead_get as get
from reqs import get_available_sp as sp
from reqs import lead_assign as assign
from reqs import lead_update as update
from reqs import lead_convert as convert
from reqs import order_get as existing_order
from reqs import order_cancel as cancel
from reqs import reservation_get as res_get
from reqs import reservation_cancel as res_cancel
from reqs import listing_update as update_listing
from reqs import auth as auth

# All of these fixtures are initialized once and shared by all tests inside current directory

@pytest.fixture(scope="package")
def refresh_auth(customer):

    # Refresh global access token (to avoid token expiration)
    auth.login(config.SEEZPAD_EMAIL, config.OTP)

    # Log in as buyer using default language for email localization
    auth.login(customer['email'], config.OTP, "buyer", 'da')

@pytest.fixture(scope="package")
def cancel_ongoing_order(refresh_auth, customer, retail_listing):

    # Get customer ID from fixture
    customer_id = customer['id']

    # Define ongoing states
    ongoing_states = ["ongoing", "confirmed", "submitted", "done", "prepared", "preparing", "delivered"]
    
    # Get an ongoing order for given customer
    ongoing_order_customer = existing_order.get_order(config.CUSTOMER_EMAIL_API, ongoing_states)

    # If there is an ongoing order for given customer, cancel the order
    if ongoing_order_customer:
        data = cancel.cancel_order(ongoing_order_customer['id'])
    
    # Get an ongoing order for given listing
    ongoing_order_listing = existing_order.get_order(retail_listing['referenceNumber'], ongoing_states)

    # If there is an ongoing order for given listing, cancel the order
    if ongoing_order_listing:
        data = cancel.cancel_order(ongoing_order_listing['id'])

@pytest.fixture(scope="package")
def retail_lead(cancel_ongoing_order, retail_listing, customer):

    # Get customer ID from fixture
    customer_id = customer['id']

    # Get retail listing ID from fixture
    retail_listing_id = retail_listing['id']

    # Set anon data as None, as user is logged in
    anon_data = None

    # Set postal code
    postal_code = "11111"

    # Set national ID when target site = AAM
    if (config.TARGETSITE == "aam"):
        national_id = "12345678654"
    else: 
        national_id = None
    
    # Create retail lead
    create_lead = create.create_lead(retail_listing_id, "retail", customer_id, anon_data, postal_code, national_id)

    # Get recently created lead data
    lead_data = get.get_lead(config.CUSTOMER_EMAIL_API, "retail", config.TARGETSITE_ID)
    
    return lead_data

@pytest.fixture(scope="package")
def available_sp(retail_listing, retail_lead):

    # Get retail listing ID from fixture
    retail_listing_id = retail_listing['id']

    # Get current sales person assigned to the lead
    lead_assignee = retail_lead['salesPerson']['email']

    # Get a sales person for given listing, that is not assigned to the lead
    available_sp = sp.get_available_sales(retail_listing_id, lead_assignee)

    return available_sp

@pytest.fixture(scope="package")
def assign_lead(retail_lead, available_sp):

    # Get lead ID
    lead_id = retail_lead['id']

    # Get available sales person that can be assigned to the lead
    lead_new_sp = available_sp['id']

    # Assign lead to the new sales person
    new_sp = assign.assign_lead(lead_id, lead_new_sp)

    return new_sp

@pytest.fixture(scope="package")
def update_lead_contacted(assign_lead, retail_lead):

    # Get lead ID
    lead_id = retail_lead['id']

    # Update lead with new comment and state
    data = update.update_lead(lead_id, 'comment updated', 'contacted')

    return data

@pytest.fixture(scope="package")
def update_lead_closed(update_lead_contacted, retail_lead):

    # Get lead ID
    lead_id = retail_lead['id']

    # Update lead with new comment and state
    data = update.update_lead(lead_id, 'comment updated', 'closed')

    return data

@pytest.fixture(scope="package")
def convert_lead(retail_lead, update_lead_closed):

    # Get lead ID
    lead_id = retail_lead['id']

    # Get listing ID
    listing_id = retail_lead['listing']['id']

    # Get listing ID
    customer_id = retail_lead['customer']['id']

    # Convert lead
    data = convert.convert_lead(lead_id, listing_id, customer_id)

    return data

@pytest.fixture(scope="package")
def lead_after_converted(retail_lead, convert_lead):

    # Get recently created lead data
    lead_data = get.get_lead(config.CUSTOMER_EMAIL_API, "retail", config.TARGETSITE_ID)
    
    return lead_data