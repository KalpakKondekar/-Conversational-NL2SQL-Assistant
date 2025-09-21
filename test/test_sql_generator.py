import pytest
from unittest.mock import patch
from app.services.sql_generator import generate_sql # replace 'your_module_name' with the actual file name

# Mock the `generate` function from `app.config`
# This is crucial for testing, as we don't want to make actual API calls.
# We'll control what `generate` returns for each test case.
@pytest.fixture
def mock_generate():
    with patch('app.services.sql_generator.generate') as mock:
        yield mock

# Define the SQL_GENERATOR_PROMPT as a fixture for consistent use in tests
@pytest.fixture
def sql_generator_prompt():
    return "This is a placeholder prompt with {schema_info}, {natural_query}, and {conversation_history}."

# Schema information to use in the tests
@pytest.fixture
def sample_schema():
    return "Table: users (id, name, email)"

def test_basic_query(mock_generate, sample_schema):
    """
    Test a basic, valid SQL query generation without markdown.
    """
    mock_generate.return_value = "SELECT name, email FROM users;"
    natural_query = "show me the names and emails of all users"
    sql = generate_sql(natural_query, sample_schema)
    assert sql == "SELECT name, email FROM users;"
    mock_generate.assert_called_once()

def test_query_with_markdown(mock_generate, sample_schema):
    """
    Test a query that includes markdown ```sql blocks.
    """
    mock_generate.return_value = "```sql\nSELECT * FROM users WHERE id = 1;\n```"
    natural_query = "find the user with id 1"
    sql = generate_sql(natural_query, sample_schema)
    assert sql == "SELECT * FROM users WHERE id = 1;"
    mock_generate.assert_called_once()

def test_query_with_markdown_and_explanation(mock_generate, sample_schema):
    """
    Test a query with markdown and additional explanatory text from the model.
    The function should clean this up and return only the SQL.
    """
    mock_generate.return_value = "Here is the SQL query you requested.\n```sql\nSELECT name FROM users WHERE id = 1;\n```\nThis query will return the name of the user with ID 1."
    natural_query = "get the name of the user with id 1"
    sql = generate_sql(natural_query, sample_schema)
    assert sql == "SELECT name FROM users WHERE id = 1;"
    mock_generate.assert_called_once()

def test_query_with_multiple_sql_statements(mock_generate, sample_schema):
    """
    Test a response that contains multiple SQL statements.
    The function should only return the first valid one.
    """
    mock_generate.return_value = "```sql\nSELECT * FROM users;\n```\nSome other text.\n```sql\nSELECT name FROM users;\n```"
    natural_query = "list all users"
    sql = generate_sql(natural_query, sample_schema)
    assert sql == "SELECT * FROM users;"
    mock_generate.assert_called_once()

def test_empty_response(mock_generate, sample_schema):
    """
    Test a scenario where the model returns an empty string.
    The function should handle this gracefully.
    """
    mock_generate.return_value = ""
    natural_query = "an empty query"
    sql = generate_sql(natural_query, sample_schema)
    assert sql == ""
    mock_generate.assert_called_once()

def test_none_response(mock_generate, sample_schema):
    """
    Test a scenario where the model returns None.
    The function should handle this gracefully.
    """
    mock_generate.return_value = None
    natural_query = "a query with None response"
    sql = generate_sql(natural_query, sample_schema)
    assert sql == ""
    mock_generate.assert_called_once()

def test_no_sql_query_in_response(mock_generate, sample_schema):
    """
    Test a scenario where the model returns text without a SQL query.
    The function should return the cleaned-up text or an empty string.
    """
    mock_generate.return_value = "I am not sure how to respond to that."
    natural_query = "what is the weather?"
    sql = generate_sql(natural_query, sample_schema)
    assert sql == "I am not sure how to respond to that."
    mock_generate.assert_called_once()

def test_query_with_different_case_markdown(mock_generate, sample_schema):
    """
    Test that the function correctly handles different casings for the
    markdown syntax (e.g., ````SQL` instead of ````sql`).
    """
    mock_generate.return_value = "```SQL\nSELECT * FROM users;\n```"
    natural_query = "list all users in any case"
    sql = generate_sql(natural_query, sample_schema)
    assert sql == "SELECT * FROM users;"
    mock_generate.assert_called_once()

def test_query_with_leading_and_trailing_whitespace(mock_generate, sample_schema):
    """
    Ensure the function correctly strips leading/trailing whitespace.
    """
    mock_generate.return_value = "  \n  SELECT name FROM users;  \n"
    natural_query = "get names from users"
    sql = generate_sql(natural_query, sample_schema)
    assert sql == "SELECT name FROM users;"
    mock_generate.assert_called_once()

