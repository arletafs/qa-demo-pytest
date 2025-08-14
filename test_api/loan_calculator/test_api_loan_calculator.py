import pytest
import pytest_check as check
from config.config_loader import config
from test_utils import *

def test_loan_calculation_starmark(listing, starmark):

    # Define test ref
    ref = f"Listing Ref: {listing['starmark']['referenceNumber']}"

    # Verify list of available interest types is returned correctly
    assert_value(starmark['data']['interest_types'], ['fixed', 'variable'], ref)

    # Verify downpayment is returned correctly
    assert_not_value(starmark['data']['downpayment'], None, ref)

    # Verify interest type is returned correctly
    assert_value(starmark['data']['interest_type'], starmark['input_type'], ref)

    # Check if input terms < allowed max terms
    if (starmark['input_terms'] < starmark['data']['max_payment_terms']):

        # Verify terms is returned correctly
        assert_value(starmark['data']['payment_terms'], starmark['input_terms'], ref)
    
    else:

        # If input term > max term, default to max term
        assert_value(starmark['data']['payment_terms'], starmark['data']['max_payment_terms'], ref)

    # Verify Santander logo is returned correctly
    assert_value(starmark['data']['logo'], '/image/0x0/financing-providers/santander.png' , ref)

    # Verify numbers coming from Santander are returned correctly
    assert_not_value(starmark['data']['financed_amount'], None , ref)
    assert_not_value(starmark['data']['downpayment_total'], None , ref)
    assert_not_value(starmark['data']['downpayment_pct'], None , ref)
    assert_not_value(starmark['data']['total_payable'], None , ref)
    assert_not_value(starmark['data']['total_loan_cost'], None , ref)
    assert_not_value(starmark['data']['monthly_payment'], None , ref)
    assert_not_value(starmark['data']['interest_rate'], None , ref)
    assert_not_value(starmark['data']['apr'], None , ref)
    assert_not_value(starmark['data']['max_payment_terms'], None , ref)

def test_loan_calculation_bag(listing, bag):

    # Define test ref
    ref = f"Listing Ref: {listing['bag']['referenceNumber']}"

    # Verify list of available interest types is returned correctly
    assert_value(bag['data']['interest_types'], ['fixed', 'variable'], ref)

    # Verify downpayment is returned correctly
    assert_not_value(bag['data']['downpayment'], None, ref)

    # Verify interest type is returned correctly
    assert_value(bag['data']['interest_type'], bag['input_type'], ref)

    # Check if input terms < allowed max terms
    if (bag['input_terms'] < bag['data']['max_payment_terms']):

        # Verify terms is returned correctly
        assert_value(bag['data']['payment_terms'], bag['input_terms'], ref)
    
    else:

        # If input term > max term, default to max term
        assert_value(bag['data']['payment_terms'], bag['data']['max_payment_terms'], ref)

    # Verify BMW Finans logo is returned correctly
    assert_value(bag['data']['logo'], '/image/0x0/financing-providers/bmw.png' , ref)

    # Verify numbers coming from BMW Finans are returned correctly
    assert_not_value(bag['data']['financed_amount'], None , ref)
    assert_not_value(bag['data']['downpayment_total'], None , ref)
    assert_not_value(bag['data']['downpayment_pct'], None , ref)
    assert_not_value(bag['data']['total_payable'], None , ref)
    assert_not_value(bag['data']['total_loan_cost'], None , ref)
    assert_not_value(bag['data']['monthly_payment'], None , ref)
    assert_not_value(bag['data']['interest_rate'], None , ref)
    assert_not_value(bag['data']['apr'], None , ref)
    assert_not_value(bag['data']['max_payment_terms'], None , ref)

def test_loan_calculation_terminalen(listing, terminalen):

    # Define test ref
    ref = f"Listing Ref: {listing['terminalen']['referenceNumber']}"

    # Only run the tests if Jyske is not returning error
    if not terminalen['data']['loan_error']:
        
        # Verify list of available interest types is returned correctly
        assert_value(terminalen['data']['interest_types'], ['fixed', 'variable'], ref)

        # Verify downpayment is returned correctly
        assert_not_value(terminalen['data']['downpayment'], None, ref)

        # Verify interest type is returned correctly
        assert_value(terminalen['data']['interest_type'], terminalen['input_type'], ref)

        # Check if input terms < allowed max terms
        if (terminalen['input_terms'] < terminalen['data']['max_payment_terms']):

            # Verify terms is returned correctly
            assert_value(terminalen['data']['payment_terms'], terminalen['input_terms'], ref)
        
        else:

            # If input term > max term, default to max term
            assert_value(terminalen['data']['payment_terms'], terminalen['data']['max_payment_terms'], ref)

        # Verify Jyske logo is returned correctly
        assert_value(terminalen['data']['logo'], '/image/0x0/financing-providers/ncg.png' , ref)

        # Verify numbers coming from Jyske are returned correctly
        assert_not_value(terminalen['data']['financed_amount'], None , ref)
        assert_not_value(terminalen['data']['downpayment_total'], None , ref)
        assert_not_value(terminalen['data']['downpayment_pct'], None , ref)
        assert_not_value(terminalen['data']['total_payable'], None , ref)
        assert_not_value(terminalen['data']['total_loan_cost'], None , ref)
        assert_not_value(terminalen['data']['monthly_payment'], None , ref)
        assert_not_value(terminalen['data']['interest_rate'], None , ref)
        assert_not_value(terminalen['data']['apr'], None , ref)
        assert_not_value(terminalen['data']['max_payment_terms'], None , ref)

    # Skip test if Jyske is returning error
    else:
        pytest.skip(f"Jyske might be failing, causing this api error: {terminalen['data']['loan_error']}. {ref}")

