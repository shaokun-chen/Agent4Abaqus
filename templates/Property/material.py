"""Material Property Template"""

from typing import Dict, Any


def create_elastic_material(
    model_name: str = 'Model',
    material_name: str = 'Steel',
    youngs_modulus: float = 2.1e11,
    poisson_ratio: float = 0.3,
    density: float = 7850.0
) -> str:
    """
    Create elastic material

    Args:
        model_name: Model name
        material_name: Material name
        youngs_modulus: Young's modulus
        poisson_ratio: Poisson's ratio
        density: Density

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Material
# ============================================================================
print("Creating material...")

# Create material
myMaterial = mdb.models['{model_name}'].Material(name='{material_name}')

# Set elastic properties
myMaterial.Elastic(table=(({youngs_modulus}, {poisson_ratio}), ))

# Set density
myMaterial.Density(table=(({density}, ), ))

print("Material created: " + '{material_name}')
print("  Young's modulus: " + str({youngs_modulus}) + " Pa")
print("  Poisson's ratio: " + str({poisson_ratio}))
print("  Density: " + str({density}) + " kg/m3")
'''
    return code


def create_plastic_material(
    model_name: str = 'Model',
    material_name: str = 'Steel',
    youngs_modulus: float = 2.1e11,
    poisson_ratio: float = 0.3,
    density: float = 7850.0,
    yield_stress: float = 2.5e8,
    plastic_strain: float = 0.0
) -> str:
    """
    Create elastoplastic material

    Args:
        model_name: Model name
        material_name: Material name
        youngs_modulus: Young's modulus
        poisson_ratio: Poisson's ratio
        density: Density
        yield_stress: Yield stress
        plastic_strain: Plastic strain

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Elastoplastic Material
# ============================================================================
print("Creating elastoplastic material...")

# Create material
myMaterial = mdb.models['{model_name}'].Material(name='{material_name}')

# Set elastic properties
myMaterial.Elastic(table=(({youngs_modulus}, {poisson_ratio}), ))

# Set plastic properties
myMaterial.Plastic(table=(({yield_stress}, {plastic_strain}), ))

# Set density
myMaterial.Density(table=(({density}, ), ))

print("Elastoplastic material created: " + '{material_name}')
print("  Young's modulus: " + str({youngs_modulus}) + " Pa")
print("  Poisson's ratio: " + str({poisson_ratio}))
print("  Yield stress: " + str({yield_stress}) + " Pa")
print("  Density: " + str({density}) + " kg/m3")
'''
    return code
