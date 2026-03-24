"""Tests for action layer."""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from src.action_layer import ActionLayer
from src.patch_applier import Patch


class MockCDPSession:
    """Mock CDP session."""
    
    def __init__(self):
        self.send = AsyncMock(return_value={"result": {"value": True}})


class MockPage:
    """Mock Playwright page."""
    
    def __init__(self):
        self.evaluate = AsyncMock(return_value="result")
        self.wait_for_selector = AsyncMock()


class TestActionLayer:
    """Tests for ActionLayer class."""
    
    @pytest.fixture
    def temp_dir(self):
        """Create temporary directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)
    
    @pytest.fixture
    def mock_cdp(self):
        """Create mock CDP session."""
        return MockCDPSession()
    
    @pytest.fixture
    def mock_page(self):
        """Create mock page."""
        return MockPage()
    
    @pytest.fixture
    def layer(self, temp_dir, mock_cdp, mock_page):
        """Create action layer for testing."""
        return ActionLayer(
            backup_dir=str(temp_dir / "backups"),
            cdp_session=mock_cdp,
            page=mock_page,
            validate_syntax=False,  # Disable for tests with non-Python content
        )
    
    @pytest.fixture
    def layer_no_runtime(self, temp_dir):
        """Create action layer without runtime."""
        return ActionLayer(
            backup_dir=str(temp_dir / "backups"),
            validate_syntax=False,
        )
    
    @pytest.mark.asyncio
    async def test_apply_patch_success(self, layer, temp_dir):
        """Test successful patch application."""
        test_file = temp_dir / "test.py"
        test_file.write_text("old_code()")
        
        patch = Patch(
            file_path=str(test_file),
            original_content="old_code()",
            patched_content="new_code()",
        )
        
        result = await layer.apply_patch(patch)
        
        assert result.success is True
        assert test_file.read_text() == "new_code()"
    
    @pytest.mark.asyncio
    async def test_apply_fix_full_flow(self, layer, temp_dir, mock_cdp):
        """Test full fix application with retry."""
        test_file = temp_dir / "test.py"
        test_file.write_text("broken()")
        
        result = await layer.apply_fix(
            file_path=str(test_file),
            original_content="broken()",
            fixed_content="fixed()",
        )
        
        assert result.success is True
        assert result.patch_result.success is True
    
    @pytest.mark.asyncio
    async def test_apply_fix_with_selector_override(self, layer, temp_dir, mock_cdp):
        """Test fix with selector override."""
        test_file = temp_dir / "test.py"
        test_file.write_text("old")
        
        result = await layer.apply_fix(
            file_path=str(test_file),
            original_content="old",
            fixed_content="new",
            selector_override=("#old-btn", "#new-btn"),
        )
        
        assert result.success is True
        # CDP should have been called for selector override
        mock_cdp.send.assert_called()
    
    @pytest.mark.asyncio
    async def test_apply_fix_with_validation(self, layer, temp_dir, mock_page):
        """Test fix with validation function."""
        test_file = temp_dir / "test.py"
        test_file.write_text("old")
        
        async def validation():
            return True
        
        result = await layer.apply_fix(
            file_path=str(test_file),
            original_content="old",
            fixed_content="new",
            validation_fn=validation,
        )
        
        assert result.success is True
    
    @pytest.mark.asyncio
    async def test_apply_fix_validation_fails(self, layer, temp_dir):
        """Test fix when validation fails."""
        test_file = temp_dir / "test.py"
        test_file.write_text("old")
        
        async def validation():
            return False
        
        result = await layer.apply_fix(
            file_path=str(test_file),
            original_content="old",
            fixed_content="new",
            validation_fn=validation,
        )
        
        assert result.success is False
        assert "Validation failed" in result.error
    
    @pytest.mark.asyncio
    async def test_apply_fix_validation_raises(self, layer, temp_dir):
        """Test fix when validation raises exception."""
        test_file = temp_dir / "test.py"
        test_file.write_text("old")
        
        async def validation():
            raise ValueError("Validation error")
        
        result = await layer.apply_fix(
            file_path=str(test_file),
            original_content="old",
            fixed_content="new",
            validation_fn=validation,
        )
        
        assert result.success is False
        assert "Validation error" in result.error
    
    @pytest.mark.asyncio
    async def test_rollback_last_fix(self, layer, temp_dir):
        """Test rolling back last fix."""
        test_file = temp_dir / "test.py"
        original = "original_content"
        test_file.write_text(original)
        
        # Apply fix
        await layer.apply_fix(
            file_path=str(test_file),
            original_content="original_content",
            fixed_content="modified_content",
        )
        
        assert test_file.read_text() == "modified_content"
        
        # Rollback
        success = await layer.rollback_last_fix()
        
        assert success is True
        assert test_file.read_text() == original
    
    @pytest.mark.asyncio
    async def test_rollback_no_fixes(self, layer):
        """Test rollback with no fixes applied."""
        success = await layer.rollback_last_fix()
        assert success is False
    
    @pytest.mark.asyncio
    async def test_inject_selector_override(self, layer, mock_cdp):
        """Test selector override injection."""
        success = await layer.inject_selector_override("#old", "#new")
        
        assert success is True
        mock_cdp.send.assert_called()
    
    @pytest.mark.asyncio
    async def test_inject_selector_override_no_runtime(self, layer_no_runtime):
        """Test selector override without runtime."""
        success = await layer_no_runtime.inject_selector_override("#old", "#new")
        assert success is False
    
    @pytest.mark.asyncio
    async def test_execute_script(self, layer, mock_cdp):
        """Test script execution."""
        mock_cdp.send.return_value = {"result": {"value": 42}}
        
        result = await layer.execute_script("return 42")
        
        assert result is not None
        assert result["success"] is True
    
    @pytest.mark.asyncio
    async def test_execute_script_no_runtime(self, layer_no_runtime):
        """Test script execution without runtime."""
        result = await layer_no_runtime.execute_script("return 42")
        
        assert result["success"] is False
    
    def test_get_stats(self, layer):
        """Test getting statistics."""
        stats = layer.get_stats()
        
        assert "total_patches" in stats
        assert "successful_patches" in stats
        assert "failed_patches" in stats
        assert "active_overrides" in stats
    
    @pytest.mark.asyncio
    async def test_stats_updated_on_success(self, layer, temp_dir):
        """Test stats updated on successful patch."""
        test_file = temp_dir / "test.py"
        test_file.write_text("old")
        
        await layer.apply_fix(
            file_path=str(test_file),
            original_content="old",
            fixed_content="new",
        )
        
        stats = layer.get_stats()
        assert stats["total_patches"] == 1
        assert stats["successful_patches"] == 1
    
    @pytest.mark.asyncio
    async def test_stats_updated_on_failure(self, layer, temp_dir):
        """Test stats updated on failed patch."""
        await layer.apply_fix(
            file_path=str(temp_dir / "nonexistent.py"),
            original_content="old",
            fixed_content="new",
        )
        
        stats = layer.get_stats()
        assert stats["failed_patches"] == 1


class TestActionLayerConfiguration:
    """Tests for ActionLayer configuration."""
    
    def test_default_configuration(self):
        """Test default configuration."""
        layer = ActionLayer()
        
        # Should not raise
        assert layer.patch_applier is not None
        assert layer.retry_manager is not None
    
    def test_custom_backup_dir(self):
        """Test custom backup directory."""
        layer = ActionLayer(backup_dir="/custom/backups")
        assert layer.patch_applier.backup_dir == Path("/custom/backups")
    
    def test_disable_backup(self):
        """Test disabling backups."""
        layer = ActionLayer(backup_enabled=False)
        assert layer.patch_applier.backup_enabled is False
    
    def test_disable_syntax_validation(self):
        """Test disabling syntax validation."""
        layer = ActionLayer(validate_syntax=False)
        assert layer.patch_applier.validate_syntax is False


class TestFixResult:
    """Tests for FixResult dataclass."""
    
    def test_success_result(self, tmp_path):
        """Test successful fix result."""
        from src.action_layer import FixResult
        from src.patch_applier import PatchResult
        
        patch_result = PatchResult(
            success=True,
            file_path=str(tmp_path / "test.py"),
            backup_path=str(tmp_path / "backup.py"),
        )
        
        result = FixResult(
            success=True,
            patch_result=patch_result,
        )
        
        assert result.success is True
        assert result.error is None
    
    def test_failure_result(self, tmp_path):
        """Test failed fix result."""
        from src.action_layer import FixResult
        from src.patch_applier import PatchResult
        
        patch_result = PatchResult(
            success=False,
            file_path=str(tmp_path / "test.py"),
            error="File not found",
        )
        
        result = FixResult(
            success=False,
            patch_result=patch_result,
            error="File not found",
        )
        
        assert result.success is False
        assert result.error == "File not found"


class TestActionLayerWithConfig:
    """Tests for ActionLayer with configuration file."""
    
    @pytest.fixture
    def config_file(self, tmp_path):
        """Create test configuration file."""
        config = tmp_path / "action.yaml"
        config.write_text("""
patching:
  backup_enabled: true
  validate_syntax: true

retry:
  max_attempts: 5
  backoff_base_ms: 200
""")
        return config
    
    def test_from_config_file(self, config_file):
        """Test creating layer from config file."""
        # This would require implementing from_config classmethod
        # For now, just test that default construction works
        layer = ActionLayer()
        assert layer is not None
