import pytest
from config.config_loader import config
from reqs import order_get as get
from reqs import order_cancel as cancel
from reqs import get_customer as test_customer
from reqs import get_listing as test_listing
from reqs import auth as auth
from reqs.get_cms_data import CMSData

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
    return test_customer.get_customer(config.CUSTOMER_EMAIL)

@pytest.fixture(scope="session")
def cms_data(setup_auth):
    # Get content from CMS as the source of data verification
    cms_instance = CMSData()
    return cms_instance