"""Functions that interact with the Postcode API."""

import requests as req
import os
import json

base_url = "https://api.postcodes.io/postcodes"
CACHE_FILE = "postcode_cache.json"


def load_cache() -> dict:
    """Loads the cache from a file and converts it from JSON to a dictionary."""
    if not os.path.exists(CACHE_FILE):
        return {}
    with open(CACHE_FILE, "r") as file:
        cache = json.load(file)
    return cache


def save_cache(cache: dict):
    """Saves the cache to a file as JSON"""
    with open(CACHE_FILE, "w") as file:
        json.dump(cache, file)


def validate_postcode(postcode: str) -> bool:
    """Checks to see if a given string is a real UK postcode"""
    base_url = "https://api.postcodes.io/postcodes"

    if not isinstance(postcode, str):
        raise TypeError("Function expects a string.")
    cache = load_cache()
    if postcode in cache and "valid" in cache[postcode]:
        return cache[postcode]["valid"]
    response = req.get(f"{base_url}/{postcode}/validate")
    if response.status_code == 200:
        is_postcode = response.json()
        if is_postcode["result"] == True:
            if postcode not in cache:
                cache[postcode] = {}
            cache[postcode]["valid"] = True
            save_cache(cache)
            return True
        else:
            if postcode not in cache:
                cache[postcode] = {}
            cache[postcode]["valid"] = False
            save_cache(cache)
            return False
    raise req.exceptions.HTTPError("Unable to access API.")


def get_postcode_for_location(lat: float, long: float) -> str:
    """Finds the postcode by a given longitude and lattitude"""

    base_url = "https://api.postcodes.io/postcodes"

    if not isinstance(lat, float) or not isinstance(long, float):
        raise TypeError("Function expects two floats.")
    response = req.get(f"{base_url}?lon={long}&lat={lat}")
    if response.status_code == 200:
        response = response.json()
        if response.get("result") != None:
            return response["result"][0]["postcode"]
        else:
            raise ValueError("No relevant postcode found.")
    raise req.exceptions.HTTPError("Unable to access API.")


def get_postcode_completions(postcode_start: str, limit=10) -> list[str]:
    """From the beginnings of a postcode the function will return a list of default
    10 items of post codes containing that string"""
    base_url = "https://api.postcodes.io/postcodes"
    if not isinstance(postcode_start, str):
        raise TypeError("Function expects a string.")
    cache = load_cache()
    if postcode_start in cache and "completions" in cache[postcode_start]:
        return cache[postcode_start]["completions"]
    response = req.get(
        f"{base_url}/{postcode_start}/autocomplete?limit={limit}")
    if response.status_code == 200:
        resp = response.json()
        completions = resp["result"]
        if postcode_start not in cache:
            cache[postcode_start] = {}
        cache[postcode_start]["completions"] = completions
        save_cache(cache)
        return completions
    raise req.exceptions.HTTPError("Unable to access API.")


def get_postcodes_details(postcodes: list[str]) -> dict:
    """ From a list of postcodes it the function will make a dictionary
    of the postcodes containing all of the street information 
    """
    all_details = {}
    base_url = "https://api.postcodes.io/postcodes"
    if not isinstance(postcodes, list):
        raise TypeError("Function expects a list of strings.")
    for postcode in postcodes:
        if not isinstance(postcode, str):
            raise TypeError("Function expects a list of strings.")
    all_details = {"result": postcodes}
    response = req.post(f"{base_url}", json=all_details)
    if response.status_code == 500:
        raise req.exceptions.HTTPError("Unable to access API.")
    postcode_details = response.json()['result']
    return postcode_details
