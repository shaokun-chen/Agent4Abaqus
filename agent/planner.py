"""任务规划器：将用户需求分解为可执行的ABAQUS任务步骤"""

import os
import sys
from pathlib import Path
from typing import Dict, List, Any
import json

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from openai import OpenAI
from utils.config import config


SKILL_MAPPING = {
    "part": {
        "solid": ["part/create/solid.md", "part/sketch/sketch.md", "auxiliary/set.md", "auxiliary/surface.md"],
        "shell": ["part/create/shell.md", "part/sketch/sketch.md", "auxiliary/set.md", "auxiliary/surface.md"],
        "wire": ["part/create/wire.md", "part/sketch/sketch.md", "auxiliary/set.md"],
        "import": ["part/create/solid.md"]
    },
    "property": {
        "material": ["property/material.md/elastic.md", "property/material.md/plastic.md", "property/material.md/density.md", "property/material.md/thermal.md", "property/material.md/hyperelastic.md", "property/material.md/damage.md"],
        "section_solid": ["property/section.md/solid.md", "property/assign/direct_assign.md"],
        "section_shell": ["property/section.md/shell.md", "property/assign/direct_assign.md"],
        "section_beam": ["property/section.md/beam.md", "property/assign/direct_assign.md"],
        "composite": ["property/section.md/solid.md", "property/section.md/composite.md"]
    },
    "assembly": {
        "instance": ["assembly/instance.md", "assembly/translate.md"],
        "pattern": ["assembly/pattern.md"]
    },
    "step": {
        "static": ["step/static_step.md", "step/output.md"],
        "dynamic": ["step/implicit_dynamic.md", "step/output.md"],
        "explicit": ["step/explicit_step.md", "step/output.md"],
        "frequency": ["step/freq_step.md", "step/linear_perturbation.md", "step/output.md"],
        "buckle": ["step/buckle_step.md", "step/linear_perturbation.md", "step/output.md"],
        "riks": ["step/riks.md", "step/output.md"],
        "heat_transfer": ["step/heat_step.md", "step/output.md"],
        "coupled_temp_disp": ["step/couple_temp_disp.md", "step/output.md"]
    },
    "load": {
        "displacement": ["load/bc/disp.md", "auxiliary/set.md"],
        "velocity": ["load/bc/vel.md", "auxiliary/set.md"],
        "acceleration": ["load/bc/acc.md", "auxiliary/set.md"],
        "temperature_bc": ["load/bc/temp.md", "auxiliary/set.md"],
        "pressure": ["load/load/pressure.md", "auxiliary/surface.md"],
        "force": ["load/load/con_force.md", "auxiliary/set.md"],
        "moment": ["load/load/moment.md", "auxiliary/set.md"],
        "body_force": ["load/load/body_force.md", "auxiliary/set.md"],
        "gravity": ["load/load/gravity.md", "auxiliary/set.md"],
        "thermal": ["load/load/thermal_load.md", "auxiliary/surface.md"],
        "heat_flux": ["load/load/heat_flux.md", "auxiliary/surface.md"],
        "bolt_load": ["load/load/bolt_load.md", "auxiliary/set.md"],
        "pipe_pressure": ["load/load/pipe_pressure.md", "auxiliary/set.md"],
        "shell_edge": ["load/load/shell_edge_load.md", "auxiliary/set.md"],
        "predefined_temp": ["load/pre_field/temp.md", "auxiliary/set.md"],
        "init_state": ["load/pre_field/init_state.md", "auxiliary/set.md"]
    },
    "mesh": {
        "solid": ["mesh/part_mesh/solid_mesh.md", "mesh/elem_type/solid_type.md"],
        "shell": ["mesh/part_mesh/shell_mesh.md", "mesh/elem_type/shell_type.md"],
        "wire": ["mesh/part_mesh/wire_mesh.md", "mesh/elem_type/wire_type.md"],
        "assembly": ["mesh/assem_mesh/assem_mesh.md"]
    },
    "interaction": {
        "surface_contact": ["interaction/contact/surf2surf_contact.md", "auxiliary/surface.md"],
        "self_contact": ["interaction/contact/self_contact.md", "auxiliary/surface.md"],
        "general_contact": ["interaction/contact/general_contact.md"],
        "tie": ["interaction/constraint/tie.md", "auxiliary/surface.md"],
        "coupling": ["interaction/constraint/coupling.md", "auxiliary/set.md", "auxiliary/surface.md"],
        "rigid": ["interaction/constraint/rigid.md", "auxiliary/set.md"],
        "spring": ["interaction/special/spring.md", "auxiliary/set.md"],
        "inertia": ["interaction/special/inertia.md", "auxiliary/set.md"]
    }
}


