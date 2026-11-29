"""Base check: talk to the legacy API and print raw vs. clean data. No agent yet."""

import json

from app.legacy_client import LegacyClient, LegacyError
from app.models import Customer, Invoice


def main() -> None:
    client = LegacyClient()
    try:
        raw_invoices = client.list_invoices("C001")
        raw_customer = client.get_customer("C001")
    except LegacyError as exc:
        print(f"legacy API failed ({exc.code}): {exc}")
        raise SystemExit(1)

    print("RAW (what the legacy API returns):")
    print(json.dumps(raw_invoices[0], indent=2, ensure_ascii=False))
    print("\nCLEAN (what our models expose):")
    print(Invoice.from_legacy(raw_invoices[0]).model_dump_json(indent=2))
    print("\nCustomer:", Customer.from_legacy(raw_customer).model_dump_json())
    print(f"\n{len(raw_invoices)} invoices found for C001.")


if __name__ == "__main__":
    main()
