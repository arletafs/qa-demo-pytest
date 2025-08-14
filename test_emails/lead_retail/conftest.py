import pytest
from config.config_loader import config
from reqs import lead_create as create
from reqs import lead_get as get
from reqs import get_available_sp as sp
from reqs import lead_assign as assign
from reqs import auth as auth

# All of these fixtures are initialized once and shared by all tests inside current directory

@pytest.fixture(scope="package")
def refresh_auth():

    # Refresh global access token (to avoid token expiration)
    auth.login(config.SEEZPAD_EMAIL, config.OTP)

@pytest.fixture(scope="package")
def buyer_login(refresh_auth, customer):

    # Log in as buyer using default language for email localization
    auth.login(customer['email'], config.OTP, "buyer", config.LANGUAGE)

@pytest.fixture(scope="package")
def retail_lead(buyer_login, retail_listing, customer):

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
    lead_data = get.get_lead(config.CUSTOMER_EMAIL, "retail", config.TARGETSITE_ID)
    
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