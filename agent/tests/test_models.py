from datetime import date

from app.models import Customer, Invoice, Payment, format_brl

RAW_INVOICE = {
    "nr_fat": "F-2026-10-001",
    "cdCliente": "C001",
    "ref_mes": "202610",
    "dt_venc": "10/10/2026",
    "dt_emis": "2026-10-01T00:00:00-0300",
    "vl_total": "15990",
    "st": 3,
}


def test_invoice_is_translated():
    invoice = Invoice.from_legacy(RAW_INVOICE)
    assert invoice.id == "F-2026-10-001"
    assert invoice.reference_month == "2026-10"
    assert invoice.due_date == date(2026, 10, 10)
    assert invoice.status == "overdue"
    assert invoice.amount_display == "R$ 159,90"


def test_money_uses_brazilian_format():
    assert format_brl(123456789) == "R$ 1.234.567,89"
    assert format_brl(5) == "R$ 0,05"


def test_customer_name_is_readable_and_tax_id_is_dropped():
    raw = {
        "cdCliente": "C001", "nm_cli": "MARIA DA SILVA SANTOS", "doc": "00000000191",
        "ds_email": "maria.santos@example.com", "tel": None, "sit_cad": "A",
        "dt_adm": "2021-03-04T00:00:00-0300",
    }
    customer = Customer.from_legacy(raw)
    assert customer.name == "Maria da Silva Santos"
    assert customer.active is True
    assert "doc" not in customer.model_dump()


def test_payment_method_code_is_translated():
    raw = {"id_pgto": "P-1", "nr_fat": "F-1", "vl_pago": "8950",
           "dt_pgto": "14/09/2026 18:20:01", "forma": "CC"}
    payment = Payment.from_legacy(raw)
    assert payment.method == "card"
    assert payment.amount_cents == 8950
