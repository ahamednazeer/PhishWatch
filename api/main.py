import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import AnyUrl, BaseModel

from core import (
    add_data,
    get_domain,
    has_favicon,
    has_valid_dns_record,
    has_valid_ssl_certs,
    is_blacklisted,
    is_not_forwarding,
    is_registered_recently,
    is_using_free_hosting,
    uses_https,
)
from core.checks import (
    get_ssl_certificate_details,
    get_whois_details,
    get_dns_details,
    get_http_headers,
)
from models.Response import CheckListDict, Response, CheckDetails, DetailedInfo


class URLRequest(BaseModel):
    url: AnyUrl

load_dotenv()

DEBUG: bool = True
DB_PATH: str = os.environ.get("DB_PATH", "phishwatch.db")

app = FastAPI(
    title="PhishWatch",
    debug=DEBUG,
    docs_url="/",
    description="PhishWatch is a tool to help you identify phishing sites.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/check")
async def check(request: URLRequest) -> Response:
    url = str(request.url)
    domain: str = get_domain(url)
    isPhishing: bool = False
    reasons: list[CheckListDict] = []

    # Check if the URL is not using HTTPS
    https_check = uses_https(url)
    if not https_check:
        isPhishing = True
        reasons.append(
            {
                "reason": "Not using HTTPS - Site uses insecure HTTP protocol",
                "intensity": "high",
            }
        )
    else:
        reasons.append(
            {
                "reason": "Using HTTPS - Site uses secure protocol",
                "intensity": "low",
            }
        )

    # Check if the URL is blacklisted
    blacklist_check = is_blacklisted(domain)
    if blacklist_check:
        isPhishing = True
        reasons.append(
            {
                "reason": "Blacklisted site - Domain found in security blacklists",
                "intensity": "high",
            }
        )
    else:
        reasons.append(
            {
                "reason": "Not blacklisted - Domain not found in known threat lists",
                "intensity": "low",
            }
        )

    # Check if the URL is using a free hosting service
    free_hosting_check = is_using_free_hosting(domain)
    if free_hosting_check:
        isPhishing = True
        reasons.append(
            {
                "reason": "Using free hosting service - Often used by malicious actors",
                "intensity": "medium",
            }
        )
    else:
        reasons.append(
            {
                "reason": "Not using free hosting - Domain uses legitimate hosting",
                "intensity": "low",
            }
        )

    # Check if the URL is registered for less than 1 year
    recent_registration_check = is_registered_recently(domain)
    if recent_registration_check:
        isPhishing = True
        reasons.append(
            {
                "reason": "Recently registered domain - Registered within the past year",
                "intensity": "medium",
            }
        )
    else:
        reasons.append(
            {
                "reason": "Established domain - Registered more than a year ago",
                "intensity": "low",
            }
        )

    # Check if the domain has a valid DNS record
    dns_check = has_valid_dns_record(domain)
    if not dns_check:
        isPhishing = True
        reasons.append(
            {
                "reason": "Invalid DNS record - Domain cannot be resolved properly",
                "intensity": "low",
            }
        )
    else:
        reasons.append(
            {
                "reason": "Valid DNS record - Domain resolves correctly",
                "intensity": "low",
            }
        )

    # Check if the domain is using a URL shortening service
    # Check if the domain is using a website forwarding service
    forwarding_check = is_not_forwarding(url)
    if not forwarding_check:
        isPhishing = True
        reasons.append(
            {
                "reason": "Using forwarding/URL shortening service - May hide true destination",
                "intensity": "medium",
            }
        )
    else:
        reasons.append(
            {
                "reason": "Direct URL - Not using forwarding or shortening services",
                "intensity": "low",
            }
        )

    # Check if the domain is having valid SSL certificate
    # check if the domain is using a missing HTTP Secure Headers
    # checks if the url returns a 404 response code or not
    ssl_check = has_valid_ssl_certs(url)
    if not ssl_check:
        isPhishing = True
        reasons.append(
            {
                "reason": "Invalid SSL certificate - Security certificate issues detected",
                "intensity": "high",
            }
        )
    else:
        if https_check:  # Only mention SSL if using HTTPS
            reasons.append(
                {
                    "reason": "Valid SSL certificate - Secure connection verified",
                    "intensity": "low",
                }
            )

    # Check is the domain has a favicon or not
    favicon_check = has_favicon(domain)
    if not favicon_check:
        isPhishing = True
        reasons.append(
            {
                "reason": "Missing favicon - Site lacks standard website icon",
                "intensity": "low",
            }
        )
    else:
        reasons.append(
            {
                "reason": "Has favicon - Site includes standard website icon",
                "intensity": "low",
            }
        )

    # Calculate risk score based on intensity and number of issues
    risk_score = 0
    checks_performed = 8  # Total number of checks
    
    # Define positive indicators (these don't contribute to risk score)
    positive_indicators = [
        "Using HTTPS", "Not blacklisted", "Not using free hosting", 
        "Established domain", "Valid DNS record", "Direct URL", 
        "Valid SSL certificate", "Has favicon"
    ]
    
    for reason in reasons:
        # Only count negative findings (those not in positive indicators)
        is_positive = any(indicator in reason["reason"] for indicator in positive_indicators)
        if not is_positive:
            if reason["intensity"] == "high":
                risk_score += 25
            elif reason["intensity"] == "medium":
                risk_score += 15
            elif reason["intensity"] == "low":
                risk_score += 5
    
    # Cap risk score at 100
    risk_score = min(risk_score, 100)
    
    # Create detailed security information
    security_details = CheckDetails(
        https_enabled=https_check,
        is_blacklisted=blacklist_check,
        uses_free_hosting=free_hosting_check,
        recently_registered=recent_registration_check,
        valid_dns=dns_check,
        direct_url=forwarding_check,
        valid_ssl=ssl_check,
        has_favicon=favicon_check
    )

    # Collect detailed technical information
    print(f"Collecting detailed information for {url}...")
    
    # Get SSL certificate details
    ssl_details = get_ssl_certificate_details(url)
    
    # Get WHOIS information
    whois_details = get_whois_details(domain)
    
    # Get DNS records
    dns_details = get_dns_details(domain)
    
    # Get HTTP headers
    http_details = get_http_headers(url)
    
    # Create detailed info object
    detailed_info = DetailedInfo(
        ssl_certificate=ssl_details,
        whois_info=whois_details,
        dns_records=dns_details,
        http_headers=http_details
    )

    # Update reasons with more detailed information where available
    enhanced_reasons = []
    for reason in reasons:
        enhanced_reason = reason.copy()
        
        # Enhance SSL certificate reason
        if "SSL certificate" in reason["reason"] and ssl_details.get("has_ssl"):
            if ssl_details.get("certificate_name"):
                enhanced_reason["reason"] = f"Valid SSL certificate - {ssl_details['certificate_name']} (issued by {ssl_details.get('issuer', 'Unknown')})"
        
        # Enhance domain age reason
        elif "Established domain" in reason["reason"] and whois_details.get("domain_age_years"):
            enhanced_reason["reason"] = f"Established domain - Registered {whois_details['domain_age_years']} years ago ({whois_details.get('creation_date', 'Unknown')})"
        
        # Enhance DNS reason
        elif "Valid DNS record" in reason["reason"] and dns_details.get("records", {}).get("A"):
            ip_addresses = ", ".join(dns_details["records"]["A"][:2])  # Show first 2 IPs
            enhanced_reason["reason"] = f"Valid DNS record - Resolves to {ip_addresses}"
        
        # Enhance HTTPS reason with server info
        elif "Using HTTPS" in reason["reason"] and http_details.get("server"):
            enhanced_reason["reason"] = f"Using HTTPS - Secure protocol (Server: {http_details['server']})"
        
        enhanced_reasons.append(enhanced_reason)

    data = Response(
        url=request.url, 
        isPhishing=isPhishing, 
        reasons=enhanced_reasons,
        risk_score=risk_score,
        checks_performed=checks_performed,
        security_details=security_details,
        detailed_info=detailed_info
    )
    add_data(data, DB_PATH)
    return data
