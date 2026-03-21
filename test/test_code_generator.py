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


class TestGetRequiredModules:
    """get_required_modules 函数测试"""

    def test_basic_modules(self):
        """测试基础模块列表"""
        from agent.code_generator import get_required_modules

        task_plan = {
            "part": [{"type": "solid"}],
            "property": {},
            "assembly": {},
            "step": {},
            "load": {},
            "mesh": {},
            "job": {}
        }

        result = get_required_modules(task_plan)
        assert "part" in result
        assert "property" in result
        assert "assembly" in result
        assert "step" in result
        assert "load" in result
        assert "mesh" in result

    def test_interaction_module_added(self):
        """测试交互模块添加"""
        from agent.code_generator import get_required_modules

        task_plan = {
            "part": {},
            "property": {},
            "assembly": {},
            "step": {},
            "interaction": {"needed": True},
            "load": {},
            "mesh": {},
            "job": {}
        }

        result = get_required_modules(task_plan)
        assert "interaction" in result

    def test_optimization_module_added(self):
        """测试优化模块添加"""
        from agent.code_generator import get_required_modules

        task_plan = {
            "part": {},
            "property": {},
            "assembly": {},
            "step": {},
            "load": {},
            "mesh": {},
            "optimization": {"needed": True},
            "job": {}
        }

        result = get_required_modules(task_plan)
        assert "optimization" in result


class TestCodeGeneratorInit:
    """CodeGenerator 初始化测试"""

    def test_init_with_api_key(self):
        """测试使用 API Key 初始化"""
        with patch('agent.code_generator.OpenAI') as mock_openai:
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_api_key.return_value = "test-key"
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_model.return_value = "test-model"

                from agent.code_generator import CodeGenerator

                generator = CodeGenerator(api_key="my-key")

                assert generator.api_key == "my-key"

    def test_init_uses_config(self):
        """测试使用配置中的参数"""
        with patch('agent.code_generator.OpenAI'):
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_api_key.return_value = "test-key"
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_model.return_value = "deepseek-chat"

                from agent.code_generator import CodeGenerator

                generator = CodeGenerator()

                assert generator.model == "deepseek-chat"


class TestCodeGeneratorLoadSkills:
    """加载技能文件测试"""

    @pytest.fixture
    def generator(self):
        """创建 CodeGenerator 实例"""
        with patch('agent.code_generator.OpenAI'):
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_api_key.return_value = "test-key"
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_model.return_value = "test-model"
                mock_config.get_planner_system_prompt.return_value = "test prompt"
                mock_config.get_code_requirements_prompt.return_value = "requirements"
                mock_config.get_extra_body.return_value = {}

                from agent.code_generator import CodeGenerator
                return CodeGenerator(api_key="test-key")

    def test_load_skills_files(self, generator):
        """测试加载技能文件"""
        generator._skills_loaded = False
        generator._skills_content = None

        skills = generator._load_skills()
        assert isinstance(skills, str)
        assert len(skills) > 0


class TestCodeGeneratorModuleScript:
    """模块脚本生成测试"""

    @pytest.fixture
    def generator(self):
        """创建 CodeGenerator 实例"""
        with patch('agent.code_generator.OpenAI'):
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_api_key.return_value = "test-key"
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_model.return_value = "test-model"
                mock_config.get_planner_system_prompt.return_value = "test prompt"
                mock_config.get_code_requirements_prompt.return_value = "requirements"
                mock_config.get_extra_body.return_value = {}

                from agent.code_generator import CodeGenerator
                return CodeGenerator(api_key="test-key")

    def test_generate_module_script_part(self, generator):
        """测试生成 part 模块脚本"""
        task_plan = {
            "model_name": "TestModel",
            "part": [
                {"type": "solid", "name": "Part-1", "geometry": {"shape": "box", "dimensions": {"length": 10, "width": 5, "height": 2}}}
            ],
            "property": {},
            "assembly": {},
            "step": {},
            "load": {},
            "mesh": {},
            "job": {}
        }

        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = """```python
from abaqus import *
from abaqusConstants import *

mdb.models['TestModel'].Part(name='Part-1', dimensionality=THREE_D, type=DEFORMABLE_BODY)
```"""

        generator.client.chat.completions.create = Mock(return_value=mock_response)

        result = generator.generate_module_script(
            task_plan,
            module="part",
            working_dir=str(project_root / "workspace" / "test"),
            cae_file=None,
            cae_filename="TestModel"
        )

        assert "from abaqus import *" in result
        assert "TestModel" in result

    def test_generate_module_script_with_naming_convention(self, generator):
        """测试生成脚本时遵循命名规范"""
        task_plan = {
            "model_name": "BeamModel",
            "part": [
                {"type": "solid", "name": "Beam", "geometry": {"shape": "box", "dimensions": {"length": 10, "width": 0.2, "height": 0.4}}}
            ],
            "property": {},
            "assembly": {},
            "step": {},
            "load": {},
            "mesh": {},
            "job": {}
        }

        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = """```python
from abaqus import *
from abaqusConstants import *

mdb.models['BeamModel'].Part(name='Beam', ...)
```"""

        generator.client.chat.completions.create = Mock(return_value=mock_response)

        result = generator.generate_module_script(
            task_plan,
            module="part",
            working_dir=str(project_root / "workspace" / "test"),
            cae_file=None,
            cae_filename="BeamModel"
        )

        assert "BeamModel" in result
        assert "CRITICAL NAMING CONVENTION" in result or "mdb.models['BeamModel']" in result


