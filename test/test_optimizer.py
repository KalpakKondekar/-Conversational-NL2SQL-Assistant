import pytest
from unittest.mock import patch
from app.services import optimizer

@pytest.fixture
def mock_generate():
    with patch("app.services.optimizer.generate") as mock:
        yield mock

# 1. generate returns None → hits `if not response:`
def test_returns_original_when_generate_returns_none(mock_generate):
    mock_generate.return_value = None
    sql = "SELECT * FROM users;"
    assert optimizer.optimize_sql(sql) == sql

# 2. generate returns empty string → hits `if not response:`
def test_returns_original_when_generate_returns_empty(mock_generate):
    mock_generate.return_value = ""
    sql = "SELECT * FROM users;"
    assert optimizer.optimize_sql(sql) == sql

# 3. response has markdown fences → hits regex cleaning
def test_removes_markdown_fences(mock_generate):
    mock_generate.return_value = "```sql\nSELECT id FROM users;\n```"
    sql = "SELECT * FROM users;"
    assert optimizer.optimize_sql(sql) == "SELECT id FROM users;"

# 4. response has multiple SQL statements → hits `match.group(1)`
def test_extracts_first_sql_statement_only(mock_generate):
    mock_generate.return_value = "SELECT id FROM users; SELECT name FROM users;"
    sql = "SELECT * FROM users;"
    assert optimizer.optimize_sql(sql) == "SELECT id FROM users;"

# 5. response starts with SELECT but no semicolon → hits `cleaned.upper().startswith("SELECT")`
def test_returns_cleaned_if_starts_with_select_without_semicolon(mock_generate):
    mock_generate.return_value = "SELECT id FROM users"
    sql = "SELECT * FROM users;"
    assert optimizer.optimize_sql(sql) == "SELECT id FROM users"

# 6. response invalid → hits fallback `return sql_query`
def test_returns_original_when_response_invalid(mock_generate):
    mock_generate.return_value = "Hello world, this is not SQL"
    sql = "SELECT * FROM users;"
    assert optimizer.optimize_sql(sql) == sql

# 7. mixed case SELECT → ensure case-insensitive match
def test_case_insensitive_sql_detection(mock_generate):
    mock_generate.return_value = "select id from users;"
    sql = "SELECT * FROM users;"
    result = optimizer.optimize_sql(sql)
    assert result.lower() == "select id from users;"

# 8. multiline SQL → hits regex with DOTALL
def test_multiline_sql(mock_generate):
    mock_generate.return_value = """
    SELECT id, name
    FROM users
    WHERE active = 1;
    """
    sql = "SELECT * FROM users;"
    result = optimizer.optimize_sql(sql)
    assert "active = 1" in result

# 9. strips only fences, not content
def test_strips_only_fences_not_content(mock_generate):
    mock_generate.return_value = "```sqlSELECT * FROM x;```"
    sql = "SELECT * FROM y;"
    assert optimizer.optimize_sql(sql) == "SELECT * FROM x;"

# 10. response only whitespace → hits fallback
def test_response_with_only_whitespace(mock_generate):
    mock_generate.return_value = "   \n   "
    sql = "SELECT * FROM users;"
    assert optimizer.optimize_sql(sql) == sql

# 11. inline comment
def test_sql_with_inline_comment(mock_generate):
    mock_generate.return_value = "SELECT id FROM users; -- comment"
    sql = "SELECT * FROM users;"
    assert optimizer.optimize_sql(sql) == "SELECT id FROM users;"

# 12. hash comment
def test_sql_with_hash_comment(mock_generate):
    mock_generate.return_value = "SELECT id FROM users; # comment"
    sql = "SELECT * FROM users;"
    assert optimizer.optimize_sql(sql) == "SELECT id FROM users;"

# 13. SELECT lowercase with spaces → tests strip + uppercase check
def test_select_lowercase_with_spaces(mock_generate):
    mock_generate.return_value = "   select id from users;   "
    sql = "SELECT * FROM users;"
    assert optimizer.optimize_sql(sql).strip().lower() == "select id from users;"

# 14. response with no SELECT and no semicolon → hits final fallback
def test_response_with_random_text_no_select_no_semicolon(mock_generate):
    mock_generate.return_value = "Random text without SQL"
    sql = "SELECT * FROM users;"
    assert optimizer.optimize_sql(sql) == sql
