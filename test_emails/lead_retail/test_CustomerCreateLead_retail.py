import pytest
import pytest_check as check
from config.config_loader import config
from reqs import get_email as email
from test_utils import *

@pytest.fixture(scope="module")
def data(retail_lead):

    # Get lead id
    lead_id = retail_lead['id']

    # Fetch the email data
    data = email.find_email('CustomerCreateLead', lead_id)

    # Return data if email is not found
    if data is None:
        return {
            'is_email_found': False,
            'lead_id': lead_id
        }
    
    else:
        # Return data if email is found
        return {
            'is_email_found': True,
            'email_recipient': data['recipient'],
            'email_sender': data['sender'],
            'email_subject': data['subject'],
            'email_content': data['content']
        }

# Skip this test if TARGETSITE is not 'seez', 'starmark', 'aam'
@pytest.mark.skipif(config.TARGETSITE == "barchetti", reason = "Skip tests for Barchetti")
def test_email(data, cms_data, retail_lead):

    # Assert that email should be received
    assert data['is_email_found'] is True, f"Email cannot be found. Test ref: {retail_lead['id']}"

    # Define some reusable variables
    content = extract_text(data['email_content'])
    ref = f"Lead ID: {retail_lead['id']}, Email subject: {data['email_subject']}"

    # Verify recipient
    assert_recipient(data['email_recipient'], config.CUSTOMER_EMAIL, ref)

    # Verify email sender
    assert_sender(data['email_sender'], config.SENDER, ref)

    # Verify email subject
    expected_subject = cms_data.get('CustomerCreateLead', 'email', 'subject', config.LANGUAGE)
    assert_subject(data['email_subject'], expected_subject, ref)

    # Verify email header   
    assert_text(config.LOGO, content, ref)
    assert_text(config.LOGO_URL, content, ref)

    # Verify greeting
    expected_greeting = cms_data.get('CustomerCreateLead', 'email', 'greeting', config.LANGUAGE)
    expected_greeting_final = (expected_greeting
                    .replace("lead.customer?.name", retail_lead['customer']['name']))
    assert_text(expected_greeting_final, content, ref)

    # Verify Lead ID
    assert_text(cms_data.get('CustomerCreateLead', 'email', 'leadLabel', config.LANGUAGE), content, ref)
    assert_text(retail_lead['id'], content, ref)

    # Verify Customer ID
    assert_text(cms_data.get('CustomerCreateLead', 'email', 'customerIdLabel', config.LANGUAGE), content, ref)
    assert_text(retail_lead['customer']['id'], content, ref)

    # Verify contact support button
    assert_text(cms_data.get('CustomerCreateLead', 'email', 'supportCtaText', config.LANGUAGE), content, ref)
    assert_text(config.CONTACT_SUPPORT, content, ref)
    
    # Verify email footer - privacy
    assert_text(config.FOOTER_PRIVACY, content, ref)
    assert_text(config.PRIVACY_LINK, content, ref)

    # Verify email footer - my account
    assert_text(config.FOOTER_MY_ACCOUNT, content, ref)
    assert_text(config.MY_PROFILE_LINK, content, ref)

    # Verify email footer - terms
    assert_text(config.FOOTER_TERM, content, ref)
    assert_text(config.TERMS_LINK, content, ref)

    # Verify email footer - support
    assert_text(config.FOOTER_SUPPORT, content, ref)
    assert_text(config.SUPPORT_LINK, content, ref)

    # Verify email footer - copyright
    assert_text(config.COPYRIGHT, content, ref)

    # Verify email styling
    email_css = extract_css(data['email_content'])
    assert_css(config.EMAIL_STYLE, data['email_content'], ref)

# Skip this test if TARGETSITE is not 'seez'
@pytest.mark.skipif(config.TARGETSITE != "seez", reason = "Test only for seez")
def test_email_seez(data, cms_data, retail_lead):

    # Assert that email should be received
    assert data['is_email_found'] is True, f"Email cannot be found. Test ref: {retail_lead['id']}"

    # Define some reusable variables
    content = extract_text(data['email_content'])
    ref = f"Lead ID: {retail_lead['id']}, Email subject: {data['email_subject']}"

    # Verify listing image
    assert_text(f"/image/800x0/listings/{retail_lead['listing']['id']}", content, ref)

    # Verify retailTitle
    assert_text(cms_data.get('CustomerCreateLead', 'email', 'retailTitle', config.LANGUAGE), content, ref)

    # Verify textFirst
    assert_text(cms_data.get('CustomerCreateLead', 'email', 'textFirst', config.LANGUAGE), content, ref)

    # Verify textSecond
    assert_text(cms_data.get('CustomerCreateLead', 'email', 'textSecond', config.LANGUAGE), content, ref)

    # Verify textThird
    assert_text(cms_data.get('CustomerCreateLead', 'email', 'textThird', config.LANGUAGE), content, ref)

    # Verify problems text
    assert_text(cms_data.get('CustomerCreateLead', 'email', 'problems', config.LANGUAGE), content, ref)

