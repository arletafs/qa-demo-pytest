import pytest
import pytest_check as check
from config.config_loader import config
from reqs import get_email as email
from test_utils import *

@pytest.fixture(scope="module")
def data(retail_lead):

    # Get lead id
    lead_id = retail_lead['id']

    # Find email DealerLeadReassigned
    data = email.find_email('DealerLeadReassigned', lead_id)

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

def test_email(data, cms_data, assign_lead, retail_lead):
    
    # Assert that email should be received
    assert data['is_email_found'] is True, f"Email cannot be found. Test ref: {retail_lead['id']}"

    # Define some reusable variables
    content = extract_text(data['email_content'])
    ref = f"Lead ID: {retail_lead['id']}, Email subject: {data['email_subject']}"

    # Verify recipient
    assert_recipient(data['email_recipient'], assign_lead['email'], ref)

    # Verify email sender
    assert_sender(data['email_sender'], config.SENDER, ref)

    # Verify email subject
    expected_subject = cms_data.get('DealerLeadReassigned', 'email', 'subject', assign_lead['language'])
    expected_subject_final = expected_subject.replace("lead.customer.id", retail_lead['customer']['id'])
    assert_subject(data['email_subject'], expected_subject_final, ref)

    # Verify email header   
    assert_text(config.LOGO, content, ref)
    assert_text(config.LOGO_URL, content, ref)

    # Verify greeting
    greeting = (cms_data.get('DealerLeadReassigned', 'email', 'greeting', assign_lead['language']))
    greeting_final = greeting.replace("lead?.salesPerson?.name", assign_lead['name'])
    assert_text(greeting_final, content, ref)

    # Verify customer email
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'emailLabel', assign_lead['language']), content, ref)
    assert_text(retail_lead['customer']['email'], content, ref)

    # Verify customer name
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'nameLabel', assign_lead['language']), content, ref)
    assert_text(retail_lead['customer']['name'], content, ref)

    # Verify customer phone
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'phoneLabel', assign_lead['language']), content, ref)
    assert_text(retail_lead['customer']['phone'], content, ref)

    # Verify car name
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'listingLabel', assign_lead['language']), content, ref)
    assert_text(retail_lead['listing']['name'], content, ref)

    # Verify lead comment
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'commentsLabel', assign_lead['language']), content, ref)
    assert_text(retail_lead['comments'], content, ref)

    # Verify SeezPad link
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'viewInPad', assign_lead['language']), content, ref)
    assert_text(f"{config.SEEZPAD_URL}/lead/retail/{retail_lead['id']}", content, ref)
 
    # Verify Lead ID
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'leadIdLabel', assign_lead['language']), content, ref)
    assert_text(retail_lead['id'], content, ref)

    # Verify Customer ID
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'customerIdLabel', assign_lead['language']), content, ref)
    assert_text(retail_lead['customer']['id'], content, ref)

    # Verify source
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'targetSiteLabel', assign_lead['language']), content, ref)
    assert_text(retail_lead['listing']['targetSite']['name'], content, ref)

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
def test_email_seez(data, cms_data, assign_lead, retail_lead):

    # Assert that email should be received
    assert data['is_email_found'] is True, f"Email cannot be found. Test ref: {retail_lead['id']}"

    # Define some reusable variables
    content = extract_text(data['email_content'])
    ref = f"Lead ID: {retail_lead['id']}, Email subject: {data['email_subject']}"

    # Verify retailTitle
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'retailTitle', assign_lead['language']), content, ref)

    # Verify subtitle
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'retailSubtitle', assign_lead['language']), content, ref)

    # Verify instructions
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'instructions', assign_lead['language']), content, ref)

    # Verify dealer ref
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'referenceNumberLabel', assign_lead['language']), content, ref)
    assert_text(retail_lead['listing']['referenceNumber'], content, ref)

# Skip this test if TARGETSITE is not 'starmark'
@pytest.mark.skipif(config.TARGETSITE != "starmark", reason = "Test only for starmark")
def test_email_starmark(data, cms_data, assign_lead, retail_lead):

    # Assert that email should be received
    assert data['is_email_found'] is True, f"Email cannot be found. Test ref: {retail_lead['id']}"

    # Define some reusable variables
    content = extract_text(data['email_content'])
    ref = f"Lead ID: {retail_lead['id']}, Email subject: {data['email_subject']}"

    # Verify retailTitle
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'retailTitle', assign_lead['language']), content, ref)

    # Verify subtitle
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'retailSubtitle', assign_lead['language']), content, ref)

    # Verify instructions
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'instructions', assign_lead['language']), content, ref)

    # Verify dealer ref
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'referenceNumberLabel', assign_lead['language']), content, ref)
    assert_text(retail_lead['listing']['referenceNumber'], content, ref)

