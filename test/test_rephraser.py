import pytest
from unittest.mock import patch
from app.services.rephraser import rephrase_query


@pytest.fixture
def mock_generate():
    with patch("app.services.rephraser.generate") as mock:
        yield mock


def test_rephrase_query_normal_case(mock_generate):
    mock_generate.return_value = "SELECT employee_name FROM employees"
    result = rephrase_query("give me employee names")
    assert result == "SELECT employee_name FROM employees"


def test_rephrase_query_no_response(mock_generate):
    mock_generate.return_value = None
    query = "show all employees"
    result = rephrase_query(query)
    assert result == query


def test_rephrase_query_empty_response(mock_generate):
    mock_generate.return_value = ""
    query = "list salaries"
    result = rephrase_query(query)
    assert result == query


def test_rephrase_query_with_markdown(mock_generate):
    mock_generate.return_value = "```SELECT id FROM employees```"
    result = rephrase_query("get employee ids")
    assert result == "SELECT id FROM employees"


def test_rephrase_query_with_rephrased_prefix(mock_generate):
    mock_generate.return_value = "Rephrased Query: SELECT * FROM employees"
    result = rephrase_query("all employees")
    assert result == "SELECT * FROM employees"


def test_rephrase_query_cleaned_empty(mock_generate):
    mock_generate.return_value = "```Rephrased Query:```"
    query = "show departments"
    result = rephrase_query(query)
    assert result == query


def test_rephrase_query_with_extra_whitespace(mock_generate):
    mock_generate.return_value = "   SELECT id FROM employees   "
    result = rephrase_query("get ids")
    assert result == "SELECT id FROM employees"
