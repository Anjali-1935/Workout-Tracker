from unittest.mock import MagicMock
import database


def test_create_database_executes_create_statement(monkeypatch):
    cursor = MagicMock()
    connection = MagicMock()
    connection.cursor.return_value = cursor
    monkeypatch.setattr(database, "get_connection", lambda include_database=True: connection)

    database.create_database()

    assert "CREATE DATABASE IF NOT EXISTS" in cursor.execute.call_args.args[0]
    connection.close.assert_called_once()
