"""Name key and contact value normalization."""
from django.test import TestCase
from django.utils import timezone

from party.models import ContactPoint, Party, PartyOutbox
from party.services import (
    normalize_contact_value,
    normalize_email,
    normalize_phone_digits,
    party_name_key,
    phone_digits_for_search,
    purge_processed_outbox,
    redact_outbox_for_log,
    upsert_contact_point,
)


class MatchingHelpersTests(TestCase):
    def test_party_name_key_prefers_person(self):
        party = Party(
            kind=Party.Kind.PERSON,
            given_name="Ada",
            family_name="Lovelace",
            legal_name="Ignored Legal",
        )
        self.assertEqual(party_name_key(party), "ada lovelace")

    def test_party_name_key_falls_back_to_legal(self):
        party = Party(kind=Party.Kind.ORGANIZATION, legal_name="Acme SpA")
        self.assertEqual(party_name_key(party), "acme spa")

    def test_normalize_email_and_phone(self):
        self.assertEqual(normalize_email("  Ada@Example.COM "), "ada@example.com")
        self.assertEqual(normalize_phone_digits("+39 348 123 4567"), "393481234567")
        self.assertEqual(
            normalize_phone_digits("+39 348 123 4567", country_calling_code="39"),
            "3481234567",
        )
        self.assertEqual(
            normalize_phone_digits("00393481234567", country_calling_code="39"),
            "3481234567",
        )

    def test_upsert_normalizes_email(self):
        party = Party.objects.create(
            kind=Party.Kind.PERSON, given_name="Ada", family_name="Lovelace"
        )
        cp = upsert_contact_point(
            party,
            channel=ContactPoint.Channel.EMAIL,
            value=" Ada@Example.COM ",
            valid_from=timezone.now(),
        )
        self.assertEqual(cp.value, "ada@example.com")
        again = upsert_contact_point(
            party,
            channel=ContactPoint.Channel.EMAIL,
            value="ADA@example.com",
            valid_from=timezone.now(),
        )
        self.assertEqual(again.pk, cp.pk)

    def test_phone_digits_for_search(self):
        self.assertEqual(phone_digits_for_search("+39 348 12 34"), "393481234")
        self.assertIsNone(phone_digits_for_search("12"))
        self.assertEqual(
            normalize_contact_value(ContactPoint.Channel.MOBILE, "+39 348 111"),
            "+39348111",
        )


class OutboxHygieneTests(TestCase):
    def test_redact_hides_values(self):
        party = Party.objects.create(
            kind=Party.Kind.PERSON, given_name="Ada", family_name="Lovelace"
        )
        entry = PartyOutbox.objects.create(
            party=party,
            target="beddy",
            field="contact.email",
            old_value="old@example.com",
            new_value="new@example.com",
            status=PartyOutbox.Status.PENDING,
        )
        payload = redact_outbox_for_log(entry)
        self.assertNotIn("old@example.com", str(payload))
        self.assertNotIn("new@example.com", str(payload))
        self.assertEqual(payload["field"], "contact.email")

    def test_purge_processed_outbox(self):
        from datetime import timedelta

        from django.utils import timezone as dj_timezone

        party = Party.objects.create(
            kind=Party.Kind.PERSON, given_name="Ada", family_name="Lovelace"
        )
        old = PartyOutbox.objects.create(
            party=party,
            target="beddy",
            field="names",
            new_value="x",
            status=PartyOutbox.Status.SENT,
            processed_at=dj_timezone.now() - timedelta(days=120),
        )
        PartyOutbox.objects.create(
            party=party,
            target="beddy",
            field="names",
            new_value="y",
            status=PartyOutbox.Status.SENT,
            processed_at=dj_timezone.now() - timedelta(days=10),
        )
        deleted = purge_processed_outbox(older_than_days=90)
        self.assertEqual(deleted, 1)
        self.assertFalse(PartyOutbox.objects.filter(pk=old.pk).exists())
