"""
ODB文件解析器
用于解析ABAQUS ODB结果文件
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, asdict
import numpy as np


@dataclass
class NodeResult:
    """节点结果"""
    node_label: int
    coordinates: tuple
    displacement: Optional[tuple] = None
    reaction_force: Optional[tuple] = None


@dataclass
class ElementResult:
    """单元结果"""
    element_label: int
    stress: Optional[Dict[str, float]] = None
    strain: Optional[Dict[str, float]] = None
    integration_points: int = 1


@dataclass
class FrameResult:
    """帧结果"""
    frame_id: int
    frame_value: float
    description: str
    node_results: List[NodeResult]
    element_results: List[ElementResult]


class ODBParser:
    """ODB文件解析器"""

    def __init__(self):
        self.odb_path = None
        self.odb = None
        self.model_info = {}

    def open(self, odb_path: str) -> bool:
        """
        打开ODB文件

        Args:
            odb_path: ODB文件路径

        Returns:
            是否成功打开
        """
        try:
            from odbAccess import openOdb
            self.odb_path = Path(odb_path)
            self.odb = openOdb(str(odb_path))
            self._extract_model_info()
            return True
        except ImportError:
            print("错误: 无法导入odbAccess模块，请在ABAQUS Python环境中运行")
            return False
        except Exception as e:
            print(f"打开ODB文件失败: {e}")
            return False

    def close(self):
        """关闭ODB文件"""
        if self.odb:
            self.odb.close()
            self.odb = None

    def _extract_model_info(self):
        """提取模型基本信息"""
        if not self.odb:
            return

        self.model_info = {
            "name": self.odb.name,
            "analysis_title": self.odb.analysisTitle,
            "description": self.odb.description,
            "job_name": self.odb.jobData.name if self.odb.jobData else None,
            "user": self.odb.jobData.user if self.odb.jobData else None,
            "version": self.odb.jobData.version if self.odb.jobData else None,
        }

        # 提取部件信息
        self.model_info["parts"] = {}
        for part_name, part in self.odb.parts.items():
            self.model_info["parts"][part_name] = {
                "name": part_name,
                "nodes": len(part.nodes),
                "elements": len(part.elements),
                "node_sets": list(part.nodeSets.keys()),
                "element_sets": list(part.elementSets.keys()),
            }

        # 提取分析步信息
        self.model_info["steps"] = {}
        for step_name, step in self.odb.steps.items():
            self.model_info["steps"][step_name] = {
                "name": step_name,
                "description": step.description,
                "domain": str(step.domain),
                "procedure": step.procedure,
                "total_time": step.totalTime,
                "frames": len(step.frames),
                "history_regions": list(step.historyRegions.keys()),
            }

    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        return self.model_info

    def get_step_names(self) -> List[str]:
        """获取所有分析步名称"""
        if not self.odb:
            return []
        return list(self.odb.steps.keys())

    def get_frame_count(self, step_name: str) -> int:
        """获取分析步的帧数"""
        if not self.odb or step_name not in self.odb.steps:
            return 0
        return len(self.odb.steps[step_name].frames)

    def parse_frame(
        self,
        step_name: str,
        frame_index: int = -1,
        variables: List[str] = None
    ) -> FrameResult:
        """
        解析指定帧的结果

        Args:
            step_name: 分析步名称
            frame_index: 帧索引，-1表示最后一帧
            variables: 要提取的变量列表，None表示全部

        Returns:
            帧结果
        """
        if not self.odb or step_name not in self.odb.steps:
            raise ValueError(f"分析步 {step_name} 不存在")

        step = self.odb.steps[step_name]

        if frame_index == -1:
            frame_index = len(step.frames) - 1

        if frame_index >= len(step.frames):
            raise ValueError(f"帧索引 {frame_index} 超出范围")

        frame = step.frames[frame_index]

        # 提取节点结果
        node_results = []
        displacement_field = frame.fieldOutputs.get('U')
        reaction_field = frame.fieldOutputs.get('RF')

        if displacement_field:
            for value in displacement_field.values:
                node_result = NodeResult(
                    node_label=value.nodeLabel,
                    coordinates=tuple(value.instance.nodes[value.nodeLabel - 1].coordinates) if value.instance else (0, 0, 0),
                    displacement=tuple(value.data) if hasattr(value, 'data') else None
                )
                node_results.append(node_result)

        # 提取单元结果
        element_results = []
        stress_field = frame.fieldOutputs.get('S')
        strain_field = frame.fieldOutputs.get('E')

        if stress_field:
            for value in stress_field.values:
                element_result = ElementResult(
                    element_label=value.elementLabel,
                    stress={"mises": value.mises} if hasattr(value, 'mises') else None,
                    integration_points=getattr(value, 'integrationPoint', 1)
                )
                element_results.append(element_result)

        return FrameResult(
            frame_id=frame_index,
            frame_value=frame.frameValue,
            description=frame.description,
            node_results=node_results,
            element_results=element_results
        )

    def parse_all_frames(self, step_name: str) -> List[FrameResult]:
        """
        解析分析步的所有帧

        Args:
            step_name: 分析步名称

        Returns:
            所有帧结果列表
        """
        frame_count = self.get_frame_count(step_name)
        return [self.parse_frame(step_name, i) for i in range(frame_count)]

    def get_history_output(
        self,
        step_name: str,
        region: str = None,
        variable: str = None
    ) -> Dict[str, List[tuple]]:
        """
        获取历史输出数据

        Args:
            step_name: 分析步名称
            region: 区域名称
            variable: 变量名称

        Returns:
            历史输出数据字典
        """
        if not self.odb or step_name not in self.odb.steps:
            return {}

        step = self.odb.steps[step_name]
        results = {}

        for region_name, history_region in step.historyRegions.items():
            if region and region != region_name:
                continue

            for output_name, history_output in history_region.historyOutputs.items():
                if variable and variable != output_name:
                    continue

                key = f"{region_name}_{output_name}"
                results[key] = [(d[0], d[1]) for d in history_output.data]

        return results

    def export_to_json(
        self,
        output_path: str,
        step_name: str = None,
        frame_index: int = -1
    ):
        """
        导出结果到JSON文件

        Args:
            output_path: 输出文件路径
            step_name: 分析步名称，None表示导出所有分析步
            frame_index: 帧索引
        """
        data = {
            "model_info": self.model_info,
            "results": {}
        }

        steps_to_export = [step_name] if step_name else self.get_step_names()

        for step in steps_to_export:
            if step:
                data["results"][step] = {
                    "frames": []
                }

                try:
                    frame_result = self.parse_frame(step, frame_index)
                    frame_data = {
                        "frame_id": frame_result.frame_id,
                        "frame_value": frame_result.frame_value,
                        "node_count": len(frame_result.node_results),
                        "element_count": len(frame_result.element_results),
                    }
                    data["results"][step]["frames"].append(frame_data)
                except Exception as e:
                    data["results"][step]["error"] = str(e)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def get_max_stress(self, step_name: str, frame_index: int = -1) -> Dict[str, float]:
        """
        获取最大应力

        Args:
            step_name: 分析步名称
            frame_index: 帧索引

        Returns:
            最大应力值
        """
        frame_result = self.parse_frame(step_name, frame_index)

        max_stress = 0.0
        max_element = None

        for elem_result in frame_result.element_results:
            if elem_result.stress and 'mises' in elem_result.stress:
                if elem_result.stress['mises'] > max_stress:
                    max_stress = elem_result.stress['mises']
                    max_element = elem_result.element_label

        return {
            "max_mises_stress": max_stress,
            "element_label": max_element
        }

    def get_max_displacement(self, step_name: str, frame_index: int = -1) -> Dict[str, Any]:
        """
        获取最大位移

        Args:
            step_name: 分析步名称
            frame_index: 帧索引

        Returns:
            最大位移值
        """
        frame_result = self.parse_frame(step_name, frame_index)

        max_disp = 0.0
        max_node = None

        for node_result in frame_result.node_results:
            if node_result.displacement:
                disp_mag = np.sqrt(sum(d**2 for d in node_result.displacement))
                if disp_mag > max_disp:
                    max_disp = disp_mag
                    max_node = node_result.node_label

        return {
            "max_displacement": max_disp,
            "node_label": max_node
        }


def parse_odb_file(odb_path: str, output_json: str = None) -> Dict[str, Any]:
    """
    便捷的ODB文件解析函数

    Args:
        odb_path: ODB文件路径
        output_json: 输出JSON文件路径

    Returns:
        解析结果
    """
    parser = ODBParser()

    if parser.open(odb_path):
        info = parser.get_model_info()

        if output_json:
            parser.export_to_json(output_json)

        parser.close()
        return info
    else:
        return {"error": "无法打开ODB文件"}


def extract_critical_results(odb_path: str, step_name: str = None) -> Dict[str, Any]:
    """
    提取关键结果（最大应力、最大位移等）

    Args:
        odb_path: ODB文件路径
        step_name: 分析步名称

    Returns:
        关键结果
    """
    parser = ODBParser()

    if not parser.open(odb_path):
        return {"error": "无法打开ODB文件"}

    if not step_name:
        steps = parser.get_step_names()
        if not steps:
            return {"error": "没有可用的分析步"}
        step_name = steps[0]

    try:
        max_stress = parser.get_max_stress(step_name)
        max_disp = parser.get_max_displacement(step_name)

        results = {
            "step_name": step_name,
            "max_stress": max_stress,
            "max_displacement": max_disp
        }

        parser.close()
        return results

    except Exception as e:
        parser.close()
        return {"error": str(e)}
