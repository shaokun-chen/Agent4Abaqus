#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Planner 单元测试
"""

import sys
import json
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

import pytest

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class TestPlannerInit:
    """Planner 初始化测试"""

    def test_init_with_api_key(self):
        """测试使用 API Key 初始化"""
        with patch('agent.planner.OpenAI') as mock_openai:
            with patch('agent.planner.config') as mock_config:
                mock_config.get_api_key.return_value = "test-key"
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_model.return_value = "test-model"

                from agent.planner import Planner

                planner = Planner(api_key="my-key")

                assert planner.api_key == "my-key"
                mock_config.get_api_key.assert_not_called()

    def test_init_without_api_key(self):
        """测试使用配置中的 API Key 初始化"""
        with patch('agent.planner.OpenAI') as mock_openai:
            with patch('agent.planner.config') as mock_config:
                mock_config.get_api_key.return_value = "config-key"
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_model.return_value = "test-model"

                from agent.planner import Planner

                planner = Planner()

                assert planner.api_key == "config-key"


class TestPlannerAnalyzeRequirement:
    """分析需求功能测试"""

    @pytest.fixture
    def planner_with_mock(self):
        """创建带 Mock 的 Planner 实例"""
        with patch('agent.planner.OpenAI'):
            with patch('agent.planner.config') as mock_config:
                mock_config.get_api_key.return_value = "test-key"
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_model.return_value = "test-model"
                mock_config.get_planner_system_prompt.return_value = "You are a planner"
                mock_config.get_extra_body.return_value = {}

                from agent.planner import Planner
                return Planner(api_key="test-key")

    def test_analyze_requirement_beam(self, planner_with_mock):
        """测试分析简支梁需求"""
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = json.dumps({
            "description": "简支梁分析",
            "model_name": "BeamModel",
            "general": {"unit_system": "mm-t-s"},
            "part": [
                {
                    "type": "solid",
                    "name": "BeamPart",
                    "geometry": {"shape": "box", "dimensions": {"length": 10, "width": 0.2, "height": 0.4}}
                }
            ],
            "property": {
                "materials": [
                    {"name": "Steel", "type": "elastic", "properties": {"E": 2.1e11, "nu": 0.3}}
                ],
                "section": [
                    {"type": "solid", "name": "SteelSection"}
                ],
                "assign": [
                    {"part": "BeamPart", "section": "SteelSection"}
                ]
            },
            "assembly": {"instances": [{"part": "BeamPart", "name": "Beam-1", "position": [0, 0, 0]}]},
            "step": [
                {"name": "Step-1", "type": "static", "time_period": 1.0}
            ],
            "load": {
                "boundary_conditions": [{"name": "BC-Fixed", "type": "encastre", "location": "x=0"}],
                "loads": [{"name": "Load-1", "type": "force", "magnitude": 100000, "location": "x=10"}]
            },
            "mesh": {"part": "BeamPart", "element_type": "C3D8R", "size": 0.1},
            "job": {"name": "Job-1", "description": "Beam analysis"}
        })

        planner_with_mock.client.chat.completions.create = Mock(return_value=mock_response)

        result = planner_with_mock.analyze_requirement("创建简支梁")

        assert result["model_name"] == "BeamModel"
        assert result["part"][0]["name"] == "BeamPart"
        assert result["general"]["unit_system"] == "mm-t-s"

    def test_analyze_requirement_composite(self, planner_with_mock):
        """测试分析复合材料板需求"""
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = json.dumps({
            "description": "复合材料板",
            "model_name": "CompositePlate",
            "general": {"unit_system": "mm-t-s"},
            "part": [
                {"type": "shell", "name": "PlatePart", "geometry": {"shape": "rectangular", "dimensions": {"length": 100, "width": 100, "thickness": 2}}}
            ],
            "property": {
                "materials": [
                    {"name": "CarbonFiber", "type": ["elastic_lamina"], "properties": {"E1": 1.5e5, "E2": 9e3, "nu12": 0.3, "G12": 5e3}}
                ],
                "section": [
                    {"type": "composite", "name": "CompSection", "layup": {"plies": [
                        {"angle": 0, "thickness": 0.125},
                        {"angle": 90, "thickness": 0.125}
                    ]}}
                ],
                "assign": [{"part": "PlatePart", "section": "CompSection"}]
            },
            "assembly": {"instances": [{"part": "PlatePart", "name": "Plate-1", "position": [0, 0, 0]}]},
            "step": [{"name": "Step-1", "type": "static", "time_period": 1.0}],
            "load": {"boundary_conditions": [], "loads": []},
            "mesh": {"part": "PlatePart", "element_type": "S4R", "size": 5},
            "job": {"name": "Job-1"}
        })

        planner_with_mock.client.chat.completions.create = Mock(return_value=mock_response)

        result = planner_with_mock.analyze_requirement("创建复合材料板")

        assert result["model_name"] == "CompositePlate"
        assert result["property"]["section"][0]["type"] == "composite"


class TestPlannerGenerateUseSkill:
    """生成 use_skill.json 测试"""

    @pytest.fixture
    def planner_with_mock(self):
        """创建带 Mock 的 Planner 实例"""
        with patch('agent.planner.OpenAI'):
            with patch('agent.planner.config') as mock_config:
                mock_config.get_api_key.return_value = "test-key"
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_model.return_value = "test-model"
                mock_config.get_extra_body.return_value = {}

                from agent.planner import Planner
                return Planner(api_key="test-key")

    def test_generate_use_skill_basic(self, planner_with_mock):
        """测试生成基础 use_skill.json"""
        task_plan = {
            "part": [{"type": "solid", "name": "Part-1"}],
            "property": {
                "materials": [{"name": "Steel", "type": "elastic"}],
                "section": [{"type": "solid", "name": "SteelSection"}],
                "assign": [{"part": "Part-1", "section": "SteelSection"}]
            },
            "assembly": {"instances": []},
            "step": [{"name": "Step-1", "type": "static"}],
            "load": {"boundary_conditions": [{"name": "BC-1", "type": "encastre"}], "loads": []},
            "mesh": {"element_type": "C3D8R"}
        }

        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = json.dumps({
            "part": ["part/create/solid.md", "auxiliary/set.md"],
            "property": ["property/material.md/elastic.md", "property/section.md/solid.md", "property/assign/sec_assign.md"],
            "assembly": ["assembly/instance.md"],
            "step": ["step/static_step.md", "step/output.md"],
            "load": ["load/bc/disp.md", "auxiliary/set.md"],
            "mesh": ["mesh/part_mesh/solid_mesh.md", "mesh/elem_type/solid_type.md"]
        })

        planner_with_mock.client.chat.completions.create = Mock(return_value=mock_response)

        result = planner_with_mock.generate_use_skill(task_plan)

        assert "part" in result
        assert "property" in result
        assert "mesh" in result


class TestPlannerValidateUseSkill:
    """验证 use_skill.json 测试"""

    @pytest.fixture
    def planner(self):
        """创建 Planner 实例"""
        with patch('agent.planner.OpenAI'):
            with patch('agent.planner.config') as mock_config:
                mock_config.get_api_key.return_value = "test-key"
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_model.return_value = "test-model"
                mock_config.get_extra_body.return_value = {}

                from agent.planner import Planner
                return Planner(api_key="test-key")

    def test_validate_valid_use_skill(self, planner):
        """测试验证有效的 use_skill"""
        use_skill = {
            "part": ["part/create/solid.md"],
            "property": ["property/material.md/elastic.md"],
            "mesh": ["mesh/part_mesh/solid_mesh.md"]
        }

        errors = planner._validate_use_skill(use_skill)
        assert len(errors) == 0

    def test_validate_invalid_use_skill(self, planner):
        """测试验证无效的 use_skill"""
        use_skill = {
            "part": ["invalid/path.md"],
            "property": []
        }

        errors = planner._validate_use_skill(use_skill)
        assert len(errors) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
