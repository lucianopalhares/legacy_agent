from fastapi import FastAPI, HTTPException

from app.legacy_client import LegacyClient, LegacyError


app = FastAPI(title="Legacy Agent")
client = LegacyClient()


@app.get("/agent/faturas/{customer_id}")
def listar_faturas(customer_id: str):
    try:
        return {
            "customer_id": customer_id,
            "faturas": client.list_invoices(customer_id),
        }
    except LegacyError as exc:
        raise HTTPException(status_code=502, detail={
            "code": exc.code,
            "message": str(exc),
        }) from exc