class TestCodeGeneratorErrorDetection:
    """错误阶段检测测试"""

    @pytest.fixture
    def generator(self):
        """创建 CodeGenerator 实例"""
        with patch('agent.code_generator.OpenAI'):
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_api_key.return_value = "test-key"
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_model.return_value = "test-model"
                mock_config.get_planner_system_prompt.return_value = "test"
                mock_config.get_code_requirements_prompt.return_value = "test"
                mock_config.get_extra_body.return_value = {}

                from agent.code_generator import CodeGenerator
                return CodeGenerator(api_key="test-key")

    def test_detect_job_keywords(self, generator):
        """测试 job 关键词检测"""
        test_cases = [
            ("Job submit failed", "job"),
            ("waitForCompletion error", "job"),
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
            ("Some regions cannot be Mapped", "mesh"),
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
        ]

        for error_msg, expected_stage in test_cases:
            result = generator._detect_error_stage(error_msg)
            assert result == expected_stage, f"Failed for: {error_msg}"

    def test_detect_step_keywords(self, generator):
        """测试 step 关键词检测"""
        test_cases = [
            ("Step creation failed", "step"),
            ("StaticStep error", "step"),
            ("fieldOutputRequests failed", "step"),
        ]

        for error_msg, expected_stage in test_cases:
            result = generator._detect_error_stage(error_msg)
            assert result == expected_stage, f"Failed for: {error_msg}"

    def test_detect_part_keywords(self, generator):
        """测试 part 关键词检测"""
        test_cases = [
            ("Part creation failed", "part"),
            ("InvalidSketchGeometry", "part"),
        ]

        for error_msg, expected_stage in test_cases:
            result = generator._detect_error_stage(error_msg)
            assert result == expected_stage, f"Failed for: {error_msg}"

    def test_detect_property_keywords(self, generator):
        """测试 property 关键词检测"""
        test_cases = [
            ("Material creation failed", "property"),
            ("SectionAssignment error", "property"),
        ]

        for error_msg, expected_stage in test_cases:
            result = generator._detect_error_stage(error_msg)
            assert result == expected_stage, f"Failed for: {error_msg}"


class TestCodeGeneratorCommonErrors:
    """常见错误搜索测试"""

    @pytest.fixture
    def generator(self):
        """创建 CodeGenerator 实例"""
        with patch('agent.code_generator.OpenAI'):
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_api_key.return_value = "test-key"
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_model.return_value = "test-model"
                mock_config.get_planner_system_prompt.return_value = "test"
                mock_config.get_code_requirements_prompt.return_value = "test"
                mock_config.get_extra_body.return_value = {}

                from agent.code_generator import CodeGenerator
                return CodeGenerator(api_key="test-key")

    def test_search_common_errors_mesh_mapping(self, generator):
        """测试搜索网格映射错误"""
        error = "Some regions cannot be Mapped"
        result = generator.search_common_errors(error)

        assert isinstance(result, str)
        assert len(result) > 0
        assert "technique" in result or "setMeshControls" in result

    def test_search_common_errors_elemtype(self, generator):
        """测试搜索 ElemType 错误"""
        error = "NameError: name 'ElemType' is not defined"
        result = generator.search_common_errors(error)

        assert isinstance(result, str)
        assert "ElemType" in result or "mesh" in result

    def test_search_common_errors_region(self, generator):
        """测试搜索 Region 错误"""
        error = "TypeError: region; found GeomSequence, expecting Region"
        result = generator.search_common_errors(error)

        assert isinstance(result, str)
        assert "Set" in result or "getByBoundingBox" in result


class TestCodeGeneratorUnifiedScript:
    """统一脚本生成测试"""

    @pytest.fixture
    def generator(self):
        """创建 CodeGenerator 实例"""
        with patch('agent.code_generator.OpenAI'):
            with patch('agent.code_generator.config') as mock_config:
                mock_config.get_api_key.return_value = "test-key"
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_model.return_value = "test-model"
                mock_config.get_planner_system_prompt.return_value = "test"
                mock_config.get_code_requirements_prompt.return_value = "test"
                mock_config.get_extra_body.return_value = {}

                from agent.code_generator import CodeGenerator
                return CodeGenerator(api_key="test-key")

    def test_generate_model_script_basic(self, generator):
        """测试生成基础模型脚本"""
        task_plan = {
            "model_name": "TestModel",
            "part": [
                {"type": "solid", "name": "Part-1", "geometry": {"shape": "box", "dimensions": {"length": 10, "width": 5, "height": 2}}}
            ],
            "property": {
                "materials": [{"name": "Steel", "type": "elastic", "properties": {"E": 2.1e11, "nu": 0.3}}],
                "section": [{"type": "solid", "name": "SteelSection"}],
                "assign": [{"part": "Part-1", "section": "SteelSection"}]
            },
            "assembly": {"instances": []},
            "step": [{"name": "Step-1", "type": "static"}],
            "load": {"boundary_conditions": [], "loads": []},
            "mesh": {"size": 0.5},
            "job": {"name": "Job-1"}
        }

        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = """```python
from abaqus import *
from abaqusConstants import *

mdb.Model(name='TestModel')
```"""

        generator.client.chat.completions.create = Mock(return_value=mock_response)

        result = generator.generate_model_script(task_plan)

        assert "from abaqus import *" in result
        assert "TestModel" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
