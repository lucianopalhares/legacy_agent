"""A chat model made of rules, so the project runs offline and tests are deterministic.

It plays the role of the LLM: it reads the conversation, decides which tool to call
(or answers), and writes the final answer in Portuguese. Swap it for a real model
without touching the agent code.
"""

import json
import re
import unicodedata
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult

MONTHS = ["janeiro", "fevereiro", "marco", "abril", "maio", "junho",
          "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
STATUS_PT = {"open": "em aberto", "paid": "paga", "overdue": "vencida", "canceled": "cancelada"}
METHOD_PT = {"pix": "PIX", "boleto": "boleto", "card": "cartão"}

OUT_OF_SCOPE = "Só consigo ajudar com faturas, pagamentos e dados do seu cadastro."
ASK_MONTH = "De qual fatura você está falando? Diga o mês, por exemplo: outubro."
LEGACY_DOWN = "No momento não consegui consultar o sistema de cobrança. Tente novamente em instantes."


def _plain(text: str) -> str:
    return unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()


def _month_in(text: str) -> int | None:
    for number, name in enumerate(MONTHS, start=1):
        if name in text:
            return number
    return None


def _date_br(iso: str) -> str:
    year, month, day = iso[:10].split("-")
    return f"{day}/{month}/{year}"


class RuleBasedChatModel(BaseChatModel):
    tool_names: list[str] = []

    @property
    def _llm_type(self) -> str:
        return "rule-based"

    def bind_tools(self, tools: Any, **kwargs: Any) -> "RuleBasedChatModel":
        names = [t["name"] if isinstance(t, dict) else t.name for t in tools]
        return self.model_copy(update={"tool_names": names})

    def _generate(self, messages: list[BaseMessage], stop=None, run_manager=None, **kwargs) -> ChatResult:
        message = self._decide(messages)
        return ChatResult(generations=[ChatGeneration(message=message)])

    # ---- decision logic -------------------------------------------------

    def _decide(self, messages: list[BaseMessage]) -> AIMessage:
        if isinstance(messages[-1], ToolMessage):
            return self._after_tool(messages)
        return self._first_step(messages)

    def _question(self, messages: list[BaseMessage]) -> str:
        humans = [m for m in messages if isinstance(m, HumanMessage)]
        return _plain(str(humans[-1].content))

    def _call(self, name: str, args: dict) -> AIMessage:
        if name not in self.tool_names:
            return AIMessage(content=OUT_OF_SCOPE)
        call = {"name": name, "args": args, "id": f"call_{name}_{len(args)}", "type": "tool_call"}
        return AIMessage(content="", tool_calls=[call])

    def _first_step(self, messages: list[BaseMessage]) -> AIMessage:
        question = self._question(messages)
        month = _month_in(question)

        if re.search(r"\bpag(a|o|ou|uei|amento)", question):
            invoices = self._last_invoices(messages)
            if invoices:  # follow-up: the invoice is already in the conversation
                return self._call("get_payments", {"invoice_id": invoices[-1]["id"]})
            if month:
                return self._call("get_invoices", {"month": month})
            return AIMessage(content=ASK_MONTH)

        if re.search(r"fatura|boleto|cobranca|vencimento|vence|valor", question):
            return self._call("get_invoices", {"month": month} if month else {})

        if re.search(r"cadastro|meus dados|e-?mail|telefone|quem sou", question):
            return self._call("get_customer_profile", {})

        return AIMessage(content=OUT_OF_SCOPE)

    def _last_invoices(self, messages: list[BaseMessage]) -> list[dict]:
        for m in reversed(messages):
            if isinstance(m, ToolMessage) and m.name == "get_invoices":
                data = json.loads(m.content)
                return data if isinstance(data, list) else []
        return []

    def _after_tool(self, messages: list[BaseMessage]) -> AIMessage:
        tool_message = messages[-1]
        data = json.loads(tool_message.content)
        if isinstance(data, dict) and "error" in data:
            return AIMessage(content=LEGACY_DOWN)

        if tool_message.name == "get_invoices":
            if not data:
                return AIMessage(content="Não encontrei faturas para esse período.")
            if re.search(r"\bpag(a|o|ou|uei|amento)", self._question(messages)):
                return self._call("get_payments", {"invoice_id": data[-1]["id"]})
            lines = [
                f"Fatura de {MONTHS[int(i['reference_month'][5:]) - 1]}/{i['reference_month'][:4]} "
                f"({i['id']}): {i['amount_display']}, vencimento {_date_br(i['due_date'])}, "
                f"situação: {STATUS_PT[i['status']]}."
                for i in data
            ]
            return AIMessage(content="\n".join(lines))

        if tool_message.name == "get_customer_profile":
            phone = data["phone"] or "não informado"
            situation = "ativo" if data["active"] else "inativo"
            return AIMessage(content=f"Seu cadastro: {data['name']}, e-mail {data['email']}, "
                                     f"telefone {phone}, cadastro {situation}.")

        if tool_message.name == "get_payments":
            if not data:
                return AIMessage(content="Não encontrei pagamento registrado para essa fatura.")
            p = data[-1]
            return AIMessage(content=f"A fatura {p['invoice_id']} foi paga em {_date_br(p['paid_at'])} "
                                     f"no valor de {p['amount_display']} via {METHOD_PT[p['method']]}.")

        return AIMessage(content=OUT_OF_SCOPE)
