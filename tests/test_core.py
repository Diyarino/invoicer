from datetime import date
from decimal import Decimal

from invoicer.auth import hash_password, verify_password
from invoicer.einvoice import render, validate
from invoicer.models import Invoice, LineItem, Party, compute_totals


def make_invoice(fmt: str = "zugferd") -> Invoice:
    seller = Party(
        name="Dr.-Ing. Test",
        street="Weg 1",
        postcode="10115",
        city="Berlin",
        email="a@b.de",
        phone="030123",
        vat_id="DE123456789",
        contact_person="Test",
    )
    buyer = Party(
        name="Kunde GmbH",
        street="Platz 2",
        postcode="80331",
        city="München",
        buyer_reference="04011000-12345-34",
    )
    items = [
        LineItem("Beratung", 10, "HUR", 100.0, 19),
        LineItem("Buch", 2, "C62", 9.99, 7),
    ]
    return Invoice(
        number="RE-2026-0001",
        issue_date=date(2026, 12, 1),
        due_date=date(2026, 12, 15),
        service_date=date(2026, 12, 1),
        seller=seller,
        buyer=buyer,
        items=items,
        iban="DE02120300000000202051",
        format=fmt,
    )


def test_totals_use_cent_rounding():
    totals = compute_totals(make_invoice().items)
    assert totals.net == Decimal("1019.98")
    assert totals.tax == Decimal("190.00") + Decimal("1.40")
    assert totals.gross == totals.net + totals.tax


def test_password_roundtrip():
    stored = hash_password("correct horse battery", iterations=1000)
    assert verify_password("correct horse battery", stored)
    assert not verify_password("wrong", stored)
    assert not verify_password("x", "garbage")


def test_validate_flags_missing_xrechnung_fields():
    inv = make_invoice("xrechnung")
    inv.buyer.buyer_reference = ""
    assert any("Leitweg" in p for p in validate(inv))
    assert validate(make_invoice()) == []


def test_render_zugferd_embeds_xml():
    out = render(make_invoice())
    assert out.pdf.startswith(b"%PDF")
    assert b"factur-x.xml" in out.pdf
    assert b"1211.38" in out.xml or b"1211.4" in out.xml


def test_render_xrechnung_guideline():
    out = render(make_invoice("xrechnung"))
    assert b"xrechnung_3.0" in out.xml