def test_loan_calculation_barchetti(listing, barchetti):

    # Define test ref
    ref = f"Listing Ref: {listing['barchetti']['id']}"

    # Verify downpayment is returned correctly
    assert_not_value(barchetti['data']['downpayment'], None, ref)

    # Verify interest type is returned correctly
    assert_value(barchetti['data']['interest_type'], 'PA', ref)

    # Verify max terms is returned correctly
    assert_not_value(barchetti['data']['max_payment_terms'], None, ref+ ". Calculation is not working as expected. This is likely caused by Santander api in their sandbox environment. To confirm, please check loan calculation in production.")

    # Check if input terms < allowed max terms
    if (barchetti['data']['max_payment_terms'] and barchetti['input_terms'] < barchetti['data']['max_payment_terms']):

        # Verify terms is returned correctly
        assert_value(barchetti['data']['payment_terms'], barchetti['input_terms'], ref)
    
    elif barchetti['data']['max_payment_terms'] and barchetti['input_terms'] > barchetti['data']['max_payment_terms']:

        # If input term > max term, default to max term
        assert_value(barchetti['data']['payment_terms'], barchetti['data']['max_payment_terms'], ref)

    # Verify Santander logo is returned correctly
    assert_value(barchetti['data']['logo'], '/image/0x0/financing-providers/santander-logo.png' , ref)

    # Verify numbers coming from Santander are returned correctly
    assert_not_value(barchetti['data']['financed_amount'], None , ref)
    assert_not_value(barchetti['data']['downpayment_pct'], None , ref)
    assert_not_value(barchetti['data']['total_payable'], None , ref)
    assert_not_value(barchetti['data']['total_loan_cost'], None , ref)
    assert_not_value(barchetti['data']['monthly_payment'], None , ref)
    assert_not_value(barchetti['data']['interest_rate'], None , ref)
    assert_not_value(barchetti['data']['apr'], None , ref)

def test_loan_calculation_aam_qatari(listing, aam_qatari):

    # Define test ref
    ref = f"Listing Ref: {listing['aam']['id']}"

    # Verify downpayment is returned correctly
    assert_not_value(aam_qatari['data']['downpayment'], None, ref)

    # Verify interest type is returned correctly
    assert_value(aam_qatari['data']['interest_type'], aam_qatari['input_type'], ref)

    # Check if input terms < allowed max terms
    if (aam_qatari['input_terms'] < aam_qatari['data']['max_payment_terms']):

        # Verify terms is returned correctly
        assert_value(aam_qatari['data']['payment_terms'], aam_qatari['input_terms'], ref)
    
    else:

        # If input term > max term, default to max term
        assert_value(aam_qatari['data']['payment_terms'], aam_qatari['data']['max_payment_terms'], ref)

    # Verify Santander logo is returned correctly
    assert_value(aam_qatari['data']['logo'], '/image/0x0/financing-providers/aam.png' , ref)

    # Verify numbers coming from Santander are returned correctly
    assert_not_value(aam_qatari['data']['financed_amount'], None , ref)
    assert_not_value(aam_qatari['data']['downpayment_pct'], None , ref)
    assert_not_value(aam_qatari['data']['total_payable'], None , ref)
    assert_not_value(aam_qatari['data']['total_loan_cost'], None , ref)
    assert_not_value(aam_qatari['data']['monthly_payment'], None , ref)
    assert_not_value(aam_qatari['data']['interest_rate'], None , ref)
    assert_not_value(aam_qatari['data']['apr'], None , ref)

def test_loan_calculation_aam_expat(listing, aam_expat):

    # Define test ref
    ref = f"Listing Ref: {listing['aam']['id']}"

    # Verify downpayment is returned correctly
    assert_not_value(aam_expat['data']['downpayment'], None, ref)

    # Verify interest type is returned correctly
    assert_value(aam_expat['data']['interest_type'], aam_expat['input_type'], ref)

    # Check if input terms < allowed max terms
    if (aam_expat['input_terms'] < aam_expat['data']['max_payment_terms']):

        # Verify terms is returned correctly
        assert_value(aam_expat['data']['payment_terms'], aam_expat['input_terms'], ref)
    
    else:

        # If input term > max term, default to max term
        assert_value(aam_expat['data']['payment_terms'], aam_expat['data']['max_payment_terms'], ref)

    # Verify Santander logo is returned correctly
    assert_value(aam_expat['data']['logo'], '/image/0x0/financing-providers/aam.png' , ref)

    # Verify numbers coming from Santander are returned correctly
    assert_not_value(aam_expat['data']['financed_amount'], None , ref)
    assert_not_value(aam_expat['data']['downpayment_pct'], None , ref)
    assert_not_value(aam_expat['data']['total_payable'], None , ref)
    assert_not_value(aam_expat['data']['total_loan_cost'], None , ref)
    assert_not_value(aam_expat['data']['monthly_payment'], None , ref)
    assert_not_value(aam_expat['data']['interest_rate'], None , ref)
    assert_not_value(aam_expat['data']['apr'], None , ref)