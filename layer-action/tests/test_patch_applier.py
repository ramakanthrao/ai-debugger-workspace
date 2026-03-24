"""Tests for patch applier."""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from src.patch_applier import PatchApplier, Patch, PatchResult


class TestPatch:
    """Tests for Patch dataclass."""
    
    def test_patch_defaults(self):
        """Test Patch default values."""
        patch = Patch(
            file_path="test.py",
            original_content="old",
            patched_content="new",
        )
        
        assert patch.file_path == "test.py"
        assert patch.original_content == "old"
        assert patch.patched_content == "new"
        assert patch.description == ""
        assert patch.line_start is None
        assert patch.line_end is None
    
    def test_patch_with_all_fields(self):
        """Test Patch with all fields."""
        patch = Patch(
            file_path="test.py",
            original_content="old",
            patched_content="new",
            description="Test patch",
            line_start=10,
            line_end=15,
        )
        
        assert patch.description == "Test patch"
        assert patch.line_start == 10
        assert patch.line_end == 15


class TestPatchResult:
    """Tests for PatchResult dataclass."""
    
    def test_success_result(self):
        """Test successful patch result."""
        result = PatchResult(
            success=True,
            file_path="test.py",
            backup_path="/backup/test.py",
            diff="@@ -1 +1 @@\n-old\n+new",
        )
        
        assert result.success is True
        assert result.backup_path == "/backup/test.py"
        assert result.error is None
    
    def test_failure_result(self):
        """Test failed patch result."""
        result = PatchResult(
            success=False,
            file_path="test.py",
            error="File not found",
        )
        
        assert result.success is False
        assert result.error == "File not found"


