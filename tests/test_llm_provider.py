from unittest.mock import patch

from app.core.config import LLMSettings
from app.llm.provider import create_chat_model


def test_create_chat_model():
    with patch("app.llm.provider.ChatOllama") as mock_model:
        result = create_chat_model(LLMSettings())

        assert result is mock_model.return_value
        mock_model.assert_called_once()
