import pytest
import unittest.mock as mock
import budget_alerts
from unittest.mock import patch, MagicMock


@pytest.fixture
def mock_http_client():
    """Fixture to mock the external HTTP client used for notifications."""
    with patch.object(budget_alerts, 'requests', autospec=True) as mock_requests:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_requests.post.return_value = mock_response
        yield mock_requests


@pytest.fixture
def mock_logger():
    """Fixture to mock the logging mechanism."""
    with patch('budget_alerts.logging') as mock_logging:
        mock_logging.configure.assert_called = False
        yield mock_logging


@pytest.fixture
def sample_costs():
    """Fixture providing sample cost data for testing."""
    return {
        'current_estimate': 150.00,
        'budget_limit': 100.00,
        'previous_cost': 140.00,
        'variance_threshold': 5.0,  # 5%
        'environment_id': 'env-dev-01'
    }


class TestBudgetThresholdChecks:

    def test_check_threshold_exceeds_limit(self, sample_costs):
        """Test case where estimated cost exceeds budget limit."""
        result = budget_alerts.check_threshold(
            sample_costs['current_estimate'],
            sample_costs['budget_limit']
        )
        assert result is True
        assert sample_costs['current_estimate'] > sample_costs['budget_limit']

    def test_check_threshold_within_limit(self):
        """Test case where cost is well within the limit."""
        result = budget_alerts.check_threshold(50.00, 100.00)
        assert result is False

    def test_check_threshold_exactly_equals_limit(self):
        """Test case where cost matches the limit exactly (edge case)."""
        # Assuming > is the operator for "exceed"
        result = budget_alerts.check_threshold(100.00, 100.00)
        assert result is False

    def test_check_threshold_handles_negative_values(self):
        """Test case for handling invalid negative cost data."""
        result = budget_alerts.check_threshold(-10.00, 100.00)