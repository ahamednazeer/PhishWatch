from typing import Any
import streamlit as st
import requests
import os

st.set_page_config(
    page_title="PhishWatch",
    page_icon="P",
    layout="centered",
    initial_sidebar_state="auto",
)

st.title("PhishWatch")

URL: str = st.text_input(
    label="Enter URL",
    help="Enter the URL to check for phishing",
    placeholder="https://www.google.com",
)

# Use environment variable for API URL, fallback to localhost for development
API_URL = os.getenv("API_URL", "http://localhost:8000/api/check")

if st.button("Submit"):
    if URL:  # Check if URL is not empty
        try:
            with st.spinner("Analyzing URL..."):
                response = requests.post(API_URL, json={"url": URL})
                response.raise_for_status()  # Raise an exception for bad status codes
                res: dict[Any, Any] = response.json()
            
            # Store the response in session state so it persists
            st.session_state.api_response = res
            
            intensity_to_score: dict[str, int] = {
                "high": 3,
                "medium": 2,
                "low": 1,
            }
            
            reasons = res.get("reasons", [])
            score: int = sum(intensity_to_score.get(reason.get("intensity", "low"), 1) for reason in reasons)
            
            st.success("Analysis complete!")
            st.markdown(f"**URL:** {res.get('url', URL)}")
            st.markdown(f"**Phishing Score:** {score}")
            st.markdown(f"**Is Phishing:** {'Yes' if res.get('isPhishing', False) else 'No'}")
            
        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to the API. Please make sure the FastAPI server is running on http://localhost:8000")
        except requests.exceptions.RequestException as e:
            st.error(f"API request failed: {e}")
        except Exception as e:
            st.error(f"Error processing response: {e}")
            st.write("Raw response:", response.text if 'response' in locals() else "No response")
    else:
        st.warning("Please enter a URL")

# Show checkboxes and results if we have a response
if hasattr(st.session_state, 'api_response') and st.session_state.api_response:
    res = st.session_state.api_response
    
    st.markdown("---")
    st.markdown("### Detailed Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        show_response = st.checkbox(label="Show Raw Response", key="show_response")
    
    with col2:
        show_reasons = st.checkbox("Show Detailed Reasons", key="show_reasons")
    
    if show_response:
        st.markdown("#### Raw API Response:")
        st.json(res)

    if show_reasons:
        reasons = res.get("reasons", [])
        if reasons:
            st.markdown("#### Detected Security Issues:")
            for i, reason in enumerate(reasons, 1):
                reason_text = reason.get("reason", "Unknown reason")
                intensity = reason.get("intensity", "low")
                
                if intensity == "high":
                    st.error(f"**{i}.** **HIGH RISK:** {reason_text}")
                elif intensity == "medium":
                    st.warning(f"**{i}.** **MEDIUM RISK:** {reason_text}")
                else:
                    st.info(f"**{i}.** **LOW RISK:** {reason_text}")
        else:
            st.success("No phishing indicators detected! This URL appears to be safe.")
    
    # Add a clear button
    if st.button("Clear Results"):
        if 'api_response' in st.session_state:
            del st.session_state.api_response
        st.rerun()
