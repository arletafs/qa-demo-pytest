import pytest
import pytest_check as check
from config.config_loader import config
from test_utils import *

def test_create(retail_lead, retail_listing):

    # Define test ref
    ref = f"Lead ID: {retail_lead['id']}"

    # Verify state is open
    assert_value(retail_lead['state'], 'open', ref)

    # Verify lead has correct customer
    assert_value(retail_lead['customer']['email'], config.CUSTOMER_EMAIL_API, ref)

    # Verify lead has correct listing
    assert_value(retail_lead['listing']['id'], retail_listing['id'], ref)

    # Verify lead has correct comment
    assert_value(retail_lead['comments'], 'automation test for logged in user', ref)

    # Verify lead is assigned to a sales person
    assert_not_value(retail_lead['salesPerson'], None, ref)

def test_assign(retail_lead, assign_lead, available_sp):
    
    # Define test ref
    ref = f"Lead ID: {retail_lead['id']}"

    # Verify lead is assigned to correct sales person
    assert_value(assign_lead['email'], available_sp['email'], ref)

def test_update_contacted(retail_lead, update_lead_contacted):

    # Define test ref
    ref = f"Lead ID: {retail_lead['id']}"

    # Verify lead has correct state
    assert_value(update_lead_contacted['state'], 'contacted', ref)

    # Verify lead has correct comment
    assert_value(update_lead_contacted['comments'], 'comment updated', ref)

def test_update_closed(retail_lead, update_lead_closed):

    # Define test ref
    ref = f"Lead ID: {retail_lead['id']}"

   # Verify lead has correct state
    assert_value(update_lead_closed['state'], 'closed', ref)

def test_convert(retail_lead, convert_lead):

    # Define test ref
    ref = f"Lead ID: {retail_lead['id']}"

    # Verify an order is created (order is not null)
    assert_not_value(convert_lead['id'], '', ref)

def test_lead_after_converted(retail_lead, lead_after_converted):

    # Define test ref
    ref = f"Lead ID: {retail_lead['id']}"

    # Verify lead has correct state
    assert_value(lead_after_converted['state'], 'converted', ref)