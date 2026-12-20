party 0.3.9 (2026-12-20)
========================

No significant changes.


party 0.3.8 (2026-12-16)
========================

No significant changes.


party 0.3.7 (2026-12-03)
========================

No significant changes.


party 0.3.6 (2026-11-29)
========================

No significant changes.


=========
Changelog
=========

0.3.5 (2026-11-29)
------------------

* ``normalize_phone_digits`` is locale-agnostic by default; optional
  ``country_calling_code`` strips a caller-chosen prefix.

0.3.4 (2026-11-29)
------------------

* Add ``party_name_key``, ``normalize_email``, ``normalize_phone_digits``,
  and ``normalize_contact_value``; ``upsert_contact_point`` normalizes values.
* Add ``redact_outbox_for_log`` and ``purge_processed_outbox`` for outbox hygiene.

0.3.0 (2026-10-27)
------------------

* Add ``PartyFact`` (keyed attributes with validity) and ``upsert_party_fact`` /
  ``close_party_fact``; refuse fiscal/token fact keys.
* Document ExtId namespace ``socialprofile`` for auth IdP links.
* Seed CRM feature Groups ``dlrsp:crm.contacts_*`` (and consent / account HITL)
  on ``post_migrate`` (empty assignment — Admin assigns).

0.2.0 (2026-10-27)
------------------

* Consent refuse helper is settings-driven
  (``PARTY_CONSENT_FORBIDDEN_PAYLOAD_KEYS``, default empty); removed
  Beddy-named public alias.
* ``PartyAccount.save()`` enforces non-empty, non-all-digit codes.
* ``ConsentRecord`` queryset blocks ``_update`` / ``_raw_delete`` as well as
  public ``update`` / ``delete``.

0.1.1 (2026-10-27)
------------------

* Align test harness with fleet layout: ``tests/`` + ``tests.settings`` +
  ``runtests.py`` (replaces non-standard ``party_tests`` package).
* English-only identifiers and docs in the package surface.

0.1.0 (2026-10-27)
------------------

* Initial public release: Party, ExternalIdentity, ContactPoint, PostalAddress,
  ConsentRecord (append-only), PartyAccount, PartyMergeEvent.


.. note:: 0.1.2 was a local pre-release line absorbed into 0.2.0.
