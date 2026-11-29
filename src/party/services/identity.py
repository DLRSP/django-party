"""ExternalIdentity upsert with open-interval uniqueness."""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

from django.db import transaction
from django.utils import timezone as dj_timezone

from party.models import ExternalIdentity, Party

logger = logging.getLogger(__name__)

# Process-local refuse counter (ops / tests); not a durable metric store.
_identity_conflict_count = 0


class ExternalIdentityConflict(ValueError):
    """Raised when an open ExtId is already bound to a different Party."""

    def __init__(
        self,
        *,
        namespace: str,
        scheme: str,
        value: str,
        party_id,
        existing_party_id,
    ):
        self.namespace = namespace
        self.scheme = scheme
        self.value = value
        self.party_id = party_id
        self.existing_party_id = existing_party_id
        super().__init__(
            f"External identity {namespace}:{scheme}={value} already "
            f"bound to another party."
        )


def get_identity_conflict_count() -> int:
    return _identity_conflict_count


def reset_identity_conflict_count() -> None:
    global _identity_conflict_count
    _identity_conflict_count = 0


@transaction.atomic
def upsert_external_identity(
    party: Party,
    *,
    namespace: str,
    scheme: str,
    value: str,
    trust: int = 50,
    payload_hash: str = "",
    valid_from: Optional[datetime] = None,
) -> ExternalIdentity:
    global _identity_conflict_count
    value = str(value).strip()
    when = valid_from or dj_timezone.now()
    existing = ExternalIdentity.objects.filter(
        namespace=namespace, scheme=scheme, value=value, valid_to__isnull=True
    ).first()
    if existing:
        if existing.party_id != party.id:
            _identity_conflict_count += 1
            logger.warning(
                "party.identity.conflict namespace=%s scheme=%s value=%s "
                "party_id=%s existing_party_id=%s count=%s",
                namespace,
                scheme,
                value,
                party.id,
                existing.party_id,
                _identity_conflict_count,
            )
            raise ExternalIdentityConflict(
                namespace=namespace,
                scheme=scheme,
                value=value,
                party_id=party.id,
                existing_party_id=existing.party_id,
            )
        if trust > existing.trust:
            existing.trust = trust
        if payload_hash:
            existing.payload_hash = payload_hash
        existing.save(update_fields=["trust", "payload_hash"])
        return existing
    return ExternalIdentity.objects.create(
        party=party,
        namespace=namespace,
        scheme=scheme,
        value=value,
        trust=trust,
        payload_hash=payload_hash or "",
        valid_from=when,
    )
