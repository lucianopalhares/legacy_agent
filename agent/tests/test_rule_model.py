import json

from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool

from app.rule_model import ASK_MONTH, OUT_OF_SCOPE, RuleBasedChatModel


@tool
def get_invoices(month: int | None = None) -> list:
    """Dummy tool, only its name matters for the model."""
    return []


def model():
    return RuleBasedChatModel().bind_tools([get_invoices])


def test_invoice_question_calls_the_tool_with_the_month():
    reply = model().invoke([HumanMessage("Qual o valor da minha fatura de outubro?")])
    assert reply.tool_calls[0]["name"] == "get_invoices"
    assert reply.tool_calls[0]["args"] == {"month": 10}


def test_unrelated_question_is_refused_without_calling_tools():
    reply = model().invoke([HumanMessage("Qual a previsão do tempo?")])
    assert reply.tool_calls == []
    assert reply.content == OUT_OF_SCOPE


def test_payment_question_without_month_asks_which_invoice():
    reply = model().invoke([HumanMessage("Ela foi paga?")])
    assert reply.content == ASK_MONTH


def test_tool_error_becomes_a_polite_message():
    messages = [HumanMessage("fatura de outubro"),
                ToolMessage(content=json.dumps({"error": "timeout"}), name="get_invoices", tool_call_id="x")]
    reply = model().invoke(messages)
    assert "Tente novamente" in reply.content
