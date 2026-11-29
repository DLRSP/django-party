"""Shared Party matching helpers (name key, contact value normalize)."""
from __future__ import annotations

import re
from typing import Any, Optional

from party.models import ContactPoint

_PHONE_CHANNELS = frozenset(
    {
        ContactPoint.Channel.PHONE,
        ContactPoint.Channel.MOBILE,
        ContactPoint.Channel.FAX,
    }
)
_EMAIL_CHANNELS = frozenset(
    {
        ContactPoint.Channel.EMAIL,
        ContactPoint.Channel.PEC,
    }
)
_NON_DIGIT = re.compile(r"\D+")


def party_name_key(
    party: Any = None,
    *,
    given_name: str = "",
    family_name: str = "",
    legal_name: str = "",
) -> str:
    """Stable lowercase key for person/org display-name clustering.

    Prefer given+family when both yield a usable person string; else legal_name.
    """
    if party is not None:
        given_name = getattr(party, "given_name", None) or given_name
        family_name = getattr(party, "family_name", None) or family_name
        legal_name = getattr(party, "legal_name", None) or legal_name
    given = (given_name or "").strip()
    family = (family_name or "").strip()
    legal = (legal_name or "").strip()
    person = f"{given} {family}".strip().lower()
    if len(person) > 2:
        return person
    return legal.lower()


def normalize_email(value: str) -> str:
    return (value or "").strip().lower()


def normalize_phone_digits(value: str) -> str:
    """Strip separators; drop a leading IT country code when present."""
    raw = (value or "").strip()
    if not raw:
        return ""
    digits = _NON_DIGIT.sub("", raw)
    if digits.startswith("0039") and len(digits) > 4:
        digits = digits[4:]
    elif digits.startswith("39") and len(digits) >= 9:
        # IT country code + national number (mobile often 10 digits total with 39).
        digits = digits[2:]
    return digits


def normalize_contact_value(channel: str, value: str) -> str:
    """Normalize ContactPoint value by channel before persistence/match."""
    ch = (channel or "").strip().lower()
    raw = (value or "").strip()
    if not raw:
        return ""
    if ch in _EMAIL_CHANNELS:
        return normalize_email(raw)
    if ch in _PHONE_CHANNELS:
        # Preserve E.164 (+ and country digits); otherwise store digits only.
        if raw.startswith("+"):
            body = _NON_DIGIT.sub("", raw[1:])
            return f"+{body}" if body else ""
        return normalize_phone_digits(raw) or raw
    return raw


def phone_digits_for_search(value: str) -> Optional[str]:
    """Return digits suitable for phone-like search, or None if not phone-like."""
    digits = normalize_phone_digits(value)
    if len(digits) >= 6:
        return digits
    return None
