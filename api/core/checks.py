import socket
import ssl
from datetime import datetime
from urllib.parse import urlparse

import requests
import whois  # type: ignore

from core.utils import get_domain, resolve_url


def uses_https(url: str) -> bool:
    """Check if the URL is using HTTPS."""

    return str(url).startswith("https://")


def is_blacklisted(domain: str) -> bool:
    """
    is_blacklisted checks if the domain is blacklisted.

    Parameters
    ----------
    domain : str
        The domain to check.

    Returns
    -------
    bool
        True if the domain is blacklisted, False otherwise.

    Reference
    ---------
    https://github.com/Siddhesh-Agarwal/IP-DB/
    """

    # TODO: Check if the domain is blacklisted
    return False


def is_using_free_hosting(domain: str) -> bool:
    # TODO: Check if the domain is using a free hosting service
    return False


def is_registered_recently(domain: str, debug: bool = False) -> bool:
    """
    is_register_in_past_year checks if the domain is registered in the past year.

    Parameters
    ----------
    domain : str
        The domain to check.
    debug : bool, optional
        Whether to print debug information, by default False

    Returns
    -------
    bool
        True if the domain is registered in the past year, False otherwise.
    """
    try:
        from datetime import datetime, timedelta
        
        domain_ = whois.whois(domain)  # type: ignore
        if domain_.creation_date is None:  # type: ignore
            return False  # If we can't determine creation date, don't flag as suspicious
        
        # Handle both single date and list of dates
        creation_date = domain_.creation_date
        if isinstance(creation_date, list):
            creation_date = creation_date[0]
        
        # Check if domain was registered within the last year
        one_year_ago = datetime.now() - timedelta(days=365)
        return creation_date > one_year_ago
    except Exception as e:
        if debug:
            print("Failed to get whois record for domain: " + domain)
            print(e)
        return False  # Don't flag as suspicious if we can't check


def has_valid_dns_record(domain: str, debug: bool = False) -> bool:
    """
    has_valid_dns_record checks if the domain has a valid DNS record.

    Parameters
    ----------
    domain : str
        The domain to check.
    debug : bool, optional
        Whether to print the debug information, by default False

    Returns
    -------
    bool
        True if the domain has a valid DNS record, False otherwise.
    """

    try:
        socket.gethostbyname(domain)
        return True
    except Exception as e:
        if debug:
            print(e)
        return False


def is_not_forwarding(url: str) -> bool:
    """
    is_not_forwarding checks if the domain is NOT using a URL shortening service.

    Parameters
    ----------
    url : str
        The URL to check.

    Returns
    -------
    bool
        True if the domain is NOT using a URL shortening service, False otherwise.
    """
    try:
        _, longurl = resolve_url(url)
        if longurl is None:
            return True  # If we can't resolve, assume it's not forwarding
        
        original_domain = get_domain(url)
        resolved_domain = get_domain(longurl)
        
        # If domains are exactly the same, it's not forwarding
        if original_domain == resolved_domain:
            return True
        
        # Check for legitimate www subdomain redirects
        # www.example.com -> example.com is legitimate
        if original_domain.startswith('www.') and original_domain[4:] == resolved_domain:
            return True
        
        # example.com -> www.example.com is also legitimate
        if resolved_domain.startswith('www.') and resolved_domain[4:] == original_domain:
            return True
        
        # Check if they're subdomains of the same root domain
        def get_root_domain(domain):
            parts = domain.split('.')
            if len(parts) >= 2:
                return '.'.join(parts[-2:])
            return domain
        
        original_root = get_root_domain(original_domain)
        resolved_root = get_root_domain(resolved_domain)
        
        # If they have the same root domain, it's likely legitimate
        if original_root == resolved_root:
            return True
        
        # Otherwise, it might be forwarding/shortening
        return False
    except:
        return True  # If there's an error, assume it's not forwarding


def has_valid_ssl_certs(url: str) -> bool:
    """
    has_valid_ssl_certs checks if the domain has valid SSL certificates.

    Parameters
    ----------
    url : str
        The URL to check.

    Returns
    -------
    bool
        True if the domain has valid SSL certificates, False otherwise.

    References
    ----------
    """
    try:
        # Only check SSL for HTTPS URLs
        if not url.startswith('https://'):
            return True  # Don't flag HTTP sites as having invalid SSL
        
        response = requests.get(url, verify=True, timeout=10)
        return response.status_code < 400  # Accept any successful response
    except requests.exceptions.SSLError:
        return False  # SSL certificate is invalid
    except:
        return True  # Don't flag as suspicious for other network issues


def has_favicon(domain: str) -> bool:
    """
    has_favicon checks if the domain has a favicon.

    Parameters
    ----------
    domain : str
        The domain to check.

    Returns
    -------
    bool
        True if the domain has a favicon, False otherwise.
    """

    try:
        r: requests.Response = requests.get(
            f"https://{domain}/favicon.ico", verify=True, timeout=10
        )
        return r.status_code == 200
    except:
        # Missing favicon is not a strong indicator of phishing
        # Many legitimate sites don't have favicons
        return True


