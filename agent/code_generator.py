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
    "part": """Part Module:
- Create 2D or 3D parts using sketch or geometry
- Use mdb.models['Model'].Part() 
- For 2D: use sketch, datum plane, shell
- For 3D: use extrusion, revolution, sweep
- Set part name clearly
- After creating parts, save CAE file""",

    "property": """Property Module:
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
- Save CAE file after completing this module""",

    "assembly": """Assembly Module:
- Create assembly using mdb.models['Model'].Assembly()
- Instance parts into assembly using rootAssembly.Instance()
- Use datum planes and coordinate systems
- IMPORTANT: Use getByBoundingBox() or getByCenter() for geometric selection
- Save CAE file after completing this module""",

    "step": """Step Module:
- Create analysis steps using mdb.models['Model'].ExplicitStep() or StaticStep()
- Configure step output requests
- Set step parameters (time period, initial increment, etc.)
- Save CAE file after completing this module""",

    "interaction": """Interaction Module:
- Create contact interactions using mdb.models['Model'].ContactTable()
- Define contact properties using mdb.models['Model'].InteractionProperty()
- Create interactions between surfaces
- Define surface-to-surface contact, self-contact, etc.
- IMPORTANT: Use getByBoundingBox() for region selection
- Save CAE file after completing this module""",

    "load": """Load Module:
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
- Save CAE file after completing this module""",

    "mesh": """Mesh Module:
- Generate mesh on parts/assembly
- Set mesh controls (element shape, technique)
- Set mesh size
- IMPORTANT: Use mesh controls appropriately for the geometry
- For setElementType(), the regions parameter must be a GeomSequence (like part.faces), NOT a Set
- Example: part.setElementType(elemTypes=(ElemType(elemCode=S4R, elemLibrary=STANDARD),), regions=part.faces)
- WRONG: part.setElementType(..., regions=(part.sets['SetName'],))  # This causes TypeError
- Save CAE file after completing this module""",

    "optimization": """Optimization Module:
- Create optimization task using mdb.models['Model'].OptimizationTask()
- Define objective function
- Create design responses
- Define optimization constraints
- Save CAE file after completing this module""",

    "job": """Job Module:
- Create job using mdb.Job()
- Save CAE file using mdb.saveAs()
- Write INP file using mdb.jobs[job_name].writeInput()
- Submit job using mdb.jobs[job_name].submit()
- Wait for completion using mdb.jobs[job_name].waitForCompletion()""",
}


class CodeGenerator:
    """ABAQUS Python脚本生成器"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or config.get_api_key()
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=config.get_base_url()
        )
        self.model = config.get_model()
        self.model_name = "Model"
        self._skills_content = None
        self._skills_loaded = False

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
    
    def _load_stage_skills(self, module: str = None) -> str:
        """加载指定阶段的专用 skills
        
        Args:
            module: 当前模块名称 (part/property/assembly/step/load/mesh/job)
        """
        if not module:
            return ""
        
        stage_skill_map = {
            "part": "skill_part.md",
            "property": "skill_property.md",
            "assembly": "skill_assembly.md",
            "step": "skill_step.md",
            "load": "skill_load.md",
            "mesh": "skill_mesh.md",
            "job": "skill_job.md",
            "interaction": "skill_interaction.md",
        }
        
        skill_file = stage_skill_map.get(module.lower())
        if not skill_file:
            print(f"[CodeGenerator] No specific skill for module: {module}")
            return ""
        
        try:
            skills_path = Path(__file__).parent.parent / "skills" / skill_file
            if skills_path.exists():
                with open(skills_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                print(f"[CodeGenerator] Loaded stage skill: {skill_file}")
                return content
            else:
                print(f"[CodeGenerator] WARNING: Stage skill file not found: {skills_path}")
        except Exception as e:
            print(f"[CodeGenerator] ERROR loading stage skill: {e}")
        return ""
    
    def _detect_error_stage(self, error: str) -> str:
        """根据错误信息判断属于哪个阶段
        
        Args:
            error: 错误信息
            
        Returns:
            阶段名称 (part/property/assembly/step/load/mesh/job)
            优先级: job > mesh > load > step > assembly > property > part
        """
        error_lower = error.lower()
        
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
        
        skills_content = self._load_skills()
        
        error_part = ""
        if previous_error:
            error_part = """

!!! CRITICAL: Previous execution FAILED. You MUST fix this error.