class Planner:
    """任务规划器：将用户需求分解为可执行的ABAQUS任务步骤"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or config.get_api_key()
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=config.get_base_url()
        )
        self.model = config.get_model()

    def analyze_requirement(self, user_input: str) -> Dict[str, Any]:
        """分析用户需求，返回按模块分组的任务规划"""
        demand_skill = self._load_demand_skill()
        system_prompt = config.get_planner_system_prompt()

        prompt = f"""Analyze the following user requirement and output a structured task plan grouped by modules.

=== DEMAND.JSON REFERENCE ===
{demand_skill}
================================

User Requirement: """ + user_input + """

Output JSON format with the following structure:
{{
  "description": "Brief description of the simulation task",
  "model_name": "ModelName (no spaces, PascalCase)",
  "general": {{
    "unit_system": "SI" | "mm-t-s" | "cm-g-s"
  }},
  "part": [
    {
      "type": "solid/shell/beam/import",
      "name": "PartName",
      "geometry": {
        "shape": "box/cylinder/plate/etc",
        "dimensions": {"length": 1.0, "width": 0.5, "height": 0.1}
      }
    }
  ],
  "property": {
    "materials": [
      {
        "name": "Steel",
        "type": "elastic",
        "properties": {
          // For elastic isotropic: E, nu
          // For elastic lamina: E1, E2, nu12, G12, G13, G23
          // For plastic: E, nu, yield_strength
          // For density: rho
          "E": 2.1e11,
          "nu": 0.3,
          "rho": 7850.0
        }
      }
    ],
    "section": [
      {
        "type": "solid/shell/beam/composite",
        "name": "SectionName",
        "layup": {  // Only for composite
          "plies": [{"angle": 0, "thickness": 0.001}]
        }
      }
    ],
    "assign": [
      {
        "part": "PartName",
        "section": "SectionName"
      }
    ]
  },
  "assembly": {
    "instances": [
      {"part": "PartName", "name": "Part-1", "position": [0, 0, 0]}
    ]
  },
  "step": [
    {
      "name": "LoadStep",
      "type": "static",
      "time_period": 1.0,
      "description": "Main load step"
    }
  ],
  "interaction": {
    "needed": false,
    "contacts": [
      {
        "name": "Contact-1",
        "type": "surface-to-surface",
        "master": "PartName-Master",
        "slave": "PartName-Slave",
        "friction": 0.0,
        "interaction_property": "Frictionless"
      }
    ],
    "constraints": [
      {
        "name": "Tie-1",
        "type": "tie",
        "master": "PartName-Master",
        "slave": "PartName-Slave",
        "position_tolerance": 0.0
      }
    ]
  },
  "load": {
    "boundary_conditions": [
      {"name": "BC-Fixed", "type": "encastre", "location": "face at x=0", "description": "Fixed support"}
    ],
    "loads": [
      {"name": "Load-1", "type": "force", "magnitude": 1000, "location": "face at x=1", "direction": [1, 0, 0], "description": "Applied load"}
    ]
  },
  "mesh": {
    "part": "PartName",
    "element_type": "C3D8R",
    "size": 0.01,
    "technique": "free"
  },
  "optimization": {
    "needed": false,
    "objective": null,
    "constraints": []
  },
  "job": {
    "name": "Job-1",
    "description": "Analysis job",
    "cpus": 1
  }
}

IMPORTANT:
1. Only output JSON, no other text
2. All numerical values should match the selected unit_system:
   - SI: m, Pa, N, kg, kg/m³
   - mm-t-s: mm, MPa, N, ton, ton/mm³ (RECOMMENDED for most mechanical analysis)
   - cm-g-s: cm, dyne/cm², dyne, g, g/cm³
3. Set interaction.needed to true if contact analysis is required (multiple parts, contact surfaces, etc.)
4. interaction type can be: surface-to-surface, self-contact, edge-to-edge, etc.
5. For multiple steps, use step array with incremental names (Step-1, Step-2, etc.)
6. Set optimization.needed to true if optimization is mentioned in requirements
7. Use getByBoundingBox coordinates for boundary conditions and loads locations
8. model_name should be a valid identifier (no spaces, starts with letter)
9. Include "general" section with unit_system selection"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            extra_body=config.get_extra_body()
        )

        result = json.loads(response.choices[0].message.content)
        return result

    def generate_use_skill(self, task_plan: Dict[str, Any], max_retries: int = 3) -> Dict[str, Any]:
        """根据task_plan生成use_skill.json"""
        skill_tree = self._load_SKILL()
        
        for attempt in range(max_retries):
            prompt = self._build_use_skill_prompt(task_plan, skill_tree)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an ABAQUS expert. Generate use_skill.json based on the task plan and SKILL.md reference."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1
            )
            
            content = response.choices[0].message.content
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            
            try:
                use_skill = json.loads(content)
                errors = self._validate_use_skill(use_skill)
                if not errors:
                    return use_skill
                else:
                    print(f"[generate_use_skill] Validation errors (attempt {attempt + 1}/{max_retries}):")
                    for err in errors:
                        print(f"  - {err}")
                    if attempt < max_retries - 1:
                        print("[generate_use_skill] Retrying with corrected prompt...")
            except json.JSONDecodeError as e:
                print(f"[generate_use_skill] JSON decode error (attempt {attempt + 1}/{max_retries}): {e}")
        
        print("[generate_use_skill] Max retries reached, returning empty dict")
        return {}
    
    def _build_use_skill_prompt(self, task_plan: Dict[str, Any], skill_tree: str) -> str:
        """构建生成use_skill的prompt"""
        task_plan_json = json.dumps(task_plan, ensure_ascii=False, indent=2)
        
        prompt = f"""Based on the following task plan and the available skills reference, generate a use_skill.json file that lists the skill files needed for each stage.

=== AVAILABLE SKILLS REFERENCE ===
{skill_tree}
================================

Task Plan:
{task_plan_json}

Generate a use_skill.json with the following structure:
{{
    "part": ["part/create/solid.md", "auxiliary/set.md", ...],
    "property": ["property/material.md/elastic.md", ...],
    "assembly": ["assembly/instance.md", ...],
    "step": ["step/static_step.md", ...],
    "load": ["load/bc/disp.md", "auxiliary/set.md", "auxiliary/surface.md", ...],
    "mesh": ["mesh/part_mesh/solid_mesh.md", ...],
    "interaction": ["interaction/contact/surf2surf_contact.md", ...],
    "job": ["job/job.md", ...]
}}

IMPORTANT RULES:
1. Only include stages that are actually needed in the task plan
2. Match the element type (solid/shell/wire) to the correct mesh skill:
   - For solid parts: use mesh/part_mesh/solid_mesh.md and mesh/elem_type/solid_type.md
   - For shell parts: use mesh/part_mesh/shell_mesh.md and mesh/elem_type/shell_type.md
   - For wire parts: use mesh/part_mesh/wire_mesh.md and mesh/elem_type/wire_type.md
3. Match the part type (solid/shell/wire) to the correct part creation skill
4. For load module, ALWAYS include: auxiliary/set.md and auxiliary/surface.md for region selection
5. Use the correct property skill based on what materials are defined
6. Output ONLY valid JSON, no additional text
7. All file paths must exist in the skills/ directory (use the structure above as reference)
8. COMPOSITE MATERIALS: If the task involves composite, laminate, layered materials, or multi-layer materials:
   - Use property/section.md/composite.md instead of property/assign/sec_assign.md
   - Use property/section.md/shell.md for shell sections
   - Use mesh/part_mesh/shell_mesh.md and mesh/elem_type/shell_type.md for meshing
   - Include property/assign/orientation.md if fiber orientation is needed

Now generate the use_skill.json:"""
        return prompt
    
    def _load_SKILL(self) -> str:
        """加载SKILL.md的内容"""
        try:
            skills_path = project_root / "skills" / "SKILL.md"
            with open(skills_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"[Planner] Error loading SKILL.md: {e}")
            return ""

    def _load_demand_skill(self) -> str:
        """加载demand.md的内容"""
        try:
            demand_path = project_root / "skills" / "demand.md"
            with open(demand_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"[Planner] Error loading demand.md: {e}")
            return ""
    
    def _validate_use_skill(self, use_skill: Dict[str, Any]) -> List[str]:
        """检查use_skill.json中的路径是否存在"""
        errors = []
        skills_base = project_root / "skills"
        
        for stage, skill_files in use_skill.items():
            if not isinstance(skill_files, list):
                errors.append(f"Stage '{stage}': must be a list, got {type(skill_files).__name__}")
                continue
            
            for skill_file in skill_files:
                skill_path = skills_base / skill_file
                if not skill_path.is_file():
                    errors.append(f"Stage '{stage}': file not found: {skill_file}")
        
        return errors

    def refine_plan(self, original_plan: Dict[str, Any], feedback: str) -> Dict[str, Any]:
        """根据反馈优化任务规划"""
        system_prompt = config.get_planner_system_prompt()

        prompt = """Please optimize the following task plan based on user feedback:

Original Plan:
""" + json.dumps(original_plan, indent=2, ensure_ascii=False) + """

User Feedback: """ + feedback + """

Output the optimized JSON format task plan with the same structure.
Only output JSON, no other text."""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            extra_body=config.get_extra_body()
        )

        result = json.loads(response.choices[0].message.content)
        return result
