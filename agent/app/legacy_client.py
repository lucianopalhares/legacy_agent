"""The only place that knows how to talk to the legacy billing API."""

import httpx

from app.config import Settings, load_settings


class LegacyError(Exception):
    """Any failure when talking to the legacy API, with a short machine-readable code."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


class LegacyClient:
    def __init__(self, settings: Settings | None = None):
        self._settings = settings or load_settings()
        self._http = httpx.Client(
            base_url=self._settings.legacy_api_url,
            headers={"x-api-key": self._settings.legacy_api_key},
            timeout=self._settings.legacy_timeout,
        )

    def _get(self, path: str, **params: str | int) -> dict:
        try:
            response = self._http.get(path, params=params)
        except httpx.TimeoutException as exc:
            raise LegacyError("timeout", f"legacy API timed out on {path}") from exc
        except httpx.HTTPError as exc:
            raise LegacyError("unreachable", f"legacy API unreachable: {exc}") from exc

        if response.status_code == 401:
            raise LegacyError("auth", "legacy API rejected the API key")
        if response.status_code >= 500:
            raise LegacyError("server_error", f"legacy API answered HTTP {response.status_code}")
        try:
            body = response.json()
        except ValueError as exc:
            raise LegacyError("bad_response", "legacy API did not return JSON") from exc

        # Business errors come back with HTTP 200 and a cod_ret different from "00".
        if body.get("cod_ret") != "00":
            raise LegacyError(f"legacy_{body.get('cod_ret')}", str(body.get("msg")))
        return body["dados"]

    def list_invoices(self, customer_id: str) -> list[dict]:
        """All raw invoices of a customer, following the legacy pagination."""
        invoices: list[dict] = []
        page = 1
        while True:
            data = self._get("/api/v1/fatura/listar", cd_cli=customer_id, pg=page)
            invoices.extend(data["itens"])
            if page >= int(data["tot_pg"]):
                return invoices
            page += 1

    def get_customer(self, customer_id: str) -> dict:
        return self._get("/api/v1/cliente/obter", cd_cli=customer_id)

    def list_payments(self, invoice_id: str) -> list[dict]:
        return self._get("/api/v1/pagto/consultar", nr_fat=invoice_id)["lista"]
