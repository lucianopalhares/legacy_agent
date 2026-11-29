import httpx
import pytest
import respx

from app.config import Settings
from app.legacy_client import LegacyClient, LegacyError

BASE = "http://legacy.test"


@pytest.fixture
def client():
    return LegacyClient(Settings(legacy_api_url=BASE, legacy_api_key="k", legacy_timeout=1))


def envelope(dados, cod_ret="00", msg="OK"):
    return {"cod_ret": cod_ret, "msg": msg, "dados": dados}


@respx.mock
def test_list_invoices_follows_pagination(client):
    route = respx.get(f"{BASE}/api/v1/fatura/listar")
    route.side_effect = [
        httpx.Response(200, json=envelope({"pg": "1", "tot_pg": "2", "itens": [{"nr_fat": "A"}]})),
        httpx.Response(200, json=envelope({"pg": "2", "tot_pg": "2", "itens": [{"nr_fat": "B"}]})),
    ]
    assert [i["nr_fat"] for i in client.list_invoices("C001")] == ["A", "B"]


@respx.mock
def test_business_error_with_http_200_becomes_legacy_error(client):
    respx.get(f"{BASE}/api/v1/cliente/obter").respond(200, json=envelope(None, "04", "CLIENTE NAO ENCONTRADO"))
    with pytest.raises(LegacyError) as exc:
        client.get_customer("X")
    assert exc.value.code == "legacy_04"


@respx.mock
def test_html_500_becomes_server_error(client):
    respx.get(f"{BASE}/api/v1/cliente/obter").respond(500, html="<h1>500</h1>")
    with pytest.raises(LegacyError) as exc:
        client.get_customer("C500")
    assert exc.value.code == "server_error"


@respx.mock
def test_timeout_becomes_legacy_error(client):
    respx.get(f"{BASE}/api/v1/cliente/obter").mock(side_effect=httpx.ReadTimeout("slow"))
    with pytest.raises(LegacyError) as exc:
        client.get_customer("C001")
    assert exc.value.code == "timeout"


@respx.mock
def test_wrong_api_key_becomes_auth_error(client):
    respx.get(f"{BASE}/api/v1/cliente/obter").respond(401, json={"cod_ret": "99"})
    with pytest.raises(LegacyError) as exc:
        client.get_customer("C001")
    assert exc.value.code == "auth"
