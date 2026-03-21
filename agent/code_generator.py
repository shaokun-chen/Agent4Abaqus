"""ABAQUS Python脚本生成器"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List
import json

# 添加项目路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from openai import OpenAI
from utils.config import config


SCRIPT_MODULES = [
    "part",         # 零件创建
    "property",     # 材料和截面
    "assembly",     # 装配
    "step",         # 分析步
    "interaction",  # 相互作用
    "load",         # 边界条件和载荷
    "mesh",         # 网格
    "optimization", # 优化
    "job",          # 作业提交
]

REQUIRED_MODULES = ["part", "property", "assembly", "step", "load", "mesh", "job"]
OPTIONAL_MODULES = ["interaction", "optimization"]


def get_required_modules(task_plan: Dict[str, Any]) -> List[str]:
    """根据任务计划判断需要哪些模块
    
    Args:
        task_plan: 任务计划字典（按模块分组的JSON格式）
        
    Returns:
        需要的模块列表
    """
    modules = list(REQUIRED_MODULES)
    
    interaction = task_plan.get("interaction", {})
    if interaction.get("needed", False):
        modules.insert(4, "interaction")
    
    optimization = task_plan.get("optimization", {})
    if optimization.get("needed", False):
        modules.insert(-1, "optimization")
    
    return modules

SCRIPT_MODULE_INSTRUCTIONS = {
    "part": """Part Module - ONLY create parts, nothing else:
- Create 2D or 3D parts using sketch or geometry
- Use mdb.models['Model'].Part() 
- For 2D: use sketch, datum plane, shell
- For 3D: use extrusion, revolution, sweep
- Set part name clearly
- DO NOT create materials, sections, assembly, steps, loads, mesh, or jobs
- After creating parts, save CAE file""",

    "property": """Property Module - ONLY create materials and sections, nothing else:
- Create materials using mdb.models['Model'].Material()
- Define material properties (elastic, density, plasticity, etc.)
- Create sections (solid, shell, beam)
- Assign sections to parts using SectionAssignment
- IMPORTANT: Use getByBoundingBox() for region selection, NEVER use hardcoded indices like faces[0], edges[0]
- CRITICAL: For SectionAssignment, the region parameter MUST be a Set or Region object, NOT a GeomSequence
- To assign section correctly:
  1. Create Set: part.Set(cells=part.cells.getByBoundingBox(...), name='AllCells')
  2. Use Set as region: part.SectionAssignment(region=part.sets['AllCells'], sectionName='SectionName')
- WRONG: part.SectionAssignment(region=part.cells.getByBoundingBox(...))  # This causes TypeError: found GeomSequence, expecting Region
- DO NOT create assembly, steps, loads, mesh, or jobs
- Save CAE file after completing this module""",

    "assembly": """Assembly Module - ONLY create assembly and instances, nothing else:
- Create assembly using mdb.models['Model'].Assembly()
- Instance parts into assembly using rootAssembly.Instance()
- Use datum planes and coordinate systems
- IMPORTANT: Use getByBoundingBox() or getByCenter() for geometric selection
- DO NOT create steps, loads, mesh, or jobs
- Save CAE file after completing this module""",

    "step": """Step Module - ONLY create analysis steps, nothing else:
- Create analysis steps using mdb.models['Model'].ExplicitStep() or StaticStep()
- Configure step output requests
- Set step parameters (time period, initial increment, etc.)
- DO NOT create loads, mesh, or jobs
- Save CAE file after completing this module""",

    "interaction": """Interaction Module - ONLY create interactions and contacts, nothing else:
- Create contact interactions using mdb.models['Model'].ContactTable()
- Define contact properties using mdb.models['Model'].InteractionProperty()
- Create interactions between surfaces
- Define surface-to-surface contact, self-contact, etc.
- IMPORTANT: Use getByBoundingBox() for region selection
- DO NOT create loads, mesh, or jobs
- Save CAE file after completing this module""",

    "load": """Load Module - ONLY create boundary conditions and loads, nothing else:
- Create boundary conditions using mdb.models['Model'].BoundaryCondition()
- Apply loads (pressure, force, moment, etc.)
- Use reference points for concentrated loads when appropriate
- IMPORTANT: Use getByBoundingBox() for edge/face/vertex selection, NEVER use hardcoded indices
- Example: edges=mdb.models['Model'].rootAssembly.instances['Part-1'].edges.getByBoundingBox(xMin=0,xMax=0.001,yMin=0,yMax=1,zMin=0,zMax=0.001)
- CRITICAL: For boundary conditions and loads, the region parameter MUST be a Region object or a Set, NOT a GeomSequence
- To create a Region: first create a Set, then use the Set as region
- Example for BC:
  1. Create Set: instance.Set(faces=instance.faces.getByBoundingBox(...), name='FixedFace')
  2. Use Set as region: mdb.models['Model'].EncastreBC(name='BC-Fixed', createStepName='Step-1', region=instance.sets['FixedFace'])
