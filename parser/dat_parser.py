"""
DAT文件解析器
用于解析ABAQUS DAT结果文件
"""

import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
import json


@dataclass
class DatNodeResult:
    """DAT文件节点结果"""
    node_id: int
    coords: Tuple[float, float, float]
    displacements: Optional[Tuple[float, float, float]] = None
    reactions: Optional[Tuple[float, float, float]] = None


@dataclass
class DatElementResult:
    """DAT文件单元结果"""
    element_id: int
    integration_point: int
    stress: Optional[Dict[str, float]] = None
    strain: Optional[Dict[str, float]] = None


class DATParser:
    """DAT文件解析器"""

    def __init__(self):
        self.file_path = None
        self.content = ""
        self.sections = {}

    def load(self, file_path: str) -> bool:
        """
        加载DAT文件

        Args:
            file_path: DAT文件路径

        Returns:
            是否成功加载
        """
        try:
            self.file_path = Path(file_path)
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                self.content = f.read()
            self._parse_sections()
            return True
        except Exception as e:
            print(f"加载DAT文件失败: {e}")
            return False

    def _parse_sections(self):
        """解析文件分区"""
        # 常见的DAT文件分区标识
        section_patterns = {
            'header': r'^\s*Abaqus.*Version',
            'input_summary': r'INPUT SUMMARY',
            'model_data': r'MODEL DATA',
            'results': r'RESULTS',
            'node_output': r'NODE OUTPUT',
            'element_output': r'ELEMENT OUTPUT',
            'energy': r'ENERGY',
            'job_completion': r'THE ANALYSIS HAS (COMPLETED|BEEN COMPLETED)',
        }

        lines = self.content.split('\n')
        current_section = 'header'
        self.sections[current_section] = []

        for line in lines:
            # 检查是否是新的分区
            for section_name, pattern in section_patterns.items():
                if re.search(pattern, line, re.IGNORECASE):
                    current_section = section_name
                    if current_section not in self.sections:
                        self.sections[current_section] = []
                    break

            self.sections[current_section].append(line)

    def get_summary(self) -> Dict[str, Any]:
        """获取分析摘要信息"""
        summary = {
            "file_path": str(self.file_path) if self.file_path else None,
            "total_lines": len(self.content.split('\n')),
            "sections": list(self.sections.keys()),
        }

        # 提取作业状态
        if 'job_completion' in self.sections:
            completion_text = '\n'.join(self.sections['job_completion'])
            if 'COMPLETED' in completion_text:
                summary['status'] = 'COMPLETED'
            elif 'ERROR' in completion_text or 'ABORTED' in completion_text:
                summary['status'] = 'FAILED'
            else:
                summary['status'] = 'UNKNOWN'
        else:
            summary['status'] = 'INCOMPLETE'

        # 提取警告和错误数量
        warnings = len(re.findall(r'WARNING', self.content))
        errors = len(re.findall(r'ERROR', self.content))

        summary['warnings'] = warnings
        summary['errors'] = errors

        return summary

    def extract_node_displacements(self) -> List[DatNodeResult]:
        """
        提取节点位移结果

        Returns:
            节点位移结果列表
        """
        results = []

        # 查找节点输出部分
        node_section = self.sections.get('node_output', [])
        if not node_section:
            # 尝试在整个文件中查找
            content = self.content
        else:
            content = '\n'.join(node_section)

        # 匹配节点位移数据的正则表达式
        # 格式: NODE FOOT- NOTE U1 U2 U3
        pattern = r'\s*(\d+)\s+([\d.Ee+-]+)\s+([\d.Ee+-]+)\s+([\d.Ee+-]+)'

        matches = re.finditer(pattern, content)
        for match in matches:
            try:
                node_id = int(match.group(1))
                u1 = float(match.group(2))
                u2 = float(match.group(3))
                u3 = float(match.group(4))

                results.append(DatNodeResult(
                    node_id=node_id,
                    coords=(0.0, 0.0, 0.0),  # DAT文件通常不包含坐标
                    displacements=(u1, u2, u3)
                ))
            except ValueError:
                continue

        return results

    def extract_reaction_forces(self) -> List[DatNodeResult]:
        """
        提取支座反力结果

        Returns:
            支座反力结果列表
        """
        results = []

        # 查找反力输出部分
        content = self.content

        # 匹配反力数据的正则表达式
        # 格式: NODE FOOT- NOTE RF1 RF2 RF3
        pattern = r'NODE\s+FOOT-\s+NOTE\s+RF1\s+RF2\s+RF3'

        if re.search(pattern, content):
            lines = content.split('\n')
            in_reaction_section = False

            for line in lines:
                if re.search(pattern, line):
                    in_reaction_section = True
                    continue

                if in_reaction_section:
                    match = re.match(r'\s*(\d+)\s+([\d.Ee+-]+)\s+([\d.Ee+-]+)\s+([\d.Ee+-]+)', line)
                    if match:
                        try:
                            node_id = int(match.group(1))
                            rf1 = float(match.group(2))
                            rf2 = float(match.group(3))
                            rf3 = float(match.group(4))

                            results.append(DatNodeResult(
                                node_id=node_id,
                                coords=(0.0, 0.0, 0.0),
                                reactions=(rf1, rf2, rf3)
                            ))
                        except ValueError:
                            continue

                    # 遇到空行或新标题则结束
                    if line.strip() == '' or 'NODE' in line:
                        in_reaction_section = False

        return results

    def extract_stresses(self) -> List[DatElementResult]:
        """
        提取单元应力结果

        Returns:
            单元应力结果列表
        """
        results = []

        element_section = self.sections.get('element_output', [])
        content = '\n'.join(element_section) if element_section else self.content

        # 匹配应力数据的正则表达式
        # 格式: ELEMENT PT FOOT- NOTE S11 S22 S33 S12 S13 S23
        pattern = r'\s*(\d+)\s+(\d+)\s+([\d.Ee+-]+)\s+([\d.Ee+-]+)\s+([\d.Ee+-]+)\s+([\d.Ee+-]+)\s+([\d.Ee+-]+)\s+([\d.Ee+-]+)'

        matches = re.finditer(pattern, content)
        for match in matches:
            try:
                element_id = int(match.group(1))
                int_pt = int(match.group(2))
                s11 = float(match.group(3))
                s22 = float(match.group(4))
                s33 = float(match.group(5))
                s12 = float(match.group(6))
                s13 = float(match.group(7))
                s23 = float(match.group(8))

                # 计算Mises应力
                mises = self._calculate_mises_stress(s11, s22, s33, s12, s13, s23)

                results.append(DatElementResult(
                    element_id=element_id,
                    integration_point=int_pt,
                    stress={
                        's11': s11, 's22': s22, 's33': s33,
                        's12': s12, 's13': s13, 's23': s23,
                        'mises': mises
                    }
                ))
            except ValueError:
                continue

        return results

    def _calculate_mises_stress(self, s11, s22, s33, s12, s13, s23) -> float:
        """计算Mises等效应力"""
        return ((s11 - s22)**2 + (s22 - s33)**2 + (s33 - s11)**2 +
                6 * (s12**2 + s13**2 + s23**2))**0.5 / (2**0.5)

    def extract_energies(self) -> Dict[str, float]:
        """
        提取能量结果

        Returns:
            能量结果字典
        """
        energies = {}

        energy_section = self.sections.get('energy', [])
        content = '\n'.join(energy_section) if energy_section else self.content

        # 匹配能量数据的正则表达式
        energy_patterns = {
            'kinetic_energy': r'KINETIC ENERGY\s+([\d.Ee+-]+)',
            'strain_energy': r'STRAIN ENERGY\s+([\d.Ee+-]+)',
            'external_work': r'EXTERNAL WORK\s+([\d.Ee+-]+)',
            'internal_energy': r'INTERNAL ENERGY\s+([\d.Ee+-]+)',
        }

        for energy_name, pattern in energy_patterns.items():
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                try:
                    energies[energy_name] = float(match.group(1))
                except ValueError:
                    pass

        return energies

    def get_max_values(self) -> Dict[str, Any]:
        """
        获取最大值

        Returns:
            最大值字典
        """
        max_values = {}

        # 最大位移
        displacements = self.extract_node_displacements()
        if displacements:
            max_disp = max(
                ((d.displacements[0]**2 + d.displacements[1]**2 + d.displacements[2]**2)**0.5
                 for d in displacements if d.displacements),
                default=0.0
            )
            max_values['max_displacement'] = max_disp

        # 最大应力
        stresses = self.extract_stresses()
        if stresses:
            max_stress = max(
                (s.stress.get('mises', 0.0) for s in stresses if s.stress),
                default=0.0
            )
            max_values['max_mises_stress'] = max_stress

        # 最大反力
        reactions = self.extract_reaction_forces()
        if reactions:
            total_reaction = sum(
                (r.reactions[0]**2 + r.reactions[1]**2 + r.reactions[2]**2)**0.5
                for r in reactions if r.reactions
            )
            max_values['total_reaction_force'] = total_reaction

        return max_values

    def export_to_json(self, output_path: str):
        """
        导出结果到JSON文件

        Args:
            output_path: 输出文件路径
        """
        data = {
            "summary": self.get_summary(),
            "max_values": self.get_max_values(),
            "energies": self.extract_energies(),
            "node_displacements": [
                {
                    "node_id": n.node_id,
                    "displacements": n.displacements
                }
                for n in self.extract_node_displacements()
            ],
            "reaction_forces": [
                {
                    "node_id": n.node_id,
                    "reactions": n.reactions
                }
                for n in self.extract_reaction_forces()
            ],
            "stresses": [
                {
                    "element_id": e.element_id,
                    "integration_point": e.integration_point,
                    "stress": e.stress
                }
                for e in self.extract_stresses()
            ]
        }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


def parse_dat_file(dat_path: str, output_json: str = None) -> Dict[str, Any]:
    """
    便捷的DAT文件解析函数

    Args:
        dat_path: DAT文件路径
        output_json: 输出JSON文件路径

    Returns:
        解析结果摘要
    """
    parser = DATParser()

    if parser.load(dat_path):
        summary = parser.get_summary()
        summary['max_values'] = parser.get_max_values()
        summary['energies'] = parser.extract_energies()

        if output_json:
            parser.export_to_json(output_json)

        return summary
    else:
        return {"error": "无法加载DAT文件"}


def check_analysis_status(dat_path: str) -> str:
    """
    检查分析状态

    Args:
        dat_path: DAT文件路径

    Returns:
        分析状态字符串
    """
    parser = DATParser()

    if parser.load(dat_path):
        summary = parser.get_summary()
        return summary.get('status', 'UNKNOWN')
    else:
        return 'ERROR'