# Skip this test if TARGETSITE is not 'starmark'
@pytest.mark.skipif(config.TARGETSITE != "starmark", reason = "Test only for starmark")
def test_email_starmark(data, cms_data, retail_lead):

    # Assert that email should be received
    assert data['is_email_found'] is True, f"Email cannot be found. Test ref: {retail_lead['id']}"

    # Define some reusable variables
    content = extract_text(data['email_content'])
    ref = f"Lead ID: {retail_lead['id']}, Email subject: {data['email_subject']}"

    # Verify listing image
    assert_text(f"/image/800x0/listings/{retail_lead['listing']['id']}", content, ref)

    # Verify retailTitle
    assert_text(cms_data.get('CustomerCreateLead', 'email', 'retailTitle', config.LANGUAGE), content, ref)

    # Verify textFirst
    assert_text(cms_data.get('CustomerCreateLead', 'email', 'textFirst', config.LANGUAGE), content, ref)

    # Verify textSecond
    text_second = (cms_data.get('starmark', 'CustomerCreateLead', 'textSecond', config.LANGUAGE))
    text_second_final = (text_second
                        .replace("site.supportEmail", config.SUPPORT_EMAIL))
    assert_text((text_second_final), content, ref)

    # Verify textThird
    assert_text(cms_data.get('CustomerCreateLead', 'email', 'textThird', config.LANGUAGE), content, ref)

    # Verify problems text
    assert_text(cms_data.get('CustomerCreateLead', 'email', 'problems', config.LANGUAGE), content, ref)

# Skip this test if TARGETSITE is not 'aam'
@pytest.mark.skipif(config.TARGETSITE != "aam", reason = "Test only for aam")
def test_email_aam(data, cms_data, retail_lead):

    # Assert that email should be received
    assert data['is_email_found'] is True, f"Email cannot be found. Test ref: {retail_lead['id']}"

    # Define some reusable variables
    content = extract_text(data['email_content'])
    ref = f"Lead ID: {retail_lead['id']}, Email subject: {data['email_subject']}"

    # Verify listing image
    assert_text(f"/image/800x0/", content, ref)

    # Verify retailTitle
    assert_text(cms_data.get('aam', 'CustomerCreateLead', 'retailTitle', config.LANGUAGE), content, ref)

    # Verify textFirst
    assert_text(cms_data.get('CustomerCreateLead', 'email', 'textFirst', config.LANGUAGE), content, ref)

    # Verify textSecond
    text_second = (cms_data.get('aam', 'CustomerCreateLead', 'textSecond', config.LANGUAGE))
    text_second_final = (text_second
                        .replace("site.supportEmail", config.SUPPORT_EMAIL))
    assert_text((text_second_final), content, ref)

    # Verify textThird
    assert_text(cms_data.get('aam', 'CustomerCreateLead', 'textThird', config.LANGUAGE), content, ref)

    # Verify problems text
    assert_text(cms_data.get('CustomerCreateLead', 'email', 'problems', config.LANGUAGE), content, ref)

# Skip this test if TARGETSITE is not 'bag'
@pytest.mark.skipif(config.TARGETSITE != "bag", reason = "Test only for bag")
def test_email_bag(data, cms_data, retail_lead):

    # Assert that email should be received
    assert data['is_email_found'] is True, f"Email cannot be found. Test ref: {retail_lead['id']}"

    # Define some reusable variables
    content = extract_text(data['email_content'])
    ref = f"Lead ID: {retail_lead['id']}, Email subject: {data['email_subject']}"

    # Verify listing image
    assert_text(f"/image/800x0/listings/{retail_lead['listing']['id']}", content, ref)

    # Verify textFirst
    assert_text(cms_data.get('bag', 'CustomerCreateLead', 'textFirst', config.LANGUAGE), content, ref)

    # Verify textSecond
    assert_text(cms_data.get('bag', 'CustomerCreateLead', 'textSecond', config.LANGUAGE), content, ref)

    # Verify textThird
    assert_text(cms_data.get('bag', 'CustomerCreateLead', 'textThird', config.LANGUAGE), content, ref)

    # Verify textFourth
    assert_text(cms_data.get('bag', 'CustomerCreateLead', 'textFourth', config.LANGUAGE), content, ref)

    # Verify problems text
    assert_text(cms_data.get('bag', 'CustomerCreateLead', 'problems', config.LANGUAGE), content, ref)

# Skip this test if TARGETSITE is not 'bag'
@pytest.mark.skipif(config.TARGETSITE != "terminalen", reason = "Test only for terminalen")
def test_email_terminalen(data, cms_data, retail_lead):

    # Assert that email should be received
    assert data['is_email_found'] is True, f"Email cannot be found. Test ref: {retail_lead['id']}"

    # Define some reusable variables
    content = extract_text(data['email_content'])
    ref = f"Lead ID: {retail_lead['id']}, Email subject: {data['email_subject']}"

    # Verify listing image
    assert_text(f"/image/800x0/listings/{retail_lead['listing']['id']}", content, ref)

    # Verify textFirst
    assert_text(cms_data.get('terminalen', 'CustomerCreateLead', 'textFirst', config.LANGUAGE), content, ref)

    # Verify textSecond
    assert_text(cms_data.get('terminalen', 'CustomerCreateLead', 'textSecond', config.LANGUAGE), content, ref)

    # Verify textThird
    assert_text(cms_data.get('terminalen', 'CustomerCreateLead', 'textThird', config.LANGUAGE), content, ref)

    # Verify textFourth
    assert_text(cms_data.get('terminalen', 'CustomerCreateLead', 'textFourth', config.LANGUAGE), content, ref)

    # Verify problems text
    assert_text(cms_data.get('terminalen', 'CustomerCreateLead', 'problems', config.LANGUAGE), content, ref)