- WRONG: mdb.models['Model'].EncastreBC(region=instance.faces.getByBoundingBox(...))  # This causes TypeError: found GeomSequence, expecting Region
- DO NOT create mesh or jobs
- Save CAE file after completing this module""",

    "mesh": """Mesh Module - ONLY generate mesh, nothing else:
- Generate mesh on parts/assembly
- Set mesh controls (element shape, technique)
- Set mesh size
- IMPORTANT: Use mesh controls appropriately for the geometry
- For setElementType(), the regions parameter must be a GeomSequence (like part.faces), NOT a Set
- Example: part.setElementType(elemTypes=(ElemType(elemCode=S4R, elemLibrary=STANDARD),), regions=part.faces)
- WRONG: part.setElementType(..., regions=(part.sets['SetName'],))  # This causes TypeError
- DO NOT create or submit jobs
- Save CAE file after completing this module""",

    "optimization": """Optimization Module - ONLY create optimization tasks, nothing else:
- Create optimization task using mdb.models['Model'].OptimizationTask()
- Define objective function
- Create design responses
- Define optimization constraints
- DO NOT submit jobs
- Save CAE file after completing this module""",

    "job": """Job Module - ONLY create and submit job:
- Create job using mdb.Job()
- Save CAE file using mdb.saveAs()
- Write INP file using mdb.jobs[job_name].writeInput()
- Submit job using mdb.jobs[job_name].submit()
- Wait for completion using mdb.jobs[job_name].waitForCompletion()""",
}


class CodeGenerator:
    """ABAQUS Python脚本生成器"""

    def __init__(self, api_key: str = None, workspace: str = None):
        self.api_key = api_key or config.get_api_key()
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=config.get_base_url()
        )
        self.model = config.get_model()
        self.model_name = "Model"
        self.workspace = workspace
        self._skills_content = None
        self._skills_loaded = False
        self._use_skill_cache = {}

    def _load_skills(self) -> str:
        """动态加载通用 skills/SKILL.md 内容"""
        if self._skills_content is not None:
            return self._skills_content
        
        try:
            skills_path = Path(__file__).parent.parent / "skills" / "SKILL.md"
            if skills_path.exists():
                with open(skills_path, 'r', encoding='utf-8') as f:
                    self._skills_content = f.read()
                self._skills_loaded = True
                print(f"[CodeGenerator] Skills loaded from {skills_path}")
                return self._skills_content
            else:
                print(f"[CodeGenerator] WARNING: Skills file not found: {skills_path}")
        except Exception as e:
            print(f"[CodeGenerator] ERROR loading skills: {e}")
        return ""
    
    def _load_use_skill(self, use_skill_path: str = None) -> dict:
        """从use_skill.json加载skill文件列表"""
        if use_skill_path is None and self.workspace:
            use_skill_path = Path(self.workspace) / "use_skill.json"
        elif use_skill_path is None:
            return {}
        
        try:
            if Path(use_skill_path).exists():
                with open(use_skill_path, 'r', encoding='utf-8') as f:
                    use_skill = json.load(f)
                print(f"[CodeGenerator] Loaded use_skill from {use_skill_path}")
                return use_skill
        except Exception as e:
            print(f"[CodeGenerator] ERROR loading use_skill: {e}")
        return {}
    
    def _load_skill_files(self, skill_files: list) -> str:
        """加载指定的skill文件内容"""
        if not skill_files:
            return ""
        
        skills_base = Path(__file__).parent.parent / "skills"
        contents = []
        
        for skill_file in skill_files:
            skill_path = skills_base / skill_file
            if skill_path.is_file():
                try:
                    with open(skill_path, 'r', encoding='utf-8') as f:
                        contents.append(f"\n\n=== {skill_file} ===\n\n")
                        contents.append(f.read())
                except Exception as e:
                    print(f"[CodeGenerator] ERROR reading {skill_file}: {e}")
            else:
                if skill_path.exists():
                    print(f"[CodeGenerator] WARNING: {skill_file} is a directory, skipping")
                else:
                    print(f"[CodeGenerator] WARNING: Skill file not found: {skill_path}")
        
        return "".join(contents)
    
    def _load_skills_for_stage(self, stage: str, use_skill_path: str = None, unified: bool = False, working_dir: str = None) -> str:
        """根据stage加载对应的skill文件内容
        
        Args:
            stage: 阶段名称 (part/property/assembly/step/load/mesh/interaction)
            use_skill_path: use_skill.json路径
            unified: 是否是统一模式
            working_dir: 工作目录（用于查找use_skill.json）
        
        Returns:
            skill文件内容
        """
        if use_skill_path is None and working_dir:
            use_skill_path = Path(working_dir) / "use_skill.json"
        
        use_skill = self._load_use_skill(use_skill_path)
        
        if not use_skill:
            return self._load_skills()
        
        if unified:
            skill_files = []
            for stage_skills in use_skill.values():
                skill_files.extend(stage_skills)
            skill_files = list(set(skill_files))
        else:
            skill_files = use_skill.get(stage, [])
        
        if not skill_files:
            return self._load_skills()
        
        return self._load_skill_files(skill_files)
    
    def _load_stage_skills(self, module: str = None, use_skill_path: str = None, unified: bool = False, working_dir: str = None) -> str:
        """加载指定阶段的专用 skills
        
        Args:
            module: 当前模块名称 (part/property/assembly/step/load/mesh/job/interaction)
            use_skill_path: use_skill.json路径
            unified: 是否是统一模式
            working_dir: 工作目录（用于查找use_skill.json）
        """
        return self._load_skills_for_stage(module, use_skill_path, unified, working_dir)
    
    def _get_stage_skill_names(self, module: str) -> list:
        """获取指定阶段的skill文件名列表
        
        Args:
            module: 当前模块名称
            
        Returns:
            skill文件名列表
        """
        use_skill = self._load_use_skill()
        if not use_skill:
            return []
        return use_skill.get(module, [])
    
    def _detect_error_stage(self, error: str) -> str:
        """根据错误信息判断属于哪个阶段

        Args:
            error: 错误信息

        Returns:
            阶段名称 (part/property/assembly/step/load/mesh/job)
            优先级: job > mesh > load > step > assembly > property > part
        """
        error_lower = error.lower()

        keywords = {
            'job': ['job', 'submit', 'waitforcompletion', 'mdb.jobs', 'inp file'],
            'mesh': ['mesh', 'element', 'elemtype', 'setmeshcontrols', 'seed', 'mapped', 'cannot be mapped'],
            'load': ['load', 'pressure', 'boundary', 'displacement', 'force', 'bc', 'encastre', 'velocity', 'acceleration'],
            'step': ['step', 'staticstep', 'frequency', 'dynamic', 'output', 'fieldoutput', 'historyoutput'],
            'assembly': ['assembly', 'instance', 'rootassembly'],
            'property': ['property', 'material', 'section', 'sectionassignment', 'elastic', 'plastic'],
            'part': ['part', 'sketch', 'extrude', 'feature', 'geometry', 'invalid sketch'],
        }

        priority = ['job', 'mesh', 'load', 'step', 'assembly', 'property', 'part']

        for stage in priority:
            if any(kw in error_lower for kw in keywords.get(stage, [])):
                return stage

        return 'unknown'

    def search_common_errors(self, error: str) -> str:
        """在common_errors.md中搜索相似的错误
        
        Args:
            error: 错误信息
            
        Returns:
            匹配的常见错误解决方案，如果无匹配则返回空字符串
        """
        try:
            error_path = Path(__file__).parent.parent / "skills" / "error" / "common_errors.md"
            if not error_path.exists():
                return ""
            
            with open(error_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            error_lower = error.lower()
            
            matches = []
            lines = content.split('\n')
            current_section = ""
            current_content = []
            in_match = False
            
            for i, line in enumerate(lines):
                if line.startswith('### Error:'):
                    if current_section and current_content:
                        section_text = '\n'.join(current_content)
                        if self._is_relevant_error(error_lower, current_section.lower()):
                            matches.append(f"### {current_section}\n{section_text}")
                    
                    current_section = line.replace('### Error:', '').strip()
                    current_content = [line]
                    in_match = True
                elif in_match:
                    current_content.append(line)
                    if line.startswith('## ') or (i == len(lines) - 1):
                        if current_section and current_content:
                            section_text = '\n'.join(current_content[:-1] if line.startswith('## ') else current_content)
                            if self._is_relevant_error(error_lower, current_section.lower()):
                                matches.append(f"### {current_section}\n{section_text}")
                        current_section = ""
                        current_content = []
                        in_match = False
            
            if current_section and current_content:
                section_text = '\n'.join(current_content)
                if self._is_relevant_error(error_lower, current_section.lower()):
                    matches.append(f"### {current_section}\n{section_text}")
            
            if matches:
                return "\n\n".join(matches[:3])
            
            return ""
        except Exception as e:
            print(f"[CodeGenerator] Error searching common errors: {e}")
            return ""
    
    def _is_relevant_error(self, error_lower: str, section_lower: str) -> bool:
        """判断章节是否与错误相关
        
        Args:
            error_lower: 小写的错误信息
            section_lower: 小写的章节标题
            
        Returns:
            是否相关
        """
        keywords = {
            'part': ['part', 'sketch', 'extrude', 'feature', 'geometry', 'invalid sketch'],
            'assembly': ['assembly', 'instance', 'rootassembly'],
            'property': ['property', 'material', 'section', 'sectionassignment', 'elastic', 'plastic', 'region', 'geomsequence', 'expecting'],
            'load': ['load', 'pressure', 'boundary', 'displacement', 'force', 'bc', 'encastre', 'velocity', 'acceleration', 'surface'],
            'mesh': ['mesh', 'element', 'elemtype', 'setmeshcontrols', 'seed', 'mapped', 'cannot be mapped', 'regions', 'set', 'cellarray'],
            'step': ['step', 'staticstep', 'static', 'frequency', 'dynamic', 'output', 'fieldoutput', 'historyoutput', 'previousstepname'],
            'job': ['job', 'submit', 'waitforcompletion', 'mdb.jobs', 'inp'],
        }
        
        section_type = None
        for stype, kw_list in keywords.items():
            if any(kw in section_lower for kw in kw_list):
                section_type = stype
                break
        
        if section_type:
            error_kw = keywords.get(section_type, [])
            return any(kw in error_lower for kw in error_kw)
        
        for kw_list in keywords.values():
            if any(kw in error_lower and kw in section_lower for kw in kw_list):
                return True
        
        return False
    
    def _extract_error_locating(self, error: str, script: str) -> str:
        """从错误信息和脚本中提取错误定位代码
        
        Args:
            error: 错误信息
            script: 脚本内容
            
        Returns:
            错误定位代码（包含上下文）
        """
        import re
        
        line_numbers = []
        patterns = [
            r'line\s+(\d+)',
            r'Line\s+(\d+)',
            r'lines?\s+(\d+)-(\d+)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, error)
            for match in matches:
                if isinstance(match, tuple):
                    for num in match:
                        if num.isdigit():
                            line_numbers.append(int(num))
                elif match.isdigit():
                    line_numbers.append(int(match))
        
        if not line_numbers:
            return ""
        
        lines = script.split('\n')
        result_parts = []
        
        for line_num in sorted(set(line_numbers)):
            if 1 <= line_num <= len(lines):
                start = max(0, line_num - 5)
                end = min(len(lines), line_num + 5)
                
                context_lines = []
                for i in range(start, end):
                    marker = ">>>" if i == line_num - 1 else "   "
                    context_lines.append(f"{marker} {i+1:4d}: {lines[i]}")
                
                result_parts.append('\n'.join(context_lines))
        
        return '\n\n'.join(result_parts) if result_parts else ""
        
        stage_keywords = {
            "part": ['sketch', 'part', 'geometry', 'extrude', 'revolve', 'sweep'],
            "property": ['material', 'section', 'sectionassignment', 'homogeneous'],
            "assembly": ['assembly', 'instance', 'rootassembly'],
            "step": ['step', 'analysis step', 'static step', 'frequency', 'output'],
            "load": ['load', 'pressure', 'boundary', 'encastre', 'displacement', 'force', 'concentrated'],
            "mesh": ['mesh', 'element', 'elemtype', 'seed', 'setmeshcontrols'],
            "job": ['job', 'submit', 'inp', 'waitforcompletion'],
        }
        
        priority = ["job", "mesh", "load", "step", "assembly", "property", "part"]
        
        for stage in priority:
            keywords = stage_keywords.get(stage, [])
            if any(kw in error_lower for kw in keywords):
                return stage
        
        return ""

    def generate_model_script(self, task_plan: Dict[str, Any], working_dir: str = None, previous_error: str = None, previous_script: str = None) -> str:
        """根据任务规划生成ABAQUS建模脚本（单文件完整版）
        
        Args:
            task_plan: 任务计划字典
            working_dir: 工作目录
            previous_error: 上次执行的错误信息（用于重试时修正脚本）
            previous_script: 上一次生成的脚本内容（用于定位问题）
        """
        if working_dir is None:
            working_dir = config.get_working_dir()
        
        model_name = task_plan.get("model_name", "Model")
        
        abaqus_version = config.get_abaqus_version()
        try:
            version_num = int(abaqus_version)
        except:
            version_num = 2020
        
        if version_num >= 2024:
            system_prompt = config.get_code_generator_system_prompt() + " Use Python 3 syntax."
            no_fstring_note = ""
        else:
            system_prompt = config.get_code_generator_system_prompt() + " The generated script must be compatible with Python 2.7 (ABAQUS " + abaqus_version + ")."
            no_fstring_note = " DO NOT use f-strings, use string concatenation with + operator."

        code_requirements = """Code requirements:
