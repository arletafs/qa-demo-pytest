import pytest
from config.config_loader import config
from reqs import get_customer as test_customer
from reqs import get_listing as test_listing
from reqs import auth as auth

# All of these fixtures initialized once and shared by all tests in the root directory

@pytest.fixture(scope="session")
def setup_auth():

    # Generate access token and store it globally
    auth.login(config.SEEZPAD_EMAIL, config.OTP)

@pytest.fixture(scope="session")
def retail_listing(setup_auth):
    # Get retail listing ID
    return test_listing.get_listing(config.TARGETSITE_ID, "retail")

@pytest.fixture(scope="session")
def lease_listing(setup_auth):
    # Get lease listing ID
    return test_listing.get_listing(config.TARGETSITE_ID, "lease")

@pytest.fixture(scope="session")
def wholesale_listing(setup_auth):
    # Get wholesale listing ID
    return test_listing.get_listing(config.TARGETSITE_ID, "wholesale")
    
@pytest.fixture(scope="session")
def customer(setup_auth):
    # Get customer data
    return test_customer.get_customer(config.CUSTOMER_EMAIL_API)