import pytest
from unittest import mock
import environment_detector

@pytest.fixture
def mock_tools_available():
    return {
        "docker": True,
        "node": True,
        "python": True,
    }

@pytest.fixture
def mock_tools_missing():
    return {
        "docker": False,
        "node": False,
        "python": False,
    }

@pytest.fixture
def mock_process_stats():
    return {
        "cpu_percent": 15.5,
        "memory_percent": 22.3,
        "name": "dockerd"
    }

class TestDetectEnvironment:
    """Tests for the tool detection logic."""

    @mock.patch('environment_detector.subprocess.run')
    @mock.patch('environment_detector.os.path.exists')
    def test_detect_all_tools_present(self, mock_exists, mock_run, mock_tools_available):
        """Verify detection when all tools are installed."""
        mock_exists.return_value = True
        mock_run.return_value = mock.Mock(returncode=0, stdout=b"1.2.3")
        
        result = environment_detector.detect_tools()
        
        assert "Docker" in result
        assert "Node" in result
        assert "Python" in result
        assert result["Docker"] is not None
        assert result["Node"] is not None
        assert result["Python"] is not None

    @mock.patch('environment_detector.subprocess.run')
    @mock.patch('environment_detector.os.path.exists')
    def test_detect_no_tools_present(self, mock_exists, mock_run, mock_tools_missing):
        """Verify detection when no tools are installed."""
        mock_exists.return_value = False
        
        result = environment_detector.detect_tools()
        
        assert result["Docker"] is None
        assert result["Node"] is None
        assert result["Python"] is None

    @mock.patch('environment_detector.subprocess.run')
    @mock.patch('environment_detector.os.path.exists')
    def test_detect_mixed_tools(self, mock_exists, mock_run, mock_tools_available):
        """Verify detection when only specific tools are installed."""
        mock_exists.side_effect = [True, False, True]  # Docker=True, Node=False, Python=True
        mock_run.return_value = mock.Mock(returncode=0, stdout=b"1.2.3")
        
        result = environment_detector.detect_tools()
        
        assert result["Docker"] is not None
        assert result["Node"] is None
        assert result["Python"] is not None

class TestGetResourceFootprint:
    """Tests for resource footprint calculation."""

    @mock.patch('environment_detector.psutil.process_iter')
    def test_get_footprint_valid_tool(self, mock_iter, mock_process_stats):
        """Verify footprint retrieval for a running tool."""
        mock_process = mock.Mock()
        mock_process.cpu_percent.return_value = mock_process_stats["cpu_percent"]
        mock_process.memory_percent.return_value = mock_process_stats["memory_percent"]
        mock_process.as_dict.return_value = {"name": mock_process_stats["name"]}
        mock_iter.return_value = [mock_process]
        
        result = environment_detector.get_tool_footprint("Docker")
        
        assert result["cpu_percent"] == mock_process_stats["cpu_percent"]
        assert result["memory_percent"] == mock_process_stats["memory_percent"]
        assert result["running"] is True

    @mock.patch('environment_detector.psutil.process_iter')
    def test_get_footprint_no_process_found(self, mock_iter):
        """Verify error handling when no process is found."""
        mock_iter.return_value = []
        
        with pytest.raises(environment_detector.ToolNotFoundError):
            environment_detector.get_tool_footprint("UnknownTool")

    @mock.patch('environment_detector.psutil.process_iter')
    def test_get_footprint_psutil_exception(self, mock_iter):
        """Verify handling of psutil access errors."""
        mock_iter.side_effect = PermissionError("Access denied")
        
        result = environment_detector.get_tool_footprint("Docker")
        
        assert result["error"] is True
        assert result["running"] is False

class TestCalculateCostEstimates:
    """Tests for cost estimation logic."""

    @mock.patch('environment_detector.requests.get')
    def test_calculate_cost_with_pricing_data(self, mock_get):
        """Verify cost calculation with valid API pricing."""
        mock_response = mock.Mock()
        mock_response.json.return_value = {"docker_hardware_cost": 0.5, "node_hardware_cost": 0.2}
        mock_get.return_value = mock_response
        
        resource_data = [
            {"tool": "Docker", "cpu": 10, "memory": 20},
            {"tool": "Node", "cpu": 5, "memory": 10}
        ]
        
        result = environment_detector.calculate_costs(resource_data)
        
        assert isinstance(result, dict)
        assert "total_cost" in result
        assert result["total_cost"] > 0

    @mock.patch('environment_detector.requests.get')
    def test_calculate_cost_api_failure(self, mock_get):
        """Verify cost calculation fails gracefully on API error."""
        mock_get.side_effect = environment_detector.ConnectionError("API Unreachable")
        
        resource_data = [{"tool": "Docker", "cpu": 10, "memory": 20}]
        
        result = environment_detector.calculate_costs(resource_data)
        
        assert "error" in result
        assert result["total_cost"] == 0

    @mock.patch('environment_detector.requests.get')
    def test_calculate_cost_zero_usage(self, mock_get):
        """Verify cost calculation handles zero usage correctly."""
        mock_response = mock.Mock()
        mock_response.json.return_value = {"docker_hardware_cost": 1.0}
        mock_get.return_value = mock_response
        
        resource_data = [{"tool": "Docker", "cpu": 0, "memory": 0}]
        
        result = environment_detector.calculate_costs(resource_data)
        
        assert result["total_cost"] == 0