1) CRITICAL: Model name is '""" + model_name + """'. Use this exact name when creating/accessing model: mdb.models['""" + model_name + """']
2) Use standard imports like 'from abaqus import *'
3) NO Chinese comments  
3) All object names must be clear and meaningful
4) CRITICAL: Save CAE file as '""" + model_name + """.cae' using mdb.saveAs(pathName=working_dir + '/' + '""" + model_name + """.cae')
5) CRITICAL: Do NOT define any functions. Do NOT use 'if __name__ == \"__main__\":'. Write code that executes directly.
6) CRITICAL: Use the working_dir variable for file paths, do NOT hardcode absolute paths
7) Use getByBoundingBox() for geometric selection, NEVER use hardcoded indices like faces[0], edges[0]
8) CRITICAL: For SectionAssignment, boundary conditions and loads, region parameter MUST be a Set or Region object, NOT GeomSequence
   - For SectionAssignment: First create Set: part.Set(cells=part.cells.getByBoundingBox(...), name='AllCells')
     Then use Set: part.SectionAssignment(region=part.sets['AllCells'], sectionName='SectionName')
   - For BC/Load: First create Set: instance.Set(faces=instance.faces.getByBoundingBox(...), name='SetName')
     Then use Set: mdb.models['Model'].EncastreBC(region=instance.sets['SetName'], ...)
   - WRONG: SectionAssignment(region=part.cells.getByBoundingBox(...))  # TypeError: found GeomSequence, expecting Region
   - WRONG: EncastreBC(region=instance.faces.getByBoundingBox(...))  # TypeError: found GeomSequence, expecting Region""" + no_fstring_note

        task_plan_json = json.dumps(task_plan, ensure_ascii=False, indent=2)
        
        skills_content = self._load_skills_for_stage(None, unified=True, working_dir=working_dir)
        
        if skills_content:
            print(f"[CodeGenerator] Loading all skills from use_skill.json for unified mode")
        
        error_part = ""
        if previous_error:
            error_part = """

!!! CRITICAL: Previous execution FAILED. You MUST fix this error.

ERROR:
""" + previous_error + """

"""
            
            if previous_script:
                error_locating = self._extract_error_locating(previous_error, previous_script)
                if error_locating:
                    error_part += """
ERROR LOCATING:
""" + error_locating + """

"""
            
            common_errors = self.search_common_errors(previous_error)
            if common_errors:
                error_part += """
COMMON ERROR SOLUTIONS (Reference):
""" + common_errors + """

"""
            
            error_part += """FIX PREVIOUS ERROR!"""
        
        skills_part = ""
        if skills_content:
            stage_skill_content = ""
            
            if previous_error:
                detected_stage = self._detect_error_stage(previous_error)
                if detected_stage:
                    stage_skill_content = self._load_stage_skills(detected_stage, unified=True, working_dir=working_dir)
                    if stage_skill_content:
                        print(f"[CodeGenerator] Detected error stage: {detected_stage}, loading {detected_stage} skill")
            
            skills_part = """

SKILLS REFERENCE (Follow these rules to avoid errors):
""" + skills_content

            if stage_skill_content:
                skills_part += """

DETAILED STAGE-SPECIFIC SKILLS (for """ + detected_stage.upper() + """ stage):
""" + stage_skill_content

            skills_part += """

"""
        
        prompt = """Generate a complete ABAQUS Python script based on the following task plan:

Task Plan:
""" + task_plan_json + """

Working Directory: """ + working_dir + """
Model Name: """ + model_name + """
CAE Filename: """ + model_name + """.cae""" + error_part + skills_part + """

CRITICAL NAMING CONVENTION (MUST follow):
- Model name: '""" + model_name + """'
- Use EXACT names for Parts, Instances, Jobs as defined in task plan

Requirements:
""" + code_requirements + """

Please only output Python code, no other explanations. The script MUST start with:
```python
from abaqus import *
from abaqusConstants import *
```"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            extra_body=config.get_extra_body()
        )

        code = response.choices[0].message.content
        if "```python" in code:
            code = code.split("```python")[1].split("```")[0]
        elif "```" in code:
            code = code.split("```")[1].split("```")[0]

        return code.strip()

    def generate_modular_scripts(self, task_plan: Dict[str, Any], working_dir: str = None) -> Dict[str, str]:
        """生成分模块的脚本字典
        
        Returns:
            Dict[str, str]: 模块名称到脚本内容的映射
        """
        if working_dir is None:
            working_dir = config.get_working_dir()

        abaqus_version = config.get_abaqus_version()
        try:
            version_num = int(abaqus_version)
        except:
            version_num = 2020
        
        if version_num >= 2024:
            python_version_note = " Use Python 3 syntax."
            no_fstring_note = ""
        else:
            python_version_note = " Use Python 2.7 syntax (ABAQUS " + abaqus_version + ")."
            no_fstring_note = " DO NOT use f-strings, use string concatenation with + operator."

        system_prompt = """You are an ABAQUS Python scripting expert. Generate modular scripts that work on an existing .cae file.
