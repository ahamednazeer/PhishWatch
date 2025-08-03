from typing import Any, Dict, Optional
from typing_extensions import Literal, TypedDict

from pydantic import AnyUrl, BaseModel


class CheckListDict(TypedDict):
    reason: str
    intensity: Literal["high", "medium", "low"]


class CheckDetails(BaseModel):
    """Detailed information about each security check performed"""
    https_enabled: bool
    is_blacklisted: bool
    uses_free_hosting: bool
    recently_registered: bool
    valid_dns: bool
    direct_url: bool  # not forwarding
    valid_ssl: bool
    has_favicon: bool


class DetailedInfo(BaseModel):
    """Detailed technical information about the domain/URL"""
    ssl_certificate: Optional[Dict[str, Any]] = None
    whois_info: Optional[Dict[str, Any]] = None
    dns_records: Optional[Dict[str, Any]] = None
    http_headers: Optional[Dict[str, Any]] = None


class Response(BaseModel):
    url: AnyUrl
    isPhishing: bool
    reasons: list[CheckListDict] = []
    risk_score: int = 0  # 0-100 risk score
    checks_performed: int = 0
    security_details: CheckDetails | None = None
    detailed_info: DetailedInfo | None = None


class ResponseDict(TypedDict):
    url: str
    isPhishing: bool
    reasons: list[str] | None
