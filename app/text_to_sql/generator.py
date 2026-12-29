from app.core.config import LLMSettings
from app.llm.provider import create_chat_model, invoke_model
from app.text_to_sql.prompts import build_sql_messages
from app.text_to_sql.schemas import SQLQuery


def generate_sql(
    question: str,
    schema: dict,
    knowledge_context: str = "",
) -> str:

    model = create_chat_model(LLMSettings())
    structured_model = model.with_structured_output(SQLQuery)

    messages = build_sql_messages(question, schema, knowledge_context)

    response = invoke_model(structured_model, messages)
    print(response)
    return response.query


# def generate_sql(
#     question: str,
#     schema: dict,
#     feedback: str | None = None,
# ) -> str:
#     model = create_chat_model(LLMSettings())
#     structured_model = model.with_structured_output(SQLQuery)

#     messages = build_sql_messages(question, schema, feedback)
#     response = invoke_model(structured_model, messages)

#     return response.query
