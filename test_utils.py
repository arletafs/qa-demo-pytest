import pytest
import pytest_check as check
import re
from bs4 import BeautifulSoup
'''
# To be updated
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
import pytest
import numpy as np
import scipy
from sentence_transformers import SentenceTransformer
print(np.__version__)
'''

# Function to extract texts and urls in email html content
def extract_text(html_content):
    soup = BeautifulSoup(html_content, 'lxml')
    urls = []

    # Extract URLs from 'href' and 'src' attributes
    for tag in soup.find_all(['a', 'img'], href=True) + soup.find_all('img', src=True):
        url_attr = 'href' if tag.name == 'a' else 'src'
        if tag.get(url_attr):
            urls.append(tag[url_attr])

    # Extract text
    text = soup.get_text(separator=' ', strip=True).replace('\xa0', ' ')

    # Additional processing to remove excess internal spaces and newlines
    cleaned_text = re.sub(r'\s+', ' ', text)

    # Return content tuple
    return cleaned_text, urls 

# Function to extract css in email html content
def extract_css(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    styles = soup.find_all('style')
    css_content = ' '.join(style.get_text() for style in styles)
    return css_content

# Custom soft-assertion message to verify that content includes a text or URL (including partial URLs)
def assert_text(text, content, test_ref):
    text_string = str(text)
    extracted_text = content[0]  # Extract the text part of the content
    extracted_urls = content[1]  # Extract the URLs part of the content

    #print(text_string)
    #print(extracted_text)

    # Check if the text is in the extracted text
    text_in_extracted_text = text_string in extracted_text

    # Check if the text (partial URL) is a substring of any URL in the list of URLs
    text_in_extracted_urls = any(text_string in url for url in extracted_urls)

    assert_result = text_in_extracted_text or text_in_extracted_urls

    check.is_true(assert_result, f"This text or URL cannot be found in email content: '{text}'. {test_ref}. Email content: {content}")

# Custom soft-assertion message to verify that content does not include a text or URL (including partial URLs)
def assert_not_text(text, content, test_ref):
    text_string = str(text)
    extracted_text = content[0]  # Extract the text part of the content
    extracted_urls = content[1]  # Extract the URLs part of the content

    # Check if the text is not in the extracted text
    text_not_in_extracted_text = text_string not in extracted_text

    # Check if the text (partial URL) is not a substring of any URL in the list of URLs
    text_not_in_extracted_urls = all(text_string not in url for url in extracted_urls)

    assert_result = text_not_in_extracted_text and text_not_in_extracted_urls

    check.is_true(assert_result, f"This text or URL should NOT be found in email content: '{text}'. {test_ref}. Email content: {content}")

# Custom soft-assertion message to verify that content includes CSS
def assert_css(expected_css, extracted_css, test_ref):
    expected_css_normalized = ' '.join(expected_css.split()).lower()
    extracted_css_normalized = ' '.join(extracted_css.split()).lower()

    assert_result = expected_css_normalized in extracted_css_normalized
    check.is_true(assert_result, f"Expected CSS not found in email content. {test_ref}")

# Custom soft-assertion message to verify email sender
def assert_sender(actual, expected, test_ref):
    check.is_true(actual == expected, f"Sender is incorrect. Actual: {actual}. Expected: {expected}. {test_ref}")

# Custom soft-assertion message to verify email recipient
def assert_recipient(actual, expected, test_ref):
    check.is_true(actual == expected, f"Recipient is incorrect. Actual: {actual}. Expected: {expected}. {test_ref}")

# Custom soft-assertion message to verify email subject
def assert_subject(actual, expected, test_ref):
    # Remove \n and \u00A0
    actual_cleaned = re.sub(r'\s+', ' ', actual.replace('\u00A0', ' ')).strip()

    check.is_true(actual_cleaned == expected, f"Subject is incorrect. Actual: {actual_cleaned}. Expected: {expected}. {test_ref}")

# Function to skip test
def skip_test(ref):
    pytest.skip(f"Skipped test because email is not found for test ref: {ref}")

# Custom soft-assertion message to verify value equals something
def assert_value(actual, expected, test_ref):
    check.is_true(actual == expected, f"Value is incorrect. Actual: {actual}. Expected: {expected}. {test_ref}")

# Custom soft-assertion message to verify value does not equal something
def assert_not_value(actual, text, test_ref):
    check.is_true(actual != text, f"Value is incorrect. Actual: {actual}. Expected: Should not be {text}. {test_ref}")

def assert_contain(expected_list, actual_list, ref=None, use_llm=False):

    # If expected_list is a single item, wrap it in a list
    if not isinstance(expected_list, list):
        expected_list = [expected_list]
    
    # If actual_list is a single item, wrap it in a list
    if not isinstance(actual_list, list):
        actual_list = [actual_list]

    # Check if any expected value is a substring of any item in the actual list
    assert_result = any(
        any(expected in item for item in actual_list) for expected in expected_list
    )

    # Define test ref if not provided
    if ref is None:
        ref = f"Expected response to contain: '{expected_list}'"

    # Assert that the result is true
    result = check.is_true(assert_result, ref)

    '''
    # If the basic check fails, perform a more nuanced LLM-based verification
    if not result and use_llm:

        # Load LLM model for similarity checks
        similarity_model = SentenceTransformer('all-MiniLM-L6-v2')

        # Generate embeddings for expected and actual lists
        expected_text = " ".join(expected_list)
        actual_text = " ".join(actual_list)
        embeddings1 = similarity_model.encode(expected_text, convert_to_tensor=True)
        embeddings2 = similarity_model.encode(actual_text, convert_to_tensor=True)

        # Calculate similarity between the two embeddings
        similarity = util.pytorch_cos_sim(embeddings1, embeddings2).item()

        # Verify that bot responds with semantically similar data as returned in backend
        assert similarity >= 0.8, f"{ref}. Test is failed using both basic and LLM verifications."
    '''
# Custom soft-assertion message to verify actual value does not contain something
def assert_not_contain(expected, actual):

    # Check if actual value does not contain something
    assert_result = expected not in actual

    check.is_true(assert_result, f"Expected response to not contain: {expected}")

# Function to safely retrieve nested fields, preventing error when receiving null values
def safe_get(dictionary, *keys, default=None):
    for key in keys:
        if dictionary is None:
            return default
        if isinstance(dictionary, list):
            try:
                dictionary = dictionary[key]
            except (IndexError, TypeError):
                return default
        elif isinstance(dictionary, dict):
            dictionary = dictionary.get(key)
        else:
            return default
        if dictionary is None:
            return default
    return dictionary