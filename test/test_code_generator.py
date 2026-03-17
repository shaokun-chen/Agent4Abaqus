#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CodeGenerator 单元测试
"""

import sys
import json
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock, mock_open

import pytest

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class TestCodeGeneratorInit:
    """CodeGenerator 初始化测试"""

    def test_init_with_api_key(self):
        """测试使用 API Key 初始化"""
        with patch('agent.code_generator.OpenAI') as mock_openai:
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_planner_system_prompt.return_value = "test prompt"
                mock_config.get_code_requirements_prompt.return_value = "requirements"
                mock_config.get_model.return_value = "test-model"
                mock_config.get_temperature.return_value = 0.7
                mock_config.get_max_tokens.return_value = 2000
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_extra_body.return_value = {}
                
                from agent.code_generator import CodeGenerator
                
                generator = CodeGenerator(api_key="my-key")
                
                assert generator.api_key == "my-key"

    def test_init_uses_config(self):
        """测试使用配置中的参数"""
        with patch('agent.code_generator.OpenAI') as mock_openai:
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_planner_system_prompt.return_value = "system prompt"
                mock_config.get_code_requirements_prompt.return_value = "requirements"
                mock_config.get_model.return_value = "deepseek-chat"
                mock_config.get_temperature.return_value = 0.5
                mock_config.get_max_tokens.return_value = 4000
                mock_config.get_base_url.return_value = "https://api.deepseek.com"
                mock_config.get_extra_body.return_value = {}
                
                from agent.code_generator import CodeGenerator
                
                generator = CodeGenerator(api_key="test-key")
                
                assert generator.model == "deepseek-chat"


class TestCodeGeneratorModelScript:
    """模型脚本生成测试"""

    @pytest.fixture
    def generator(self):
        """创建 CodeGenerator 实例"""
        with patch('agent.code_generator.OpenAI') as mock_openai:
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_planner_system_prompt.return_value = "system prompt"
                mock_config.get_code_requirements_prompt.return_value = "requirements"
                mock_config.get_model.return_value = "test-model"
                mock_config.get_temperature.return_value = 0.7
                mock_config.get_max_tokens.return_value = 2000
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_extra_body.return_value = {}
                
                from agent.code_generator import CodeGenerator
                return CodeGenerator(api_key="test-key")

    def test_generate_model_script_basic(self, generator):
        """测试生成基础模型脚本"""
        task_plan = {
            "model_name": "TestModel",
            "part": [{"type": "beam", "name": "BeamPart"}],
            "property": {
                "material": [{"name": "Steel"}],
                "section": [{"type": "beam", "name": "BeamSection"}],
                "assign": [{"part": "BeamPart", "section": "BeamSection"}]
            },
            "assembly": {"instances": []},
            "step": {"name": "Step-1"},
            "load": {"boundary_conditions": [], "loads": []},
            "mesh": {"size": 0.1}
        }
        
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "from abaqus import *\nmdb.Model(name='TestModel')"
        
        generator.client.chat.completions.create = Mock(return_value=mock_response)
        
        result = generator.generate_model_script(task_plan)
        
        assert "TestModel" in result
        assert "mdb.Model" in result

    def test_generate_model_script_with_error_context(self, generator):
        """测试带错误上下文的脚本生成"""
        task_plan = {"model_name": "TestModel"}
        
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "# Generated with error recovery\nfrom abaqus import *"
        
        generator.client.chat.completions.create = Mock(return_value=mock_response)
        
        result = generator.generate_model_script(
            task_plan,
            previous_error="Some error occurred",
            previous_script="old code"
        )
        
        assert "from abaqus import *" in result


class TestCodeGeneratorErrorDetection:
    """错误阶段检测测试"""

    @pytest.fixture
    def generator(self):
        """创建 CodeGenerator 实例"""
        with patch('agent.code_generator.OpenAI'):
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_planner_system_prompt.return_value = "test"
                mock_config.get_code_requirements_prompt.return_value = "test"
                mock_config.get_model.return_value = "test"
                mock_config.get_temperature.return_value = 0.7
                mock_config.get_max_tokens.return_value = 2000
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_extra_body.return_value = {}
                
                from agent.code_generator import CodeGenerator
                return CodeGenerator(api_key="test-key")

    def test_detect_job_keywords(self, generator):
        """测试 job 关键词检测"""
        test_cases = [
            ("Job submit failed", "job"),
            ("waitForCompletion error", "job"),
            ("job.inp not found", "job"),
            ("mdb.jobs['Job'].submit()", "job"),
        ]
        
        for error_msg, expected_stage in test_cases:
            result = generator._detect_error_stage(error_msg)
            assert result == expected_stage, f"Failed for: {error_msg}"

    def test_detect_mesh_keywords(self, generator):
        """测试 mesh 关键词检测"""
        test_cases = [
            ("mesh generation failed", "mesh"),
            ("setMeshControls error", "mesh"),
            ("element type not found", "mesh"),
            ("seed failed", "mesh"),
        ]
        
        for error_msg, expected_stage in test_cases:
            result = generator._detect_error_stage(error_msg)
            assert result == expected_stage, f"Failed for: {error_msg}"

    def test_detect_load_keywords(self, generator):
        """测试 load 关键词检测"""
        test_cases = [
            ("Pressure load error", "load"),
            ("Boundary condition failed", "load"),
            ("EncastreBC error", "load"),
            ("DisplacementBC failed", "load"),
        ]
        
        for error_msg, expected_stage in test_cases:
            result = generator._detect_error_stage(error_msg)
            assert result == expected_stage, f"Failed for: {error_msg}"

    def test_detect_step_keywords(self, generator):
        """测试 step 关键词检测"""
        test_cases = [
            ("Step creation failed", "step"),
            ("StaticStep error", "step"),
            ("output request error", "step"),
            ("fieldOutputRequests failed", "step"),
        ]
        
        for error_msg, expected_stage in test_cases:
            result = generator._detect_error_stage(error_msg)
            assert result == expected_stage, f"Failed for: {error_msg}"

    def test_detect_assembly_keywords(self, generator):
        """测试 assembly 关键词检测"""
        test_cases = [
            ("Assembly error", "assembly"),
            ("Instance not found", "assembly"),
            ("RootAssembly failed", "assembly"),
        ]
        
        for error_msg, expected_stage in test_cases:
            result = generator._detect_error_stage(error_msg)
            assert result == expected_stage, f"Failed for: {error_msg}"

    def test_detect_property_keywords(self, generator):
        """测试 property 关键词检测"""
        test_cases = [
            ("Material error", "property"),
            ("Section assignment failed", "property"),
            ("homogeneous section error", "property"),
        ]
        
        for error_msg, expected_stage in test_cases:
            result = generator._detect_error_stage(error_msg)
            assert result == expected_stage, f"Failed for: {error_msg}"

    def test_detect_part_keywords(self, generator):
        """测试 part 关键词检测"""
        test_cases = [
            ("Sketch error", "part"),
            ("Extrude failed", "part"),
            ("geometry error", "part"),
            ("revolve failed", "part"),
        ]
        
        for error_msg, expected_stage in test_cases:
            result = generator._detect_error_stage(error_msg)
            assert result == expected_stage, f"Failed for: {error_msg}"

    def test_priority_order(self, generator):
        """测试优先级顺序"""
        test_cases = [
            ("mesh job submit", "job"),
            ("load mesh waitForCompletion", "job"),
            ("step load error", "load"),
            ("assembly step failed", "step"),
        ]
        
        for error_msg, expected_stage in test_cases:
            result = generator._detect_error_stage(error_msg)
            assert result == expected_stage, f"Failed for: {error_msg}"

    def test_no_keywords_returns_empty(self, generator):
        """测试无关键词时返回空"""
        result = generator._detect_error_stage("Some random error")
        assert result == ""


class TestCodeGeneratorLoadSkills:
    """技能加载测试"""

    @pytest.fixture
    def generator(self):
        """创建 CodeGenerator 实例"""
        with patch('agent.code_generator.OpenAI'):
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_planner_system_prompt.return_value = "test"
                mock_config.get_code_requirements_prompt.return_value = "test"
                mock_config.get_model.return_value = "test"
                mock_config.get_temperature.return_value = 0.7
                mock_config.get_max_tokens.return_value = 2000
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_extra_body.return_value = {}
                
                from agent.code_generator import CodeGenerator
                return CodeGenerator(api_key="test-key")

    def test_load_skills_file(self, generator):
        """测试加载技能文件"""
        skills = generator._load_skills()
        
        assert skills is not None
        assert isinstance(skills, str)

    def test_load_stage_skills(self, generator):
        """测试加载阶段技能文件"""
        stage_skills = generator._load_stage_skills("job")
        
        assert stage_skills is not None
        assert isinstance(stage_skills, str)


class TestCodeGeneratorJobScript:
    """作业脚本生成测试"""

    @pytest.fixture
    def generator(self):
        """创建 CodeGenerator 实例"""
        with patch('agent.code_generator.OpenAI'):
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_planner_system_prompt.return_value = "test"
                mock_config.get_code_requirements_prompt.return_value = "test"
                mock_config.get_model.return_value = "test"
                mock_config.get_temperature.return_value = 0.7
                mock_config.get_max_tokens.return_value = 2000
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_extra_body.return_value = {}
                
                from agent.code_generator import CodeGenerator
                return CodeGenerator(api_key="test-key")

    def test_generate_job_script_model_name(self, generator):
        """测试作业脚本包含模型名称"""
        script = generator.generate_job_script("MyModel")
        
        assert "MyModel" in script

    def test_generate_job_script_job_name(self, generator):
        """测试作业脚本包含作业名称"""
        script = generator.generate_job_script("MyModel", "CustomJob")
        
        assert "CustomJob" in script

    def test_generate_job_script_default_job_name(self, generator):
        """测试默认作业名称"""
        script = generator.generate_job_script("TestModel")
        
        assert "Job-TestModel" in script

    def test_generate_job_script_contains_job_creation(self, generator):
        """测试作业脚本包含作业创建"""
        script = generator.generate_job_script("Model1")
        
        assert "mdb.Job" in script

    def test_generate_job_script_contains_submit(self, generator):
        """测试作业脚本包含提交"""
        script = generator.generate_job_script("Model1")
        
        assert "submit" in script

    def test_generate_job_script_contains_wait(self, generator):
        """测试作业脚本包含等待完成"""
        script = generator.generate_job_script("Model1")
        
        assert "waitForCompletion" in script


class TestCodeGeneratorModularScripts:
    """模块化脚本生成测试"""

    @pytest.fixture
    def generator(self):
        """创建 CodeGenerator 实例"""
        with patch('agent.code_generator.OpenAI'):
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_planner_system_prompt.return_value = "test"
                mock_config.get_code_requirements_prompt.return_value = "test"
                mock_config.get_model.return_value = "test"
                mock_config.get_temperature.return_value = 0.7
                mock_config.get_max_tokens.return_value = 2000
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_extra_body.return_value = {}
                
                from agent.code_generator import CodeGenerator
                return CodeGenerator(api_key="test-key")

    def test_generate_modular_scripts_returns_dict(self, generator):
        """测试模块化脚本返回字典"""
        task_plan = {
            "model_name": "TestModel",
            "part": [{"name": "Part1"}],
            "property": {
                "material": [{"name": "Steel"}],
                "section": [{"type": "solid", "name": "SolidSection"}],
                "assign": [{"part": "Part1", "section": "SolidSection"}]
            },
            "assembly": {"instances": []},
            "step": {"name": "Step1"},
            "load": {"boundary_conditions": [], "loads": []},
            "mesh": {"size": 0.1}
        }
        
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "from abaqus import *"
        
        generator.client.chat.completions.create = Mock(return_value=mock_response)
        
        result = generator.generate_modular_scripts(task_plan)
        
        assert isinstance(result, dict)


class TestCodeGeneratorModuleScript:
    """单个模块脚本生成测试"""

    @pytest.fixture
    def generator(self):
        """创建 CodeGenerator 实例"""
        with patch('agent.code_generator.OpenAI'):
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_planner_system_prompt.return_value = "test"
                mock_config.get_code_requirements_prompt.return_value = "test"
                mock_config.get_model.return_value = "test"
                mock_config.get_temperature.return_value = 0.7
                mock_config.get_max_tokens.return_value = 2000
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_extra_body.return_value = {}
                
                from agent.code_generator import CodeGenerator
                return CodeGenerator(api_key="test-key")

    def test_generate_module_script_part(self, generator):
        """测试生成 Part 模块脚本"""
        task_plan = {
            "model_name": "TestModel",
            "part": [{"type": "beam", "name": "BeamPart"}]
        }
        
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "from abaqus import *\nmdb.Model(name='TestModel')"
        
        generator.client.chat.completions.create = Mock(return_value=mock_response)
        
        result = generator.generate_module_script(task_plan, "part")
        
        assert "TestModel" in result

    def test_generate_module_script_property(self, generator):
        """测试生成 Property 模块脚本"""
        task_plan = {
            "model_name": "TestModel",
            "property": {"material": {"name": "Steel"}}
        }
        
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "from abaqus import *"
        
        generator.client.chat.completions.create = Mock(return_value=mock_response)
        
        result = generator.generate_module_script(task_plan, "property")
        
        assert generator.client.chat.completions.create.called


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
