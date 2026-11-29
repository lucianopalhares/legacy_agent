"""Clean, typed models. Everything the legacy API returns is translated here, once."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, computed_field

_STATUS = {1: "open", 2: "paid", 3: "overdue", 9: "canceled"}
_METHOD = {"PIX": "pix", "BOL": "boleto", "CC": "card"}
_LOWER_WORDS = {"da", "de", "do", "das", "dos", "e"}


def format_brl(cents: int) -> str:
    reais, rest = divmod(cents, 100)
    return f"R$ {reais:,}".replace(",", ".") + f",{rest:02d}"


def _title_name(raw: str) -> str:
    words = raw.lower().split()
    return " ".join(w if w in _LOWER_WORDS else w.capitalize() for w in words)


class Invoice(BaseModel):
    id: str
    customer_id: str
    reference_month: str  # "2026-10"
    due_date: date
    amount_cents: int
    status: Literal["open", "paid", "overdue", "canceled"]

    @computed_field
    @property
    def amount_display(self) -> str:
        return format_brl(self.amount_cents)

    @classmethod
    def from_legacy(cls, raw: dict) -> "Invoice":
        ref = raw["ref_mes"]
        return cls(
            id=raw["nr_fat"],
            customer_id=raw["cdCliente"],
            reference_month=f"{ref[:4]}-{ref[4:]}",
            due_date=datetime.strptime(raw["dt_venc"], "%d/%m/%Y").date(),
            amount_cents=int(raw["vl_total"]),
            status=_STATUS[raw["st"]],
        )


class Customer(BaseModel):
    id: str
    name: str
    email: str
    phone: str | None
    active: bool
    customer_since: date

    @classmethod
    def from_legacy(cls, raw: dict) -> "Customer":
        # The tax id ("doc") is dropped on purpose: the model never needs it.
        return cls(
            id=raw["cdCliente"],
            name=_title_name(raw["nm_cli"]),
            email=raw["ds_email"],
            phone=raw["tel"],
            active=raw["sit_cad"] == "A",
            customer_since=datetime.strptime(raw["dt_adm"], "%Y-%m-%dT%H:%M:%S%z").date(),
        )


class Payment(BaseModel):
    id: str
    invoice_id: str
    amount_cents: int
    paid_at: datetime
    method: Literal["pix", "boleto", "card"]

    @computed_field
    @property
    def amount_display(self) -> str:
        return format_brl(self.amount_cents)

    @classmethod
    def from_legacy(cls, raw: dict) -> "Payment":
        return cls(
            id=raw["id_pgto"],
            invoice_id=raw["nr_fat"],
            amount_cents=int(raw["vl_pago"]),
            paid_at=datetime.strptime(raw["dt_pgto"], "%d/%m/%Y %H:%M:%S"),
            method=_METHOD[raw["forma"]],
        )
