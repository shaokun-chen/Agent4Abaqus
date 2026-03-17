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
        system_prompt = config.get_planner_system_prompt()

        prompt = """Analyze the following user requirement and output a structured task plan grouped by modules.

User Requirement: """ + user_input + """

Output JSON format with the following structure:
{
  "description": "Brief description of the simulation task",
  "model_name": "ModelName (no spaces, PascalCase)",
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
    "material": [
      {
        "name": "Steel",
        "elastic_modulus": 2.1e11,
        "poisson_ratio": 0.3,
        "density": 7850
      }
    ],
    "section": [
      {
        "type": "solid/shell/beam",
        "name": "SectionName"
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
    "cpus": 4
  }
}

IMPORTANT:
1. Only output JSON, no other text
2. All numerical values in SI units (m, Pa, N, kg)
3. Set interaction.needed to true if contact analysis is required (multiple parts, contact surfaces, etc.)
4. interaction type can be: surface-to-surface, self-contact, edge-to-edge, etc.
5. For multiple steps, use step array with incremental names (Step-1, Step-2, etc.)
6. Set optimization.needed to true if optimization is mentioned in requirements
7. Use getByBoundingBox coordinates for boundary conditions and loads locations
8. model_name should be a valid identifier (no spaces, starts with letter)"""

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

    def format_plan_summary(self, plan: Dict[str, Any]) -> str:
        """格式化任务规划为可读的JSON摘要"""
        lines = []
        lines.append("=" * 60)
        lines.append("Simulation Parameters Confirmation (JSON Format)")
        lines.append("=" * 60)
        
        lines.append("\n" + json.dumps(plan, indent=2, ensure_ascii=False))
        
        lines.append("\n" + "=" * 60)
        lines.append("Summary:")
        lines.append("=" * 60)
        
        parts = plan.get('part', [])
        if not isinstance(parts, list):
            parts = [parts] if parts else []
        
        lines.append("\n[Parts] (" + str(len(parts)) + ")")
        for i, part in enumerate(parts):
            lines.append(f"  Part {i+1}: {part.get('name', 'N/A')}")
            lines.append(f"    Type: {part.get('type', 'N/A')}")
            geom = part.get('geometry', {})
            if geom:
                lines.append(f"    Shape: {geom.get('shape', 'N/A')}")
                dims = geom.get('dimensions', {})
                for k, v in dims.items():
                    lines.append(f"      {k}: {str(v)} m")
        
        prop = plan.get('property', {})
        materials = prop.get('material', [])
        if not isinstance(materials, list):
            materials = [materials] if materials else []
        
        lines.append("\n[Materials] (" + str(len(materials)) + ")")
        for i, mat in enumerate(materials):
            lines.append(f"  Material {i+1}: {mat.get('name', 'N/A')}")
            lines.append(f"    E: {mat.get('elastic_modulus', 0)} Pa")
            lines.append(f"    nu: {mat.get('poisson_ratio', 0)}")
            if 'density' in mat:
                lines.append(f"    rho: {mat.get('density', 0)} kg/m³")
        
        sections = prop.get('section', [])
        if not isinstance(sections, list):
            sections = [sections] if sections else []
        
        lines.append("\n[Sections] (" + str(len(sections)) + ")")
        for i, sec in enumerate(sections):
            lines.append(f"  Section {i+1}: {sec.get('name', 'N/A')} ({sec.get('type', 'N/A')})")
        
        assigns = prop.get('assign', [])
        if not isinstance(assigns, list):
            assigns = [assigns] if assigns else []
        
        lines.append("\n[Section Assignments] (" + str(len(assigns)) + ")")
        for i, assign in enumerate(assigns):
            lines.append(f"  {assign.get('part', 'N/A')} -> {assign.get('section', 'N/A')}")
        
        steps = plan.get('step', [])
        if not isinstance(steps, list):
            steps = [steps] if steps else []
        
        lines.append("\n[Steps] (" + str(len(steps)) + ")")
        for i, step in enumerate(steps):
            lines.append(f"  Step {i+1}: {step.get('name', 'N/A')}")
            lines.append(f"    Type: {step.get('type', 'N/A')}")
            lines.append(f"    Time Period: {step.get('time_period', 'N/A')}")
        
        interaction = plan.get('interaction', {})
        lines.append("\n[Interaction]")
        lines.append("  Needed: " + str(interaction.get('needed', False)))
        
        contacts = interaction.get('contacts', [])
        if not isinstance(contacts, list):
            contacts = [contacts] if contacts else []
        
        if contacts:
            lines.append("  Contacts (" + str(len(contacts)) + ")")
            for i, contact in enumerate(contacts):
                lines.append(f"    {i+1}. {contact.get('name', 'N/A')}")
                lines.append(f"       Type: {contact.get('type', 'N/A')}")
                lines.append(f"       Master: {contact.get('master', 'N/A')}")
                lines.append(f"       Slave: {contact.get('slave', 'N/A')}")
                if 'friction' in contact:
                    lines.append(f"       Friction: {contact.get('friction', 0)}")
        
        constraints = interaction.get('constraints', [])
        if not isinstance(constraints, list):
            constraints = [constraints] if constraints else []
        
        if constraints:
            lines.append("  Constraints (" + str(len(constraints)) + ")")
            for i, constraint in enumerate(constraints):
                lines.append(f"    {i+1}. {constraint.get('name', 'N/A')}")
                lines.append(f"       Type: {constraint.get('type', 'N/A')}")
                lines.append(f"       Master: {constraint.get('master', 'N/A')}")
                lines.append(f"       Slave: {constraint.get('slave', 'N/A')}")
                if 'position_tolerance' in constraint:
                    lines.append(f"       Tolerance: {constraint.get('position_tolerance', 0)}")
        
        load = plan.get('load', {})
        bcs = load.get('boundary_conditions', [])
        loads = load.get('loads', [])
        lines.append("\n[Load]")
        lines.append("  Boundary Conditions: " + str(len(bcs)))
        for bc in bcs:
            lines.append("    - " + bc.get('name', '') + ": " + bc.get('type', '') + " @ " + bc.get('location', ''))
        lines.append("  Loads: " + str(len(loads)))
        for ld in loads:
            lines.append("    - " + ld.get('name', '') + ": " + ld.get('type', '') + " = " + str(ld.get('magnitude', 0)))
        
        mesh = plan.get('mesh', {})
        lines.append("\n[Mesh]")
        lines.append("  Element Type: " + mesh.get('element_type', 'N/A'))
        lines.append("  Size: " + str(mesh.get('size', 0)) + " m")
        
        optimization = plan.get('optimization', {})
        lines.append("\n[Optimization]")
        lines.append("  Needed: " + str(optimization.get('needed', False)))
        
        job = plan.get('job', {})
        lines.append("\n[Job]")
        lines.append("  Name: " + job.get('name', 'N/A'))
        
        lines.append("\n" + "=" * 60)
        return "\n".join(lines)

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
