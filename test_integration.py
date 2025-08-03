#!/usr/bin/env python3
"""
Test script to verify the PhishWatch API and UI integration
"""

import requests
import json

def test_api():
    """Test the API endpoint directly"""
    print("Testing API endpoint...")
    
    api_url = "http://localhost:8000/api/check"
    test_urls = [
        "https://www.google.com",
        "https://www.example.com",
        "https://web.whatsapp.com"
    ]
    
    for url in test_urls:
        try:
            print(f"\nTesting URL: {url}")
            response = requests.post(api_url, json={"url": url})
            
            if response.status_code == 200:
                data = response.json()
                print(f"Status: {response.status_code}")
                print(f"Is Phishing: {data.get('isPhishing', 'Unknown')}")
                print(f"Reasons count: {len(data.get('reasons', []))}")
                
                # Show first reason as example
                reasons = data.get('reasons', [])
                if reasons:
                    first_reason = reasons[0]
                    print(f"First reason: {first_reason.get('reason', 'N/A')} ({first_reason.get('intensity', 'N/A')})")
            else:
                print(f"Status: {response.status_code}")
                print(f"Response: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("Cannot connect to API. Make sure FastAPI server is running on http://localhost:8000")
            break
        except Exception as e:
            print(f"Error: {e}")

def test_response_format():
    """Test that the API response format matches what the UI expects"""
    print("\nTesting response format compatibility...")
    
    try:
        response = requests.post("http://localhost:8000/api/check", json={"url": "https://www.example.com"})
        if response.status_code == 200:
            data = response.json()
            
            # Check required fields
            required_fields = ['url', 'isPhishing', 'reasons']
            missing_fields = [field for field in required_fields if field not in data]
            
            if not missing_fields:
                print("All required fields present")
                
                # Check reasons format
                reasons = data.get('reasons', [])
                if reasons and isinstance(reasons, list):
                    first_reason = reasons[0]
                    if 'reason' in first_reason and 'intensity' in first_reason:
                        print("Reasons format is correct")
                        print(f"Sample reason: {first_reason}")
                    else:
                        print("Reason objects missing required fields")
                else:
                    print("No reasons in response or wrong format")
            else:
                print(f"Missing required fields: {missing_fields}")
        else:
            print(f"API returned status {response.status_code}")
            
    except Exception as e:
        print(f"Error testing response format: {e}")

if __name__ == "__main__":
    print("PhishWatch Integration Test")
    print("=" * 40)
    
    test_api()
    test_response_format()
    
    print("\n" + "=" * 40)
    print("Test completed!")
    print("\nTo test the UI:")
    print("1. Make sure FastAPI server is running: cd api && poetry run uvicorn main:app --reload")
    print("2. Run Streamlit app: streamlit run st_app.py")
    print("3. Enter a URL and click Submit")
    print("4. Check the 'Show Response' and 'Show Reasons' checkboxes")