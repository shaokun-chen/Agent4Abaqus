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
        with patch('agent.planner.OpenAI') as mock_openai:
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
            "part": [
                {
                    "type": "beam",
                    "name": "BeamPart",
                    "geometry": {"shape": "rectangular", "dimensions": {"length": 10, "width": 0.2, "height": 0.4}}
                }
            ],
            "property": {
                "material": [
                    {"name": "Steel", "elastic_modulus": 2.1e11, "poisson_ratio": 0.3}
                ],
                "section": [
                    {"type": "beam", "name": "BeamSection"}
                ],
                "assign": [
                    {"part": "BeamPart", "section": "BeamSection"}
                ]
            },
            "assembly": {"instances": [{"part": "BeamPart", "name": "Beam-1"}]},
            "step": {"name": "StaticStep", "type": "static", "time_period": 1.0},
            "load": {
                "boundary_conditions": [{"name": "Fixed", "type": "encastre", "location": "x=0"}],
                "loads": [{"name": "Load", "type": "force", "magnitude": 100000}]
            },
            "mesh": {"element_type": "B31", "size": 0.1}
        })
        
        planner_with_mock.client.chat.completions.create = Mock(return_value=mock_response)
        
        result = planner_with_mock.analyze_requirement("创建简支梁")
        
        assert result["model_name"] == "BeamModel"
        assert result["part"][0]["name"] == "BeamPart"

    def test_analyze_requirement_plate(self, planner_with_mock):
        """测试分析板结构需求"""
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = json.dumps({
            "description": "板结构分析",
            "model_name": "PlateModel",
            "part": [
                {"type": "shell", "name": "PlatePart", "geometry": {"shape": "rectangular", "dimensions": {"length": 1, "width": 1, "thickness": 0.01}}}
            ],
            "property": {
                "material": [
                    {"name": "Concrete", "elastic_modulus": 3e10, "poisson_ratio": 0.2}
                ],
                "section": [
                    {"type": "shell", "name": "PlateSection"}
                ],
                "assign": [
                    {"part": "PlatePart", "section": "PlateSection"}
                ]
            },
            "assembly": {"instances": [{"part": "PlatePart", "name": "Plate-1"}]},
            "step": {"name": "StaticStep", "type": "static"},
            "load": {"boundary_conditions": [], "loads": []},
            "mesh": {"element_type": "S4R", "size": 0.05}
        })
        
        planner_with_mock.client.chat.completions.create = Mock(return_value=mock_response)
        
        result = planner_with_mock.analyze_requirement("创建板结构")
        
        assert result["model_name"] == "PlateModel"
        assert result["part"][0]["name"] == "PlatePart"


class TestPlannerFormatPlanSummary:
    """计划摘要格式化测试"""

    @pytest.fixture
    def planner(self):
        """创建 Planner 实例"""
        with patch('agent.planner.OpenAI'):
            with patch('agent.planner.config'):
                from agent.planner import Planner
                return Planner(api_key="test-key")

    def test_format_complete_plan(self, planner):
        """测试格式化完整计划"""
        plan = {
            "description": "简支梁分析",
            "model_name": "BeamModel",
            "part": [
                {"type": "beam", "name": "BeamPart", "geometry": {"shape": "rectangular", "dimensions": {"length": 10, "width": 0.2, "height": 0.4}}}
            ],
            "property": {
                "material": [
                    {"name": "Steel", "elastic_modulus": 2.1e11, "poisson_ratio": 0.3}
                ],
                "section": [
                    {"type": "beam", "name": "BeamSection"}
                ],
                "assign": [
                    {"part": "BeamPart", "section": "BeamSection"}
                ]
            },
            "assembly": {"instances": [{"name": "Beam-1"}]},
            "step": {"name": "Step-1", "type": "static"},
            "load": {"boundary_conditions": [], "loads": []},
            "mesh": {"size": 0.1}
        }
        
        summary = planner.format_plan_summary(plan)
        
        assert "简支梁分析" in summary
        assert "BeamModel" in summary
        assert "BeamPart" in summary
        assert "Steel" in summary

    def test_format_minimal_plan(self, planner):
        """测试格式化最小计划"""
        plan = {"description": "Test"}
        
        summary = planner.format_plan_summary(plan)
        
        assert "Test" in summary


class TestPlannerRefinePlan:
    """计划优化测试"""

    @pytest.fixture
    def planner_with_mock(self):
        """创建带 Mock 的 Planner 实例"""
        with patch('agent.planner.OpenAI') as mock_openai:
            with patch('agent.planner.config') as mock_config:
                mock_config.get_api_key.return_value = "test-key"
                mock_config.get_base_url.return_value = "https://api.test.com"
                mock_config.get_model.return_value = "test-model"
                mock_config.get_extra_body.return_value = {}
                
                from agent.planner import Planner
                return Planner(api_key="test-key")

    def test_refine_plan(self, planner_with_mock):
        """测试优化计划"""
        original_plan = {
            "description": "简支梁",
            "model_name": "BeamModel",
            "mesh": {"size": 0.1}
        }
        
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = json.dumps({
            "description": "优化后的简支梁",
            "model_name": "BeamModel",
            "mesh": {"size": 0.05}
        })
        
        planner_with_mock.client.chat.completions.create = Mock(return_value=mock_response)
        
        result = planner_with_mock.refine_plan(original_plan, "减小网格尺寸")
        
        assert "mesh" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