# Enhanced functions that return detailed information
def get_ssl_certificate_details(url: str) -> dict:
    """Get detailed SSL certificate information"""
    try:
        if not url.startswith('https://'):
            return {"has_ssl": False, "reason": "HTTP protocol - no SSL certificate"}
        
        parsed_url = urlparse(url)
        hostname = parsed_url.hostname
        port = parsed_url.port or 443
        
        # Get SSL certificate
        context = ssl.create_default_context()
        with socket.create_connection((hostname, port), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                
                # Extract certificate details
                subject = dict(x[0] for x in cert['subject'])
                issuer = dict(x[0] for x in cert['issuer'])
                
                # Check expiration
                not_after = datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
                days_until_expiry = (not_after - datetime.now()).days
                
                return {
                    "has_ssl": True,
                    "certificate_name": subject.get('commonName', 'Unknown'),
                    "issuer": issuer.get('organizationName', issuer.get('commonName', 'Unknown')),
                    "expires_on": cert['notAfter'],
                    "days_until_expiry": days_until_expiry,
                    "serial_number": cert.get('serialNumber', 'Unknown'),
                    "version": cert.get('version', 'Unknown'),
                    "is_valid": days_until_expiry > 0
                }
    except Exception as e:
        return {"has_ssl": False, "reason": f"SSL check failed: {str(e)}"}


def get_whois_details(domain: str) -> dict:
    """Get detailed WHOIS information"""
    try:
        # Try to get root domain for WHOIS lookup
        root_domain = domain
        if domain.startswith('www.'):
            root_domain = domain[4:]
        
        domain_info = whois.whois(root_domain)
        
        # Handle creation date
        creation_date = domain_info.creation_date
        if isinstance(creation_date, list):
            creation_date = creation_date[0]
        
        # Handle expiration date
        expiration_date = domain_info.expiration_date
        if isinstance(expiration_date, list):
            expiration_date = expiration_date[0]
        
        # Calculate domain age
        domain_age_days = 0
        if creation_date:
            domain_age_days = (datetime.now() - creation_date).days
        
        return {
            "domain": root_domain,
            "original_domain": domain,
            "registrar": domain_info.registrar or "Unknown",
            "creation_date": creation_date.strftime('%Y-%m-%d') if creation_date else "Unknown",
            "expiration_date": expiration_date.strftime('%Y-%m-%d') if expiration_date else "Unknown",
            "domain_age_days": domain_age_days,
            "domain_age_years": round(domain_age_days / 365.25, 1),
            "name_servers": domain_info.name_servers or [],
            "registrant_org": domain_info.org or "Unknown",
            "registrant_country": domain_info.country or "Unknown",
            "status": domain_info.status or []
        }
    except Exception as e:
        return {"error": f"WHOIS lookup failed: {str(e)}"}


def get_dns_details(domain: str) -> dict:
    """Get detailed DNS information"""
    try:
        import dns.resolver
        
        details = {"domain": domain, "records": {}}
        
        # Get A records
        try:
            a_records = dns.resolver.resolve(domain, 'A')
            details["records"]["A"] = [str(record) for record in a_records]
        except:
            details["records"]["A"] = []
        
        # Get AAAA records (IPv6)
        try:
            aaaa_records = dns.resolver.resolve(domain, 'AAAA')
            details["records"]["AAAA"] = [str(record) for record in aaaa_records]
        except:
            details["records"]["AAAA"] = []
        
        # Get MX records
        try:
            mx_records = dns.resolver.resolve(domain, 'MX')
            details["records"]["MX"] = [f"{record.preference} {record.exchange}" for record in mx_records]
        except:
            details["records"]["MX"] = []
        
        # Get NS records
        try:
            ns_records = dns.resolver.resolve(domain, 'NS')
            details["records"]["NS"] = [str(record) for record in ns_records]
        except:
            details["records"]["NS"] = []
        
        # Get TXT records
        try:
            txt_records = dns.resolver.resolve(domain, 'TXT')
            details["records"]["TXT"] = [str(record) for record in txt_records]
        except:
            details["records"]["TXT"] = []
        
        details["has_valid_dns"] = len(details["records"]["A"]) > 0 or len(details["records"]["AAAA"]) > 0
        
        return details
    except ImportError:
        # Fallback to basic socket resolution if dnspython is not available
        try:
            ip = socket.gethostbyname(domain)
            return {
                "domain": domain,
                "records": {"A": [ip]},
                "has_valid_dns": True,
                "note": "Basic DNS resolution (install dnspython for detailed records)"
            }
        except Exception as e:
            return {"domain": domain, "has_valid_dns": False, "error": str(e)}
    except Exception as e:
        return {"domain": domain, "has_valid_dns": False, "error": str(e)}


def get_http_headers(url: str) -> dict:
    """Get HTTP security headers information"""
    try:
        response = requests.get(url, timeout=10, allow_redirects=True)
        headers = response.headers
        
        security_headers = {
            "status_code": response.status_code,
            "final_url": response.url,
            "server": headers.get('Server', 'Unknown'),
            "content_type": headers.get('Content-Type', 'Unknown'),
            "security_headers": {
                "strict_transport_security": headers.get('Strict-Transport-Security'),
                "content_security_policy": headers.get('Content-Security-Policy'),
                "x_frame_options": headers.get('X-Frame-Options'),
                "x_content_type_options": headers.get('X-Content-Type-Options'),
                "x_xss_protection": headers.get('X-XSS-Protection'),
                "referrer_policy": headers.get('Referrer-Policy')
            }
        }
        
        # Count security headers present
        security_count = sum(1 for v in security_headers["security_headers"].values() if v is not None)
        security_headers["security_score"] = security_count
        
        return security_headers
    except Exception as e:
        return {"error": f"HTTP headers check failed: {str(e)}"}
