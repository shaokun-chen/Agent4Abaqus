"""Template Generator - Integrates all module templates"""

from typing import Dict, Any
import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from templates.Part.beam import create_beam_part, create_rectangular_beam_section
from templates.Part.shell import create_rectangular_plate_part, create_cylindrical_shell_part
from templates.Part.solid import create_block_part, create_cylinder_part
from templates.Property.material import create_elastic_material
from templates.Property.section import create_homogeneous_shell_section, create_solid_section
from templates.Assembly.assembly import create_instance
from templates.Mesh.mesh import seed_part, generate_mesh
from templates.Load.boundary import create_pinned_support, create_fixed_support
from templates.Load.load import create_concentrated_force, create_pressure_load
from templates.Step.step import create_static_step, create_frequency_step
from templates.Job.job import create_complete_job_script


def generate_beam_model(
    model_name: str = 'BeamModel',
    length: float = 10.0,
    width: float = 0.2,
    height: float = 0.4,
    load: float = 10000.0,
    working_dir: str = '.',
    material_name: str = 'Steel',
    youngs_modulus: float = 210e9,
    poisson_ratio: float = 0.3,
    density: float = 7850.0,
    element_size: float = 0.5
) -> str:
    """
    Generate complete beam model script

    Args:
        model_name: Model name
        length: Beam length
        width: Section width
        height: Section height
        load: Concentrated load magnitude
        working_dir: Working directory
        material_name: Material name
        youngs_modulus: Young's modulus
        poisson_ratio: Poisson's ratio
        density: Density
        element_size: Element size

    Returns:
        Complete ABAQUS Python script
    """
    code = '''#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""ABAQUS beam model script"""

import os

workingDir = ''' + repr(working_dir) + '''
if os.path.exists(workingDir):
    os.chdir(workingDir)

from abaqus import *
from abaqusConstants import *
from caeModules import *

'''

    code += create_beam_part(model_name, length)

    code += create_elastic_material(
        model_name,
        material_name,
        youngs_modulus,
        poisson_ratio,
        density
    )

    code += create_rectangular_beam_section(model_name, 'BeamSection', width, height)

    code += create_instance(model_name, 'Beam', 'Beam-1')

    code += create_pinned_support(model_name, 'Beam-1', 'Pinned-Left', (0.0, 0.0, 0.0))
    code += create_pinned_support(model_name, 'Beam-1', 'Pinned-Right', (length, 0.0, 0.0))

    code += create_static_step(model_name, 'Step-1', 'Initial', 'Static analysis')

    code += create_concentrated_force(
        model_name,
        'Beam-1',
        'Load-Center',
        (length/2, 0.0, 0.0),
        (0.0, -load, 0.0),
        'Step-1'
    )

    code += seed_part(model_name, 'Beam', element_size)
    code += generate_mesh(model_name, 'Beam', 'B31')

    code += create_complete_job_script(model_name, 'Job-1', working_dir, 1, True)

    return code


def generate_plate_model(
    model_name: str = 'PlateModel',
    length: float = 2.0,
    width: float = 1.0,
    thickness: float = 0.01,
    pressure: float = 1000.0,
    working_dir: str = '.',
    material_name: str = 'Steel',
    youngs_modulus: float = 210e9,
    poisson_ratio: float = 0.3,
    density: float = 7850.0,
    element_size: float = 0.1,
    mesh_type: str = 'S4R'
) -> str:
    """
    Generate complete plate model script

    Args:
        model_name: Model name
        length: Plate length
        width: Plate width
        thickness: Plate thickness
        pressure: Pressure magnitude
        working_dir: Working directory
        material_name: Material name
        youngs_modulus: Young's modulus
        poisson_ratio: Poisson's ratio
        density: Density
        element_size: Element size
        mesh_type: Mesh type

    Returns:
        Complete ABAQUS Python script
    """
    code = '''#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""ABAQUS plate model script"""

import os

workingDir = ''' + repr(working_dir) + '''
if os.path.exists(workingDir):
    os.chdir(workingDir)

from abaqus import *
from abaqusConstants import *
from caeModules import *

'''

    code += create_rectangular_plate_part(model_name, length, width)

    code += create_elastic_material(
        model_name,
        material_name,
        youngs_modulus,
        poisson_ratio,
        density
    )

    code += create_homogeneous_shell_section(model_name, 'ShellSection', material_name, thickness)

    code += create_instance(model_name, 'Plate', 'Plate-1')

    code += create_pinned_support(model_name, 'Plate-1', 'Pinned-Left', (0.0, width/2, 0.0))
    code += create_pinned_support(model_name, 'Plate-1', 'Pinned-Right', (length, width/2, 0.0))

    code += create_static_step(model_name, 'Step-1', 'Initial', 'Static analysis')

    code += create_pressure_load(model_name, 'Plate-1', 'Pressure', pressure, 'Step-1')

    code += seed_part(model_name, 'Plate', element_size)
    code += generate_mesh(model_name, 'Plate', mesh_type)

    code += create_complete_job_script(model_name, 'Job-1', working_dir, 1, True)

    return code


def generate_cylindrical_shell_model(
    model_name: str = 'CylindricalShellModel',
    radius: float = 1.0,
    length: float = 2.0,
    thickness: float = 0.01,
    pressure: float = 1000.0,
    working_dir: str = '.',
    material_name: str = 'Steel',
    youngs_modulus: float = 210e9,
    poisson_ratio: float = 0.3,
    density: float = 7850.0,
    element_size: float = 0.1,
    mesh_type: str = 'S4R'
) -> str:
    """
    Generate complete cylindrical shell model script

    Args:
        model_name: Model name
        radius: Cylinder radius
        length: Cylinder length
        thickness: Shell thickness
        pressure: External pressure magnitude
        working_dir: Working directory
        material_name: Material name
        youngs_modulus: Young's modulus
        poisson_ratio: Poisson's ratio
        density: Density
        element_size: Element size
        mesh_type: Mesh type

    Returns:
        Complete ABAQUS Python script
    """
    code = '''#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""ABAQUS cylindrical shell model script"""

import os

workingDir = ''' + repr(working_dir) + '''
if os.path.exists(workingDir):
    os.chdir(workingDir)

from abaqus import *
from abaqusConstants import *
from caeModules import *

'''

    code += create_cylindrical_shell_part(model_name, radius, length, 360.0)

    code += create_elastic_material(
        model_name,
        material_name,
        youngs_modulus,
        poisson_ratio,
        density
    )

    code += create_homogeneous_shell_section(model_name, 'ShellSection', material_name, thickness)

    code += create_instance(model_name, 'CylindricalShell', 'CylindricalShell-1')

    code += create_fixed_support(model_name, 'CylindricalShell-1', 'Fixed-Bottom', (radius, 0.0, 0.0))
    code += create_fixed_support(model_name, 'CylindricalShell-1', 'Fixed-Top', (radius, 0.0, length))

    code += create_static_step(model_name, 'Step-1', 'Initial', 'Static analysis')

    code += create_pressure_load(model_name, 'CylindricalShell-1', 'Pressure', pressure, 'Step-1')

    code += seed_part(model_name, 'CylindricalShell', element_size)
    code += generate_mesh(model_name, 'CylindricalShell', mesh_type)

    code += create_complete_job_script(model_name, 'Job-1', working_dir, 1, True)

    return code
