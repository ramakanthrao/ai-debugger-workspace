"""Tests for Script Generator."""

import pytest
from pathlib import Path
import tempfile
from src.step_parser import StepType, ParsedStep
from src.jira_parser import JiraIssue
from src.generator import ScriptGenerator, GeneratorConfig, GeneratedScript


class TestGeneratorConfig:
    """Tests for GeneratorConfig."""
    
    def test_defaults(self):
        """Test default configuration."""
        config = GeneratorConfig()
        
        assert config.output_directory == "./generated-tests"
        assert config.check_syntax is True
        assert config.use_llm_enhancement is True
    
    def test_to_dict(self):
        """Test conversion to dictionary."""
        config = GeneratorConfig(output_directory="/custom/path")
        result = config.to_dict()
        
        assert result["output_directory"] == "/custom/path"
    
    def test_from_dict(self):
        """Test creation from dictionary."""
        data = {
            "output_directory": "/tmp/tests",
            "check_syntax": False,
        }
        config = GeneratorConfig.from_dict(data)
        
        assert config.output_directory == "/tmp/tests"
        assert config.check_syntax is False


class TestGeneratedScript:
    """Tests for GeneratedScript."""
    
    def test_is_valid_no_errors(self):
        """Test is_valid with no errors."""
        result = GeneratedScript(
            issue_key="BUG-123",
            content="test content",
            steps_count=5,
            unknown_steps_count=0,
            parsed_steps=[],
            source="test",
            timestamp="2024-01-01",
            validation_errors=[],
        )
        
        assert result.is_valid is True
    
    def test_is_valid_with_errors(self):
        """Test is_valid with errors."""
        result = GeneratedScript(
            issue_key="BUG-123",
            content="test content",
            steps_count=5,
            unknown_steps_count=0,
            parsed_steps=[],
            source="test",
            timestamp="2024-01-01",
            validation_errors=["Error 1"],
        )
        
        assert result.is_valid is False
    
    def test_confidence_all_known(self):
        """Test confidence with all known steps."""
        result = GeneratedScript(
            issue_key="BUG-123",
            content="test",
            steps_count=10,
            unknown_steps_count=0,
            parsed_steps=[],
            source="test",
            timestamp="2024-01-01",
        )
        
        assert result.confidence == 1.0
    
    def test_confidence_some_unknown(self):
        """Test confidence with some unknown steps."""
        result = GeneratedScript(
            issue_key="BUG-123",
            content="test",
            steps_count=10,
            unknown_steps_count=2,
            parsed_steps=[],
            source="test",
            timestamp="2024-01-01",
        )
        
        assert result.confidence == 0.8
    
    def test_confidence_zero_steps(self):
        """Test confidence with zero steps."""
        result = GeneratedScript(
            issue_key="BUG-123",
            content="test",
            steps_count=0,
            unknown_steps_count=0,
            parsed_steps=[],
            source="test",
            timestamp="2024-01-01",
        )
        
        assert result.confidence == 0.0
    
    def test_to_dict(self):
        """Test conversion to dictionary."""
        result = GeneratedScript(
            issue_key="BUG-123",
            content="test",
            steps_count=5,
            unknown_steps_count=1,
            parsed_steps=[],
            source="manual",
            timestamp="2024-01-01",
        )
        
        data = result.to_dict()
        
        assert data["issue_key"] == "BUG-123"
        assert data["steps_count"] == 5
        assert data["source"] == "manual"
        assert "confidence" in data


