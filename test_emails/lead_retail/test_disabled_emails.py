import pytest
import pytest_check as check
from config.config_loader import config
from reqs import get_email as email
from test_utils import *
import re

@pytest.fixture(scope="module")
def data(retail_lead):

    # Get lead id
    lead_id = retail_lead['lead_id']

    # Try to fetch emails that are disabled for some dealers
    customer_create_lead = email.find_email('CustomerCreateLead', lead_id, max_retries=1)

    return {
        'lead_id': lead_id,
        'customer_create_lead': customer_create_lead,
    }
    
@pytest.mark.skipif(config.TARGETSITE != "barchetti", reason = "Skip test for non barchetti")
def test_barchetti(data):

    # Assert that these emails are not received
    assert data['customer_create_lead'] is None, f"Email should NOT be sent. Test ref: {data['lead_id']}"

@pytest.mark.skipif(config.TARGETSITE != "bag", reason = "Skip test for non bag")
def test_bag(data):

    # Assert that these emails are not received
    assert data['customer_create_lead'] is None, f"Email should NOT be sent. Test ref: {data['lead_id']}"

@pytest.mark.skipif(config.TARGETSITE != "terminalen", reason = "Skip test for non terminalen")
def test_terminalen(data):

    # Assert that these emails are not received
    assert data['customer_create_lead'] is None, f"Email should NOT be sent. Test ref: {data['lead_id']}"