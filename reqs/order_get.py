import requests
from requests.structures import CaseInsensitiveDict
from config.config_loader import config
from reqs import auth as auth

# Default Headers for all of the requests
default_headers = CaseInsensitiveDict()
default_headers["Content-Type"] = "application/json"

def get_order(keyword, states=None):

    # Payload to create order
    payload = """
    query getOrders($payload: OrderFilters) { orders(page: 1 perPage: 1 filters: $payload search: "%s") { nodes { 
        id
        customer { id name phone email }
        customerInfo { state insurance nationalID address { street city postalCode country data province } }
        createdOn
        dealerSalesRep { id email name language}
        tradeIn { id licensePlate state }
        listing { 
            id 
            status 
            statusReason 
            seezpadReservedBy { id email }
            reservedUntil
            published
            bodyType { name }
            referenceNumber 
            dealership { id name } 
            targetSite { id name } 
            brand { name } 
            model { name } 
            locatedAt { 
                bank { account name registration } 
                } 
            showroom { 
                name bank { account name registration } 
                } 
            year
            state
            vehicleId
            retailPrice { value }
            fuelType { name }
            promotions { discount }
            hp
            reservation { 
                id
                isActive 
                startDate
                endDate
                sourceType
                sourceId
            }
            reservations { 
                id
                isActive 
                startDate
                endDate
                sourceType
                sourceId
            }
        }
        payment { state type financing { downPayment state } bankTransfer { state pricing { tradeInAmount } } }
        state
        delivery { type preferredDate deliveryDate { startTime } address { street postalCode state city} }
        externalPayments { status }
        } } }
    """ % (keyword)

    # Search variables
    variables = {
        "payload": {"states": states}
    }

    # Copy default headers, then embed the access token
    headers = default_headers.copy()
    headers["Authorization"] = f"Bearer {auth.access_token}"

    try:

        # Send the request
        response = requests.post(
            f"{config.API_URL}/api", headers=headers,
            json={'query': payload, 'variables': variables}
        )

        # Raise exception if any
        response.raise_for_status()

        # Get order data from response
        response_body = response.json()
        order_data = response_body['data']['orders']['nodes']

        # Return order data if there is any
        return order_data[0] if order_data else None

    except requests.HTTPError:

        raise Exception(
            f"HTTP Error {response.status_code}:\n"
            f"Response: {response.text}\n"
            f"Request: {response.request.body}"
        )