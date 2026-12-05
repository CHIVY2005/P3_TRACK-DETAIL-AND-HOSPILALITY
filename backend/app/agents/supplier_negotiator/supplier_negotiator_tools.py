import os
import re
from functools import lru_cache
from typing import Any, Dict, List, MutableMapping, Optional


POLICY_FILE_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "..", "data", "knowledge", "supplier_policies.txt")
)

_BRAND_ALIAS_MAP = {
    "LA ROCHE-POSAY": ("La Roche-Posay", ["la roche-posay", "la roche", "roche-posay", "roche", "posay"]),
    "BIODERMA": ("Bioderma", ["bioderma"]),
    "ANESSA": ("Anessa", ["anessa", "shiseido"]),
    "DUREX": ("Durex", ["durex", "reckitt"]),
}


@lru_cache(maxsize=1)
def load_supplier_policies() -> List[Dict[str, Any]]:
    """Parse structured supplier policy sections from backend/data/knowledge/supplier_policies.txt."""
    if not os.path.exists(POLICY_FILE_PATH):
        return []

    with open(POLICY_FILE_PATH, "r", encoding="utf-8") as handle:
        raw_text = handle.read()

    sections = re.split(r"(?m)^(?=\d+\.\s+)", raw_text)
    policies: List[Dict[str, Any]] = []
    for block in sections:
        block = block.strip()
        if not block or not re.match(r"^\d+\.\s+", block):
            continue

        lines = [line.strip() for line in block.splitlines() if line.strip()]
        header = lines[0]
        header_upper = header.upper()

        brand_display = header
        keywords: List[str] = []
        for token, (display_name, aliases) in _BRAND_ALIAS_MAP.items():
            if token in header_upper:
                brand_display = display_name
                keywords = list(aliases)
                break

        if not keywords:
            fallback_name = re.sub(r"^\d+\.\s+", "", header).strip()
            brand_display = fallback_name
            keywords = [fallback_name.lower()]

        email_match = re.search(r"email:\s*([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})", block, re.IGNORECASE)
        email = email_match.group(1) if email_match else "partner@beautybrands.com"
        body_lines = " ".join(line.lstrip("- ").strip() for line in lines[1:])

        policies.append(
            {
                "brand": brand_display,
                "keywords": keywords,
                "email": email,
                "header": header,
                "policy_text": body_lines,
            }
        )
    return policies


def match_brand_from_text(text: Optional[str]) -> Optional[str]:
    """Match a known supplier brand inside a Vietnamese product name (e.g., 'Bao Cao Su Durex ...')."""
    normalized = (text or "").lower()
    if not normalized:
        return None
    for policy in load_supplier_policies():
        if any(keyword in normalized for keyword in policy["keywords"]):
            return policy["brand"]
    return None


def _find_policy_for_brand(brand_name: str) -> Optional[Dict[str, Any]]:
    normalized_brand = (brand_name or "").lower()
    if not normalized_brand:
        return None
    for policy in load_supplier_policies():
        if policy["brand"].lower() in normalized_brand or any(kw in normalized_brand for kw in policy["keywords"]):
            return policy
    return None


def lookup_supplier_policy(state: MutableMapping[str, Any]) -> Dict[str, Any]:
    brand_name = match_brand_from_text(state.get("product_name")) or state["brand_name"] or state["competitor_name"]
    context = build_supplier_policy_template(brand_name)
    return {
        "brand_name": brand_name,
        "policy_context": context,
    }


def generate_supplier_email(state: MutableMapping[str, Any]) -> Dict[str, Any]:
    brand_name = match_brand_from_text(state.get("product_name")) or state.get("brand_name") or ""
    policy = _find_policy_for_brand(brand_name)
    recipient = policy["email"] if policy else "partner@beautybrands.com"

    subject = f"[Cost Protection Request] Margin defense for {brand_name or 'competitor undercutting'}"
    body = (
        f"Dear supplier team,\n\n"
        f"Guardian detected a major price gap on product ID {state['product_id']} ({state.get('product_name') or brand_name}).\n"
        f"Competitor {state['competitor_name']} is currently at {state['competitor_price']:,.0f} VND.\n"
        f"Our current cost is {state['cost_price']:,.0f} VND and matching that price would reduce margin below the safety threshold.\n\n"
        f"Supplier policy context:\n{state['negotiation_context']}\n\n"
        f"Please review a temporary cost-protection mechanism so we can defend market share without margin leakage.\n\n"
        f"Regards,\nGuardian Category Management"
    )
    return {
        "recipient": recipient,
        "subject": subject,
        "body": body,
    }


def build_supplier_policy_template(brand_name: str) -> str:
    policy = _find_policy_for_brand(brand_name)
    if policy:
        return f"Policy ({policy['brand']}): {policy['policy_text']}"

    return (
        f"Rule-based policy: competitor undercut detected for {brand_name}. "
        "Escalate to the supplier account manager and request temporary cost protection before matching price."
    )
