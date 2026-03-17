"""Mesh Template"""

from typing import Dict, Any


def seed_part(
    model_name: str = 'Model',
    part_name: str = 'Part-1',
    element_size: float = 0.1
) -> str:
    """
    Set mesh seeds

    Args:
        model_name: Model name
        part_name: Part name
        element_size: Element size

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Set Mesh Seeds
# ============================================================================
print("Setting mesh seeds...")

# Set seeds
mdb.models['{model_name}'].parts['{part_name}'].seedPart(
    size={element_size},
    deviationFactor=0.1,
    minSizeFactor=0.1
)

print("Mesh seeds set, element size: " + str({element_size}) + " m")
'''
    return code


def generate_mesh(
    model_name: str = 'Model',
    part_name: str = 'Part-1',
    element_type: str = 'S4R'
) -> str:
    """
    Generate mesh

    Args:
        model_name: Model name
        part_name: Part name
        element_type: Element type

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Generate Mesh
# ============================================================================
print("Generating mesh...")

# Set element type
mesh_region = mdb.models['{model_name}'].parts['{part_name}'].faces
elem_type = mesh.ElemType(elemCode={element_type}, elemLibrary=STANDARD)
mdb.models['{model_name}'].parts['{part_name}'].setElementType(regions=(mesh_region, ), elemTypes=(elem_type, ))

# Generate mesh
mdb.models['{model_name}'].parts['{part_name}'].generateMesh()

print("Mesh generated, element type: " + '{element_type}')
'''
    return code
