"""Section Property Template"""

from typing import Dict, Any


def create_homogeneous_shell_section(
    model_name: str = 'Model',
    section_name: str = 'ShellSection',
    material_name: str = 'Steel',
    thickness: float = 0.01
) -> str:
    """
    Create homogeneous shell section

    Args:
        model_name: Model name
        section_name: Section name
        material_name: Material name
        thickness: Thickness

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Shell Section
# ============================================================================
print("Creating shell section...")

# Create homogeneous shell section
mdb.models['{model_name}'].HomogeneousShellSection(
    name='{section_name}',
    preIntegrate=OFF,
    material='{material_name}',
    thicknessType=UNIFORM,
    thickness={thickness},
    thicknessField='',
    idealization=NO_IDEALIZATION,
    poissonDefinition=DEFAULT,
    thicknessModulus=None,
    temperature=GRADIENT,
    useDensity=OFF,
    integrationRule=SIMPSON,
    numIntPts=5
)

print("Shell section created: " + '{section_name}')
print("  Thickness: " + str({thickness}) + " m")
print("  Material: " + '{material_name}')
'''
    return code


def create_solid_section(
    model_name: str = 'Model',
    section_name: str = 'SolidSection',
    material_name: str = 'Steel'
) -> str:
    """
    Create solid section

    Args:
        model_name: Model name
        section_name: Section name
        material_name: Material name

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Solid Section
# ============================================================================
print("Creating solid section...")

# Create solid section
mdb.models['{model_name}'].HomogeneousSolidSection(
    name='{section_name}',
    material='{material_name}',
    thickness=None
)

print("Solid section created: " + '{section_name}')
print("  Material: " + '{material_name}')
'''
    return code