The scripts should continue building on a model that was previously created.
IMPORTANT: Each module script should check if model exists and create it if needed.
""" + python_version_note

        code_requirements = """Code requirements:
1) The script MUST start with these exact lines:
   from abaqus import *
   from abaqusConstants import *
2) Use standard imports like 'from abaqus import *'
3) NO Chinese comments
4) All object names must be clear and meaningful
5) For geometric selection, ALWAYS use getByBoundingBox(), NEVER use hardcoded indices like edges[0], faces[1]
6) Each script should begin by opening existing CAE file using mdb.openAcoustic() if needed
7) Use mdb.models['Model'] to access the model""" + no_fstring_note

        scripts = {}
        
        task_plan_json = json.dumps(task_plan, ensure_ascii=False, indent=2)
        
        for module in SCRIPT_MODULES:
            module_instruction = SCRIPT_MODULE_INSTRUCTIONS.get(module, "")
            
            prompt = """Generate ABAQUS script for the following module: """ + module.upper() + """

Module Description:
""" + module_instruction + """

Task Plan:
""" + task_plan_json + """

Working Directory: """ + working_dir + """

CRITICAL NAMING CONVENTION (MUST follow):
- Model name: '""" + model_name + """'
- Use EXACT names for Parts, Instances, Jobs as defined in task plan