ERROR:
""" + previous_error + """

"""
            
            if previous_script:
                truncated_script = previous_script[-3000:] if len(previous_script) > 3000 else previous_script
                error_part += """
PREVIOUS SCRIPT (for reference):
""" + truncated_script + """

"""
            
            error_part += """FIX PREVIOUS ERROR!"""
        
        skills_part = ""
        if skills_content:
            stage_skill_content = ""
            
            if previous_error:
                detected_stage = self._detect_error_stage(previous_error)
                if detected_stage:
                    stage_skill_content = self._load_stage_skills(detected_stage)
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

Requirements:
""" + code_requirements + """

Please only output Python code, no other explanations."""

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
1) Use standard imports like 'from abaqus import *'
2) NO Chinese comments
3) All object names must be clear and meaningful
4) For geometric selection, ALWAYS use getByBoundingBox(), NEVER use hardcoded indices like edges[0], faces[1]
5) Each script should begin by opening existing CAE file using mdb.openAcoustic() if needed
6) Use mdb.models['Model'] to access the model""" + no_fstring_note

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

Requirements:
""" + code_requirements + """

The script should:
1) Open the existing CAE file (use mdb.openAcoustic())
2) Continue building the model from where previous modules left off
3) Save the CAE file after completing this module

Please only output Python code, no other explanations."""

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

        system_prompt = """You are an ABAQUS Python scripting experts. Generate a script for a specific module.
""" + python_version_note

        code_requirements = """Code requirements:
1) Use standard imports like 'from abaqus import *'
2) NO Chinese comments  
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
        stage_skills_content = self._load_stage_skills(module)
        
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
                truncated_script = previous_script[-2000:] if len(previous_script) > 2000 else previous_script
                error_part += """
PREVIOUS SCRIPT (for reference):
""" + truncated_script + """

"""
            
            error_part += """
QUICK FIX RULES:
- 'PartInstance' no Set method -> Use rootAssembly.Set()
- TypeError region -> Create Set first: part.Set(...), then use part.sets['Name']
- TypeError regions Set->Geom -> Use part.cells, NOT Set
- TypeError regions Cell->Set -> Create Set first
- NameError -> Check imports: from abaqus import *; from abaqusConstants import *
- Use getByBoundingBox() NOT [0], [1]
- StaticStep: Use previous='Initial', NOT previousStepName='Initial'"""

        skills_part = ""
        if stage_skills_content:
            skills_part = """

STAGE-SPECIFIC SKILLS (Follow these rules for """ + module.upper() + """ stage):
""" + stage_skills_content + """

"""
        
        prompt = """Generate ABAQUS script for module: """ + module.upper() + """

CRITICAL: Model name is '""" + model_name + """'. Use this exact name when accessing model: mdb.models['""" + model_name + """']

Module Description:
""" + module_instruction + """

Task Plan:
""" + task_plan_json + """

Working Directory: """ + working_dir + """
CAE Filename: """ + cae_filename + """.cae""" + cae_part + error_part + skills_part + """

Requirements:
""" + code_requirements + """

Please only output Python code, no other explanations."""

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

    def generate_job_script(self, model_name: str, job_name: str = None) -> str:
        """生成ABAQUS作业提交脚本"""
        if job_name is None:
            job_name = "Job-" + model_name

        script = '''#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""ABAQUS作业提交脚本"""

from abaqus import *
from abaqusConstants import *
from job import *
import os

# 创建并提交作业
model_name = \'''' + model_name + '''\'
job_name = \'''' + job_name + '''\'

# 创建作业
mdb.Job(name=job_name, model=model_name, description='', type=ANALYSIS,
        atTime=None, waitMinutes=0, waitHours=0, queue=None, memory=90,
        memoryUnits=PERCENTAGE, getMemoryFromAnalysis=True,
        explicitPrecision=SINGLE, nodalOutputPrecision=SINGLE, echoPrint=OFF,
        modelPrint=OFF, contactPrint=OFF, historyPrint=OFF,
        userSubroutine='', scratch='', resultsFormat=ODB, multiprocessingMode=DEFAULT,
        numCpus=1, numGPUs=0)

# 提交作业
mdb.jobs[job_name].submit(consistencyChecking=OFF)

# 等待作业完成
mdb.jobs[job_name].waitForCompletion()

print("Job " + job_name + " completed")
'''
        return script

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
