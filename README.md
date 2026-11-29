# Agente de IA para um sistema legado (LangChain + LangGraph)

Projeto de apoio ao vídeo **"Agente de IA para sistema legado com LangChain e LangGraph"**.
Duas aplicações no mesmo repositório:

| Pasta | O que é | Tecnologia |
|---|---|---|
| `legacy-api/` | O sistema legado de cobrança (fictício, de propósito "feio") | NestJS (TypeScript) |
| `agent/` | A aplicação de IA que vai consultar o legado | Python 3.13 |


## O que já vem pronto 

**API legada** (`legacy-api/`) — vícios típicos de sistema antigo:

| Vício | Exemplo |
|---|---|
| Nomes de campos misturados | `nr_fat`, `cdCliente`, `ds_email` |
| Valor em centavos, como texto | `"vl_total": "15990"` |
| Status numérico | `"st": 3` (1 aberta, 2 paga, 3 vencida, 9 cancelada) |
| Três formatos de data | `10/10/2026`, `2026-10-01T00:00:00-0300`, `08/08/2026 14:32:10` |
| Tudo dentro de um envelope | `{ "cod_ret": "00", "msg": "OK", "dados": ... }` |
| Erro de negócio com HTTP 200 | `cod_ret: "04"` (cliente não encontrado) |
| Paginação (de 2 em 2) | `pg` e `tot_pg` como texto |
| Chave no cabeçalho | `x-api-key` |
| Falhas simuláveis | cliente `C500` sempre devolve uma página HTML de erro 500; `LATENCY_MS` e `FAIL_RATE` |

Endpoints (todos com `x-api-key`, menos `/health`):
`GET /api/v1/fatura/listar?cd_cli=C001&pg=1`, `GET /api/v1/cliente/obter?cd_cli=C001`,
`GET /api/v1/pagto/consultar?nr_fat=F-2026-08-001`.
Clientes de teste: `C001` (3 faturas) e `C002` (2 faturas).

**Base do agente** (`agent/app/`):

| Arquivo | Papel |
|---|---|
| `config.py` | Configuração por variáveis de ambiente |
| `legacy_client.py` | Único ponto que fala com o legado (timeout, erros, paginação) |
| `models.py` | Traduz a resposta suja para dados limpos e tipados |
| `rule_model.py` | Modelo de chat feito de regras: roda sem chave e dá resultado reproduzível |
| `smoke.py` | Mostra dado cru vs. dado limpo (ainda sem agente) |

## Como rodar

```bash
# 1) API legada
cd legacy-api && npm install && npm run build && npm start     # porta 3000

# 2) Base do agente (outro terminal)
cd agent && python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m app.smoke        # dado cru vs. limpo
python -m pytest -q        # testes da base
```

Com Docker: `docker compose up --build` (o agente só sobe depois que a API legada responde ao healthcheck).

## Testes

- `legacy-api`: `npm test` (6 testes)
- `agent`: `python -m pytest -q` (13 testes)

