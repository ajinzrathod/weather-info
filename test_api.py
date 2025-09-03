#!/usr/bin/env python3
"""
Test script for Weather API
"""
import requests
import json

def test_weather_api():
    base_url = "http://127.0.0.1:8000"
    
    # Test parameters
    params = {
        'pincode': '411014',
        'date': '2020-10-15'
    }
    
    print("Testing Weather API...")
    print(f"URL: {base_url}/api/weather/")
    print(f"Parameters: {params}")
    print("-" * 50)
    
    try:
        response = requests.get(f"{base_url}/api/weather/", params=params)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response:")
        print(json.dumps(response.json(), indent=2))
        
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the server. Make sure Django server is running.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_weather_api()
