import pytest
from config.config_loader import config
from reqs import get_listing as test_listing
from reqs import loan_calculator as calc
from reqs import loan_calculator_multi as calc_multi
from reqs import auth as auth

# All of these fixtures are initialized once and shared by all tests inside current directory

@pytest.fixture(scope="package")
def refresh_auth():

    # Refresh global access token (to avoid token expiration)
    auth.login(config.SEEZPAD_EMAIL, config.OTP)

@pytest.fixture(scope="package")
def listing(setup_auth):

    seez = test_listing.get_listing(config.SEEZ_TARGETSITE_ID, "retail")
    starmark = test_listing.get_listing(config.STARMARK_TARGETSITE_ID, "retail")
    bag = test_listing.get_listing(config.BAG_TARGETSITE_ID, "retail")
    terminalen = test_listing.get_listing(config.TERMINALEN_TARGETSITE_ID, "retail")
    barchetti = test_listing.get_listing(config.BARCHETTI_TARGETSITE_ID, "retail", "barchetti")
    aam = test_listing.get_listing(config.AAM_TARGETSITE_ID, "retail")

    # Get retail listing ID
    return {
        'seez': seez,
        'starmark': starmark,
        'bag': bag,
        'terminalen': terminalen,
        'barchetti': barchetti,
        'aam': aam,
    }

@pytest.fixture(scope="package")
def starmark(listing):

    # Get loan calculation from santander, for Starmark listing
    data = calc.loan_calculator(10000, 12, 'variable', listing['starmark']['id'])

    return {
        'data': data,
        'input_downpayment': 10000,
        'input_terms': 12,
        'input_type': 'variable'
        }

@pytest.fixture(scope="package")
def bag(listing):

    # Get loan calculation from BMW Finans
    data = calc.loan_calculator(20000, 36, 'fixed', listing['bag']['id'])

    return {
        'data': data,
        'input_downpayment': 20000,
        'input_terms': 36,
        'input_type': 'fixed'
        }

@pytest.fixture(scope="package")
def terminalen(listing):

    # Get loan calculation from Jyske
    data = calc.loan_calculator(30000, 96, 'fixed', listing['terminalen']['id'])

    return {
        'data': data,
        'input_downpayment': 30000,
        'input_terms': 96,
        'input_type': 'fixed'
        }

@pytest.fixture(scope="package")
def barchetti(listing):

    # Get loan calculation from Santander, for Barchetti listing
    data = calc_multi.loan_calculators(5000, 84, 'fixed', listing['barchetti']['id'], 'qatari')

    return {
        'data': data,
        'input_downpayment': 5000,
        'input_terms': 84,
        'input_type': 'fixed',
        'input_customer_type': 'qatari'
        }

@pytest.fixture(scope="package")
def aam_qatari(listing):

    # Get loan calculation from Santander, for AAM listing
    data = calc_multi.loan_calculators(5000, 48, 'fixed', listing['aam']['id'], 'qatari')

    return {
        'data': data,
        'input_downpayment': 5000,
        'input_terms': 48,
        'input_type': 'fixed',
        'input_customer_type': 'qatari'
        }

@pytest.fixture(scope="package")
def aam_expat(listing):

    # Get loan calculation from Santander, for AAM listing
    data = calc_multi.loan_calculators(5000, 36, 'fixed', listing['aam']['id'], 'expat')

    return {
        'data': data,
        'input_downpayment': 5000,
        'input_terms': 36,
        'input_type': 'fixed',
        'input_customer_type': 'expat'
        }