Requirements:
""" + code_requirements + """

The script should:
1) Open the existing CAE file (use mdb.openAcoustic())
2) Continue building the model from where previous modules left off
3) Save the CAE file after completing this module

Please only output Python code, no other explanations. The script MUST start with:
```python
from abaqus import *
from abaqusConstants import *
```"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                extra_body=config.get_extra_body()
            )

            code = response.choices[0].message.content
            if "```python" in code:
                code = code.split("```python")[1].split("```")[0]
            elif "```" in code:
                code = code.split("```")[1].split("```")[0]
            
            scripts[module] = code.strip()

        return scripts

    def generate_module_script(self, task_plan: Dict[str, Any], module: str, working_dir: str = None, cae_file: str = None, cae_filename: str = None, previous_error: str = None, previous_script: str = None) -> str:
        """生成单个模块的脚本
        
        Args:
            task_plan: 任务计划字典
            module: 模块名称 (part/property/assembly/step/load/mesh/job)
            working_dir: 工作目录
            cae_file: CAE文件路径（可选，用于在现有模型上继续构建）
            cae_filename: CAE文件名（不含路径和扩展名，用于统一命名）
            previous_error: 上次执行的错误信息（用于重试时修正脚本）
            previous_script: 上一次生成的脚本内容（用于定位问题）
        """
        if working_dir is None:
            working_dir = config.get_working_dir()
        
        if cae_filename is None:
            cae_filename = task_plan.get("model_name", "Model")
        
        model_name = cae_filename  # 确保模型名称一致

        abaqus_version = config.get_abaqus_version()
        try:
            version_num = int(abaqus_version)
        except:
            version_num = 2020
        
        if version_num >= 2024:
            python_version_note = " Use Python 3 syntax."
            no_fstring_note = ""
        else:
            python_version_note = " Use Python 2.7 syntax (ABAQUS " + abaqus_version + ")."
            no_fstring_note = " DO NOT use f-strings, use string concatenation with + operator."

        system_prompt = """You are an ABAQUS Python scripting expert. Generate a script for ONLY ONE specific module as specified.
CRITICAL: You must ONLY generate code for the requested module. DO NOT generate code for other modules.
""" + python_version_note

        code_requirements = """Code requirements:
1) Must Import Modules:'from abaqus import *'and 'from abaqusConstants import *', and other required modules.
2) NO Chinese names or comments.  
3) All object names must be clear and meaningful
4) For geometric selection, ALWAYS use getByBoundingBox(), NEVER use hardcoded indices
5) If cae_file is provided, open it using: openMdb(pathName=cae_file)  # NOT mdb.openMdb(), use global function!
6) If cae_file is NOT provided (None), create a new model using mdb.Model(name='Model')
7) Use mdb.models['Model'] to access the model
8) CRITICAL: Save CAE file as '""" + cae_filename + """.cae' in working_dir using mdb.saveAs(pathName=working_dir + '/' + '""" + cae_filename + """.cae')
9) CRITICAL: Do NOT define any functions. Do NOT use 'if __name__ == \"__main__\":'. Write code that executes directly.
10) CRITICAL: Use the working_dir variable for file paths, do NOT hardcode absolute paths
11) CRITICAL: For SectionAssignment, boundary conditions and loads, region parameter MUST be a Set or Region object, NOT GeomSequence
    - For SectionAssignment: First create Set: part.Set(cells=part.cells.getByBoundingBox(...), name='AllCells')
      Then use Set: part.SectionAssignment(region=part.sets['AllCells'], sectionName='SectionName')
    - For BC/Load: Use rootAssembly.Set() to create sets, NOT instance.Set()!
      Correct: mdb.models['Model'].rootAssembly.Set(faces=instance.faces.getByBoundingBox(...), name='SetName')
      Then: mdb.models['Model'].EncastreBC(region=mdb.models['Model'].rootAssembly.sets['SetName'], ...)
    - WRONG: instance.Set(...)  # PartInstance has no Set method! Set can only be created on Part or Assembly level
    - WRONG: SectionAssignment(region=part.cells.getByBoundingBox(...))  # TypeError: found GeomSequence, expecting Region
    - WRONG: EncastreBC(region=instance.faces.getByBoundingBox(...))  # TypeError: found GeomSequence, expecting Region""" + no_fstring_note

        module_instruction = SCRIPT_MODULE_INSTRUCTIONS.get(module, "")
        
        task_plan_json = json.dumps(task_plan, ensure_ascii=False, indent=2)
        
        skills_content = self._load_skills()
        stage_skills_content = self._load_stage_skills(module, unified=False, working_dir=working_dir)
        
        if stage_skills_content:
            print(f"[CodeGenerator] Using skills for {module}: {self._get_stage_skill_names(module)}")
        
        cae_part = ""
        if cae_file:
            cae_part = "\n\nCAE File to continue building: " + cae_file + "\nModel name in CAE: " + model_name
        else:
            cae_part = "\n\nThis is the FIRST module. Create a new model using mdb.Model(name='" + model_name + "'). Do NOT use 'Model' as name!\nSave the CAE file as: " + cae_filename + ".cae"
        
        error_part = ""
        if previous_error:
            error_part = """

!!! CRITICAL: Previous execution FAILED. You MUST fix this error.

ERROR:
""" + previous_error + """

"""
            
            if previous_script:
                error_locating = self._extract_error_locating(previous_error, previous_script)
                if error_locating:
                    error_part += """
ERROR LOCATING:
""" + error_locating + """

"""
            
            common_errors = self.search_common_errors(previous_error)
            if common_errors:
                error_part += """
COMMON ERROR SOLUTIONS (Reference):
""" + common_errors + """

"""
            
            error_part += """FIX PREVIOUS ERROR!"""

        skills_part = ""
        if stage_skills_content:
            skills_part = """

STAGE-SPECIFIC SKILLS (Follow these rules for """ + module.upper() + """ stage):
""" + stage_skills_content + """

"""
        
        prompt = """Generate ABAQUS script for module: """ + module.upper() + """

CRITICAL: Model name is '""" + model_name + """'. Use this exact name when accessing model: mdb.models['""" + model_name + """']

!!! IMPORTANT - ONLY GENERATE CODE FOR THIS MODULE: """ + module.upper() + """ !!!
- DO NOT generate code for other modules (part, property, assembly, step, load, mesh, job)
- DO NOT create materials, sections, steps, loads, mesh, or jobs if they are not part of """ + module.upper() + """ module
- ONLY generate code related to """ + module.upper() + """ module based on the task plan
- After completing this module, save CAE file and STOP

Module Description:
""" + module_instruction + """

CRITICAL NAMING CONVENTION (MUST follow consistently across ALL stages):
- Model name: '""" + model_name + """'
- Use the EXACT same names for Parts, Instances, Jobs as defined in the task plan
- DO NOT create parts/instances/jobs with different names in different stages
- Example: If Part name is 'Plate', use 'Plate' consistently in all stages

Task Plan (extract ONLY the """ + module.upper() + """ related information):
""" + task_plan_json + """

Working Directory: """ + working_dir + """
CAE Filename: """ + cae_filename + """.cae""" + cae_part + error_part + skills_part + """

Requirements:
""" + code_requirements + """

Please only output Python code, no other explanations. The script MUST start with these exact lines:
```python
from abaqus import *
from abaqusConstants import *
```"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            extra_body=config.get_extra_body()
        )

        code = response.choices[0].message.content
        if "```python" in code:
            code = code.split("```python")[1].split("```")[0]
        elif "```" in code:
            code = code.split("```")[1].split("```")[0]

        return code.strip()

    def generate_job_script(self, model_name: str, job_name: str = None, working_dir: str = None) -> str:
        """生成ABAQUS作业提交脚本
        
        Args:
            model_name: 模型名称
            job_name: 作业名称
            working_dir: 工作目录
        """
        if working_dir is None:
            working_dir = config.get_working_dir()
        
        if job_name is None:
            job_name = "Job-" + model_name

        abaqus_version = config.get_abaqus_version()
        try:
            version_num = int(abaqus_version)
        except:
            version_num = 2020
        
        if version_num >= 2024:
            python_version_note = " Use Python 3 syntax."
            no_fstring_note = ""
        else:
            python_version_note = " Use Python 2.7 syntax (ABAQUS " + abaqus_version + ")."
            no_fstring_note = " DO NOT use f-strings, use string concatenation with + operator."

        system_prompt = """You are an ABAQUS Python scripting expert. Generate a job submission script for ABAQUS.