# Skip this test if TARGETSITE is not 'aam'
@pytest.mark.skipif(config.TARGETSITE != "aam", reason = "Test only for aam")
def test_email_aam(data, cms_data, assign_lead, retail_lead):

    # Assert that email should be received
    assert data['is_email_found'] is True, f"Email cannot be found. Test ref: {retail_lead['id']}"

    # Define some reusable variables
    content = extract_text(data['email_content'])
    ref = f"Lead ID: {retail_lead['id']}, Email subject: {data['email_subject']}"

    # Verify retailTitle
    assert_text(cms_data.get('aam', 'DealerLeadReassigned', 'retailTitle', assign_lead['language']), content, ref)

    # Verify subtitle
    assert_text(cms_data.get('aam', 'DealerLeadReassigned', 'retailSubtitle', assign_lead['language']), content, ref)

    # Verify instructions
    assert_text(cms_data.get('aam', 'DealerLeadReassigned', 'instructions', assign_lead['language']), content, ref)

    # Verify dealer ref
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'referenceNumberLabel', assign_lead['language']), content, ref)
    assert_text(retail_lead['listing']['referenceNumber'], content, ref)

# Skip this test if TARGETSITE is not 'bag'
@pytest.mark.skipif(config.TARGETSITE != "bag", reason = "Test only for bag")
def test_email_bag(data, cms_data, assign_lead, retail_lead):

    # Assert that email should be received
    assert data['is_email_found'] is True, f"Email cannot be found. Test ref: {retail_lead['id']}"

    # Define some reusable variables
    content = extract_text(data['email_content'])
    ref = f"Lead ID: {retail_lead['id']}, Email subject: {data['email_subject']}"

    # Verify retailTitle
    assert_text(cms_data.get('bag', 'DealerLeadReassigned', 'retailTitle', assign_lead['language']), content, ref)

    # Verify subtitle
    assert_text(cms_data.get('bag', 'DealerLeadReassigned', 'retailSubtitle', assign_lead['language']), content, ref)

    # Verify instructions
    assert_text(cms_data.get('bag', 'DealerLeadReassigned', 'instructions', assign_lead['language']), content, ref)

    # Verify dealer ref
    assert_text(cms_data.get('bag', 'DealerLeadReassigned', 'referenceNumberLabel', assign_lead['language']), content, ref)
    assert_text(retail_lead['listing']['referenceNumber'], content, ref)

# Skip this test if TARGETSITE is not 'terminalen'
@pytest.mark.skipif(config.TARGETSITE != "terminalen", reason = "Test only for terminalen")
def test_email_terminalen(data, cms_data, assign_lead, retail_lead):

    # Assert that email should be received
    assert data['is_email_found'] is True, f"Email cannot be found. Test ref: {retail_lead['id']}"

    # Define some reusable variables
    content = extract_text(data['email_content'])
    ref = f"Lead ID: {retail_lead['id']}, Email subject: {data['email_subject']}"

    # Verify retailTitle
    assert_text(cms_data.get('terminalen', 'DealerLeadReassigned', 'retailTitle', assign_lead['language']), content, ref)

    # Verify subtitle
    assert_text(cms_data.get('terminalen', 'DealerLeadReassigned', 'retailSubtitle', assign_lead['language']), content, ref)

    # Verify instructions
    assert_text(cms_data.get('terminalen', 'DealerLeadReassigned', 'instructions', assign_lead['language']), content, ref)

    # Verify dealer ref
    assert_text(cms_data.get('terminalen', 'DealerLeadReassigned', 'referenceNumberLabel', assign_lead['language']), content, ref)
    assert_text(retail_lead['listing']['referenceNumber'], content, ref)

# Skip this test if TARGETSITE is not 'barchetti'
@pytest.mark.skipif(config.TARGETSITE != "barchetti", reason = "Test only for barchetti")
def test_email_barchetti(data, cms_data, assign_lead, retail_lead):

    # Assert that email should be received
    assert data['is_email_found'] is True, f"Email cannot be found. Test ref: {retail_lead['id']}"

    # Define some reusable variables
    content = extract_text(data['email_content'])
    ref = f"Lead ID: {retail_lead['id']}, Email subject: {data['email_subject']}"

    # Verify retailTitle
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'retailTitle', assign_lead['language']), content, ref)

    # Verify subtitle
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'retailSubtitle', assign_lead['language']), content, ref)

    # Verify instructions
    assert_text(cms_data.get('DealerLeadReassigned', 'email', 'instructions', assign_lead['language']), content, ref)
