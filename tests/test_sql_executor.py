from unittest.mock import patch

import pytest

from app.text_to_sql.executor import execute_sql
from app.text_to_sql.validator import SQLValidationError


def test_reject_sql_before_database_connection():
    with patch("app.text_to_sql.executor.create_analytics_engine") as mock_engine:
        with pytest.raises(SQLValidationError):
            execute_sql("DELETE FROM orders")

        mock_engine.assert_not_called()


def test_execute_valid_sql():
    with patch("app.text_to_sql.executor.create_analytics_engine") as mock_engine:
        engine = mock_engine.return_value
        connection = engine.begin.return_value.__enter__.return_value

        result = connection.exec_driver_sql.return_value
        result.keys.return_value = ["count"]
        result.mappings.return_value = [{"count": 99441}]

        evidence = execute_sql("SELECT COUNT(*) FROM orders")

        assert evidence.row_count == 1
        assert evidence.rows == [{"count": 99441}]
        assert "LIMIT 1000" in evidence.executed_sql

        connection.exec_driver_sql.assert_any_call("SET TRANSACTION READ ONLY")
        connection.exec_driver_sql.assert_any_call("SET LOCAL statement_timeout = '5s'")
        engine.dispose.assert_called_once()
