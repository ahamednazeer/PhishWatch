#!/usr/bin/env python3
"""
Test script to demonstrate the enhanced detailed output
"""

import sys
import os
import json
sys.path.append(os.path.join(os.path.dirname(__file__), 'api'))

from main import check
from pydantic import AnyUrl

class MockURLRequest:
    def __init__(self, url_str):
        self.url = AnyUrl(url_str)

async def test_detailed_output():
    """Test the enhanced detailed output"""
    
    test_urls = [
        "https://www.google.com",
        "http://example.com",
        "https://www.github.com"
    ]
    
    for url_str in test_urls:
        print(f"\n{'='*60}")
        print(f"Testing: {url_str}")
        print('='*60)
        
        try:
            request = MockURLRequest(url_str)
            response = await check(request)
            
            # Convert to dict for pretty printing
            response_dict = response.model_dump()
            
            # Convert URL to string for JSON serialization
            json_dict = response_dict.copy()
            json_dict['url'] = str(json_dict['url'])
            
            # Display the actual JSON data first
            print("ACTUAL JSON DATA:")
            print(json.dumps(json_dict, indent=2))
            print("\n" + "="*60)
            
            print(f"URL: {response_dict['url']}")
            print(f"Is Phishing: {response_dict['isPhishing']}")
            print(f"Risk Score: {response_dict['risk_score']}/100")
            print(f"Checks Performed: {response_dict['checks_performed']}")
            
            print(f"\nSecurity Details:")
            security = response_dict['security_details']
            print(f"  HTTPS Enabled: {security['https_enabled']}")
            print(f"  Is Blacklisted: {security['is_blacklisted']}")
            print(f"  Uses Free Hosting: {security['uses_free_hosting']}")
            print(f"  Recently Registered: {security['recently_registered']}")
            print(f"  Valid DNS: {security['valid_dns']}")
            print(f"  Direct URL: {security['direct_url']}")
            print(f"  Valid SSL: {security['valid_ssl']}")
            print(f"  Has Favicon: {security['has_favicon']}")
            
            print(f"\nDetailed Reasons ({len(response_dict['reasons'])} checks):")
            for i, reason in enumerate(response_dict['reasons'], 1):
                # Determine if it's a positive or negative finding
                positive_indicators = [
                    "Using HTTPS", "Not blacklisted", "Not using free hosting", 
                    "Established domain", "Valid DNS record", "Direct URL", 
                    "Valid SSL certificate", "Has favicon"
                ]
                is_positive = any(indicator in reason['reason'] for indicator in positive_indicators)
                status = "✓" if is_positive else "!"
                intensity_text = {"high": "[HIGH]", "medium": "[MEDIUM]", "low": "[LOW]"}
                print(f"  {i}. {status} {reason['reason']} {intensity_text.get(reason['intensity'], '')}")
            
            # Display detailed technical information if available
            if response_dict.get('detailed_info'):
                print(f"\n{'='*60}")
                print("DETAILED TECHNICAL INFORMATION:")
                print('='*60)
                
                detailed = response_dict['detailed_info']
                
                # SSL Certificate Details
                if detailed.get('ssl_certificate'):
                    ssl_info = detailed['ssl_certificate']
                    print(f"\nSSL Certificate Information:")
                    if ssl_info.get('has_ssl'):
                        print(f"  Certificate Name: {ssl_info.get('certificate_name', 'Unknown')}")
                        print(f"  Issuer: {ssl_info.get('issuer', 'Unknown')}")
                        print(f"  Expires: {ssl_info.get('expires_on', 'Unknown')}")
                        print(f"  Days Until Expiry: {ssl_info.get('days_until_expiry', 'Unknown')}")
                        print(f"  Serial Number: {ssl_info.get('serial_number', 'Unknown')}")
                    else:
                        print(f"  Status: {ssl_info.get('reason', 'No SSL certificate')}")
                
                # WHOIS Information
                if detailed.get('whois_info') and not detailed['whois_info'].get('error'):
                    whois_info = detailed['whois_info']
                    print(f"\nDomain Registration Information:")
                    print(f"  Domain: {whois_info.get('domain', 'Unknown')}")
                    print(f"  Registrar: {whois_info.get('registrar', 'Unknown')}")
                    print(f"  Created: {whois_info.get('creation_date', 'Unknown')}")
                    print(f"  Expires: {whois_info.get('expiration_date', 'Unknown')}")
                    print(f"  Age: {whois_info.get('domain_age_years', 'Unknown')} years")
                    print(f"  Organization: {whois_info.get('registrant_org', 'Unknown')}")
                    print(f"  Country: {whois_info.get('registrant_country', 'Unknown')}")
                
                # DNS Records
                if detailed.get('dns_records'):
                    dns_info = detailed['dns_records']
                    print(f"\nDNS Records:")
                    records = dns_info.get('records', {})
                    for record_type, values in records.items():
                        if values:
                            print(f"  {record_type}: {', '.join(values[:3])}{'...' if len(values) > 3 else ''}")
                
                # HTTP Headers
                if detailed.get('http_headers') and not detailed['http_headers'].get('error'):
                    http_info = detailed['http_headers']
                    print(f"\nHTTP Information:")
                    print(f"  Status Code: {http_info.get('status_code', 'Unknown')}")
                    print(f"  Server: {http_info.get('server', 'Unknown')}")
                    print(f"  Content Type: {http_info.get('content_type', 'Unknown')}")
                    print(f"  Security Headers Count: {http_info.get('security_score', 0)}/6")
                    
                    security_headers = http_info.get('security_headers', {})
                    if any(security_headers.values()):
                        print(f"  Security Headers Present:")
                        for header, value in security_headers.items():
                            if value:
                                print(f"    + {header.replace('_', '-').title()}")
            
        except Exception as e:
            print(f"Error testing {url_str}: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_detailed_output())