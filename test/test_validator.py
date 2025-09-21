import pytest
from unittest.mock import patch
from app.services.validator import validate_sql

@pytest.fixture
def mock_generate():
    # Patch 'generate' where it's used in validator.py
    with patch("app.services.validator.generate") as mock:
        yield mock

def test_placeholder_table_query(mock_generate):
    assert validate_sql("SELECT * FROM Table_Name;") is True
    assert validate_sql("SELECT Column1 FROM Table_Name;") is True

def test_empty_response_from_model(mock_generate):
    mock_generate.return_value = ""
    assert validate_sql("SELECT name FROM users;") is False

def test_none_response_from_model(mock_generate):
    mock_generate.return_value = None
    assert validate_sql("SELECT name FROM users;") is False

def test_valid_sql_yes_response(mock_generate):
    mock_generate.return_value = "Yes"
    assert validate_sql("SELECT name FROM users;") is True

def test_valid_sql_yes_response_case_insensitive(mock_generate):
    mock_generate.return_value = "yEs"
    assert validate_sql("SELECT id FROM users;") is True

def test_valid_sql_with_extra_whitespace(mock_generate):
    mock_generate.return_value = "   YES   "
    assert validate_sql("SELECT email FROM users;") is True

def test_invalid_sql_no_response(mock_generate):
    mock_generate.return_value = "No"
    assert validate_sql("SELECT abc FROM xyz;") is False

def test_invalid_sql_random_text_response(mock_generate):
    mock_generate.return_value = "SQL is broken"
    assert validate_sql("SELECT * FROM users;") is False

def test_generate_called_with_correct_prompt(mock_generate):
    sql_query = "SELECT name FROM users;"
    mock_generate.return_value = "Yes"
    validate_sql(sql_query)
    
    expected_prompt = """
You are a SQL syntax validation tool.

- Only check whether the SQL query is syntactically valid.  
- Do NOT reject queries if they contain placeholder table or column names 
  (like Table_Name, Column1, Column2, etc.).  
- If the SQL syntax is valid, reply "Yes".  
- If the SQL syntax is broken (missing keywords, wrong order, etc.), reply "No".

SQL Query:
SELECT name FROM users;

Is the query valid? (Yes/No):
"""
    mock_generate.assert_called_once_with(expected_prompt)
