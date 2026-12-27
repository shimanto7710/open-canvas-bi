from langchain_ollama import ChatOllama

from app.core.config import LLMSettings


class LLMInvocationError(RuntimeError):
    """A model invocation failed."""


def create_chat_model(settings: LLMSettings) -> ChatOllama:
    return ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=settings.ollama_temperature,
        reasoning=settings.ollama_reasoning,
        num_predict=settings.ollama_num_predict,
        client_kwargs={"timeout": settings.ollama_timeout},
    )


def invoke_model(model: ChatOllama, messages):
    try:
        return model.invoke(messages)
    except Exception as error:
        raise LLMInvocationError("LLM request failed.") from error


def main():
    model = create_chat_model(LLMSettings())
    messages = [
        ("system", "You are a business intelligence analyst. Answer concisely."),
        ("human", "What is customer retention?"),
    ]

    response = invoke_model(model, messages)
    print(response.usage_metadata)
    print(response.response_metadata)


if __name__ == "__main__":
    main()