""" + python_version_note

        code_requirements = """Code requirements:
1) The script MUST start with these exact lines:
   from abaqus import *
   from abaqusConstants import *
2) NO Chinese names or comments.
3) Use mdb.models['""" + model_name + """'] to access the model
4) CRITICAL: Save CAE file using mdb.saveAs(pathName=working_dir + '/' + '""" + model_name + """.cae')
5) CRITICAL: Do NOT define any functions. Write code that executes directly.
6) CRITICAL: Use the working_dir variable for file paths, do NOT hardcode absolute paths""" + no_fstring_note

        task_plan = {
            "model_name": model_name,
            "job_name": job_name,
            "job": {
                "name": job_name,
                "model": model_name
            }
        }
        task_plan_json = json.dumps(task_plan, ensure_ascii=False, indent=2)

        skills_content = self._load_stage_skills('job', working_dir=working_dir)

        skills_part = ""
        if skills_content:
            skills_part = """

JOB SKILLS (Follow these rules for job creation and submission):
""" + skills_content

        prompt = """Generate ABAQUS Python script for JOB module.

Task Plan:
""" + task_plan_json + """

Working Directory: """ + working_dir + """
Model Name: """ + model_name + """
Job Name: """ + job_name + """

Requirements:
""" + code_requirements + """""" + skills_part + """

Please only output Python code, no other explanations. The script MUST start with these exact lines:
```python
from abaqus import *
from abaqusConstants import *
```"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            extra_body=config.get_extra_body()
        )

        code = response.choices[0].message.content
        if "```python" in code:
            code = code.split("```python")[1].split("```")[0]
        elif "```" in code:
            code = code.split("```")[1].split("```")[0]
        
        return code.strip()

    def modify_script(self, original_code: str, modification_request: str) -> str:
        """根据修改请求调整脚本"""
        system_prompt = config.get_code_generator_system_prompt()

        prompt = """Please modify the following ABAQUS Python script:

Original code:
```python
""" + original_code + """
```

Modification request: """ + modification_request + """

Please output the modified complete Python code."""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            extra_body=config.get_extra_body()
        )

        code = response.choices[0].message.content
        if "```python" in code:
            code = code.split("```python")[1].split("```")[0]
        elif "```" in code:
            code = code.split("```")[1].split("```")[0]

        return code.strip()