class TestPatchApplier:
    """Tests for PatchApplier class."""
    
    @pytest.fixture
    def temp_dir(self):
        """Create temporary directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)
    
    @pytest.fixture
    def applier(self, temp_dir):
        """Create PatchApplier with temp backup dir."""
        return PatchApplier(
            backup_dir=str(temp_dir / "backups"),
            backup_enabled=True,
            validate_syntax=True,
        )
    
    @pytest.mark.asyncio
    async def test_apply_success(self, applier, temp_dir):
        """Test successful patch application."""
        # Create test file
        test_file = temp_dir / "test.py"
        test_file.write_text("print('old')")
        
        patch = Patch(
            file_path=str(test_file),
            original_content="print('old')",
            patched_content="print('new')",
            description="Update print",
        )
        
        result = await applier.apply(patch)
        
        assert result.success is True
        assert result.backup_path is not None
        assert test_file.read_text() == "print('new')"
    
    @pytest.mark.asyncio
    async def test_apply_file_not_found(self, applier, temp_dir):
        """Test patch on non-existent file."""
        patch = Patch(
            file_path=str(temp_dir / "nonexistent.py"),
            original_content="old",
            patched_content="new",
        )
        
        result = await applier.apply(patch)
        
        assert result.success is False
        assert "File not found" in result.error
    
    @pytest.mark.asyncio
    async def test_apply_original_not_found(self, applier, temp_dir):
        """Test patch when original content doesn't match."""
        test_file = temp_dir / "test.py"
        test_file.write_text("different content")
        
        patch = Patch(
            file_path=str(test_file),
            original_content="not in file",
            patched_content="new",
        )
        
        result = await applier.apply(patch)
        
        assert result.success is False
        assert "Original content not found" in result.error
    
    @pytest.mark.asyncio
    async def test_apply_with_backup(self, applier, temp_dir):
        """Test that backup is created."""
        test_file = temp_dir / "test.py"
        original = "print('original')"
        test_file.write_text(original)
        
        patch = Patch(
            file_path=str(test_file),
            original_content="print('original')",
            patched_content="print('patched')",
        )
        
        result = await applier.apply(patch)
        
        assert result.success is True
        assert result.backup_path is not None
        
        # Verify backup content
        backup = Path(result.backup_path)
        assert backup.exists()
        assert backup.read_text() == original
    
    @pytest.mark.asyncio
    async def test_apply_without_backup(self, temp_dir):
        """Test patch without backup."""
        applier = PatchApplier(
            backup_dir=str(temp_dir / "backups"),
            backup_enabled=False,
        )
        
        test_file = temp_dir / "test.py"
        test_file.write_text("old")
        
        patch = Patch(
            file_path=str(test_file),
            original_content="old",
            patched_content="new",
        )
        
        result = await applier.apply(patch)
        
        assert result.success is True
        assert result.backup_path is None
    
    @pytest.mark.asyncio
    async def test_apply_python_syntax_validation(self, applier, temp_dir):
        """Test Python syntax validation."""
        test_file = temp_dir / "test.py"
        test_file.write_text("x = 1")
        
        # Invalid Python
        patch = Patch(
            file_path=str(test_file),
            original_content="x = 1",
            patched_content="x = = 1",  # Invalid syntax
        )
        
        result = await applier.apply(patch)
        
        assert result.success is False
        assert "Syntax validation failed" in result.error
    
    @pytest.mark.asyncio
    async def test_apply_generates_diff(self, applier, temp_dir):
        """Test diff generation."""
        test_file = temp_dir / "test.py"
        test_file.write_text("line1\nold_line\nline3")
        
        patch = Patch(
            file_path=str(test_file),
            original_content="old_line",
            patched_content="new_line",
        )
        
        result = await applier.apply(patch)
        
        assert result.success is True
        assert result.diff is not None
        assert "-old_line" in result.diff
        assert "+new_line" in result.diff
    
    @pytest.mark.asyncio
    async def test_rollback(self, applier, temp_dir):
        """Test patch rollback."""
        test_file = temp_dir / "test.py"
        original = "x = 'original'"
        test_file.write_text(original)
        
        patch = Patch(
            file_path=str(test_file),
            original_content="x = 'original'",
            patched_content="x = 'patched'",
        )
        
        result = await applier.apply(patch)
        assert result.success is True
        assert test_file.read_text() == "x = 'patched'"
        
        # Rollback
        success = await applier.rollback(result)
        
        assert success is True
        assert test_file.read_text() == original
    
    @pytest.mark.asyncio
    async def test_rollback_no_backup(self, applier):
        """Test rollback without backup."""
        result = PatchResult(
            success=True,
            file_path="test.py",
            backup_path=None,
        )
        
        success = await applier.rollback(result)
        
        assert success is False
    
    @pytest.mark.asyncio
    async def test_get_applied_patches(self, applier, temp_dir):
        """Test getting applied patches."""
        test_file = temp_dir / "test.py"
        test_file.write_text("old")
        
        patch = Patch(
            file_path=str(test_file),
            original_content="old",
            patched_content="new",
        )
        
        await applier.apply(patch)
        
        patches = applier.get_applied_patches()
        assert len(patches) == 1
        assert patches[0].success is True
    
    @pytest.mark.asyncio
    async def test_apply_multiple(self, applier, temp_dir):
        """Test applying multiple patches."""
        file1 = temp_dir / "test1.py"
        file2 = temp_dir / "test2.py"
        file1.write_text("old1")
        file2.write_text("old2")
        
        patches = [
            Patch(file_path=str(file1), original_content="old1", patched_content="new1"),
            Patch(file_path=str(file2), original_content="old2", patched_content="new2"),
        ]
        
        results = await applier.apply_multiple(patches)
        
        assert len(results) == 2
        assert all(r.success for r in results)


class TestPythonValidation:
    """Tests for Python syntax validation."""
    
    @pytest.fixture
    def applier(self):
        """Create applier with validation enabled."""
        return PatchApplier(validate_syntax=True)
    
    def test_valid_python(self, applier):
        """Test valid Python syntax."""
        code = """
def hello():
    return "world"
"""
        is_valid, error = applier._validate_python(code)
        assert is_valid is True
        assert error is None
    
    def test_invalid_python_syntax(self, applier):
        """Test invalid Python syntax."""
        code = "def hello(\n    return"
        is_valid, error = applier._validate_python(code)
        assert is_valid is False
        assert error is not None


class TestJavaScriptValidation:
    """Tests for JavaScript syntax validation."""
    
    @pytest.fixture
    def applier(self):
        """Create applier with validation enabled."""
        return PatchApplier(validate_syntax=True)
    
    def test_valid_javascript(self, applier):
        """Test valid JavaScript syntax."""
        code = """
function hello() {
    return "world";
}
"""
        is_valid, error = applier._validate_javascript(code)
        assert is_valid is True
        assert error is None
    
    def test_unbalanced_brackets(self, applier):
        """Test unbalanced brackets."""
        code = "function hello() { return 'world';"
        is_valid, error = applier._validate_javascript(code)
        assert is_valid is False
        assert "bracket" in error.lower()
    
    def test_handles_strings_with_brackets(self, applier):
        """Test that brackets in strings are ignored."""
        code = """
var s = "{not a bracket}";
"""
        is_valid, error = applier._validate_javascript(code)
        assert is_valid is True