class TestScriptGenerator:
    """Tests for ScriptGenerator."""
    
    @pytest.fixture
    def generator(self):
        """Create script generator."""
        return ScriptGenerator()
    
    @pytest.fixture
    def generator_no_validation(self):
        """Create generator without validation."""
        config = GeneratorConfig(check_syntax=False)
        return ScriptGenerator(config=config)
    
    async def test_generate_from_steps_basic(self, generator):
        """Test basic generation from steps."""
        steps_text = """1. Go to https://example.com
2. Click on Login button
3. Enter 'test@email.com' in the email field
4. Press Enter"""
        
        result = await generator.generate_from_steps(
            steps_text=steps_text,
            issue_key="BUG-001",
        )
        
        assert result.issue_key == "BUG-001"
        assert result.steps_count == 4
        assert "page.goto" in result.content
        assert "page.click" in result.content
    
    async def test_generate_from_steps_empty(self, generator):
        """Test generation from empty steps."""
        result = await generator.generate_from_steps(
            steps_text="",
            issue_key="BUG-002",
        )
        
        assert result.steps_count == 0
        assert result.confidence == 0.0
    
    async def test_generate_from_steps_with_unknown(self, generator):
        """Test generation with unknown steps."""
        steps_text = """1. Go to https://example.com
2. Do something magical
3. Click Login"""
        
        result = await generator.generate_from_steps(
            steps_text=steps_text,
            issue_key="BUG-003",
        )
        
        assert result.unknown_steps_count >= 1
        assert result.confidence < 1.0
    
    async def test_generate_from_json(self, generator):
        """Test generation from JSON data."""
        bug_data = {
            "id": "BUG-004",
            "summary": "Login fails",
            "steps": [
                "Go to https://example.com",
                "Click Login",
            ],
        }
        
        result = await generator.generate_from_json(bug_data)
        
        assert result.issue_key == "BUG-004"
        assert result.source == "JSON"
    
    async def test_generate_from_issue(self, generator):
        """Test generation from JiraIssue."""
        issue = JiraIssue(
            key="BUG-005",
            summary="Button broken",
            description="The button is broken",
            steps_to_reproduce="1. Click button",
            expected_result="Should work",
            actual_result="Fails",
            environment="Chrome",
            priority="High",
            status="Open",
        )
        
        result = await generator.generate_from_issue(issue)
        
        assert result.issue_key == "BUG-005"
        assert result.source == "JIRA"
    
    async def test_script_has_required_imports(self, generator):
        """Test that generated script has imports."""
        result = await generator.generate_from_steps(
            steps_text="Go to https://example.com",
            issue_key="BUG-006",
        )
        
        assert "require('@playwright/test')" in result.content
    
    async def test_script_has_test_definition(self, generator):
        """Test that generated script has test definition."""
        result = await generator.generate_from_steps(
            steps_text="Go to https://example.com",
            issue_key="BUG-007",
        )
        
        assert "test(" in result.content
        assert "async ({ page })" in result.content
    
    async def test_script_has_metadata(self, generator):
        """Test that generated script has metadata."""
        result = await generator.generate_from_steps(
            steps_text="Go to https://example.com",
            issue_key="BUG-008",
        )
        
        assert "BUG-008" in result.content
        assert "Generated:" in result.content
    
    async def test_save_script(self, generator):
        """Test saving script to file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = await generator.generate_from_steps(
                steps_text="Go to https://example.com",
                issue_key="BUG-009",
            )
            
            file_path = await generator.save_script(result, output_dir=tmpdir)
            
            assert Path(file_path).exists()
            assert "bug_009" in file_path.lower()
            assert file_path.endswith(".spec.js")
    
    async def test_save_script_content(self, generator):
        """Test saved script content."""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = await generator.generate_from_steps(
                steps_text="Go to https://example.com",
                issue_key="BUG-010",
            )
            
            file_path = await generator.save_script(result, output_dir=tmpdir)
            
            content = Path(file_path).read_text()
            assert content == result.content
    
    async def test_validation_catches_errors(self, generator):
        """Test that validation catches syntax errors."""
        # This would normally need a malformed template
        # For now, test that validation runs
        result = await generator.generate_from_steps(
            steps_text="Go to https://example.com",
            issue_key="BUG-011",
        )
        
        # Default template should pass validation
        assert result.is_valid
    
    async def test_validation_catches_todo_comments(self, generator):
        """Test that validation catches TODO comments."""
        result = await generator.generate_from_steps(
            steps_text="Do something magical",
            issue_key="BUG-012",
        )
        
        # Unknown step generates TODO, which is a validation warning
        assert any("TODO" in e for e in result.validation_errors)
    
    async def test_generate_without_jira_client(self, generator):
        """Test that generate_from_jira fails without client."""
        with pytest.raises(ValueError, match="JIRA client not configured"):
            await generator.generate_from_jira("BUG-013")
    
    def test_set_template(self, generator):
        """Test setting custom template."""
        custom_template = "// Custom\ntest('{test_name}', () => {{\n{steps}\n}});"
        generator.set_template(custom_template)
        
        # Should be able to generate with new template
        # Note: This test just verifies no error
    
    def test_add_step_pattern(self, generator):
        """Test adding step pattern."""
        generator.add_step_pattern(StepType.CLICK, r"push\s+(.+)")
        
        # Pattern should be added to step parser
        supported = generator.step_parser.get_supported_step_types()
        assert StepType.CLICK in supported
    
    def test_config_property(self, generator):
        """Test accessing config property."""
        assert generator.config is not None
        assert isinstance(generator.config, GeneratorConfig)
    
    def test_step_parser_property(self, generator):
        """Test accessing step parser."""
        assert generator.step_parser is not None
    
    def test_builder_property(self, generator):
        """Test accessing builder."""
        assert generator.builder is not None
    
    async def test_generate_with_summary(self, generator):
        """Test that summary is included."""
        result = await generator.generate_from_steps(
            steps_text="Click button",
            issue_key="BUG-014",
            summary="This is a test bug",
        )
        
        assert "This is a test" in result.content


class TestScriptGeneratorIntegration:
    """Integration tests for full workflow."""
    
    async def test_full_workflow(self):
        """Test complete generation workflow."""
        # Create generator
        generator = ScriptGenerator()
        
        # Sample bug report
        steps_text = """Steps to reproduce:
1. Go to https://app.example.com/login
2. Enter 'test@example.com' in the email field
3. Enter 'password123' in the password field  
4. Click the Login button
5. Wait for the dashboard to load
6. Verify that 'Welcome' is displayed"""
        
        # Generate script
        result = await generator.generate_from_steps(
            steps_text=steps_text,
            issue_key="BUG-100",
            source="integration-test",
            summary="Login flow test",
        )
        
        # Verify result
        assert result.steps_count >= 5
        assert result.confidence >= 0.8
        
        # Verify content
        assert "page.goto" in result.content
        assert "page.fill" in result.content
        assert "page.click" in result.content
        assert "expect" in result.content
    
    async def test_workflow_with_save(self):
        """Test workflow with save."""
        with tempfile.TemporaryDirectory() as tmpdir:
            generator = ScriptGenerator(
                config=GeneratorConfig(output_directory=tmpdir)
            )
            
            result = await generator.generate_from_steps(
                steps_text="Go to https://example.com",
                issue_key="BUG-101",
            )
            
            file_path = await generator.save_script(result)
            
            assert Path(file_path).exists()
            assert result.file_path == file_path
