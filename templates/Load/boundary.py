"""Boundary Condition Template"""

from typing import Dict, Any


def create_pinned_support(
    model_name: str = 'Model',
    instance_name: str = 'Part-1-1',
    bc_name: str = 'Pinned',
    location: tuple = (0.0, 0.0, 0.0)
) -> str:
    """
    Create pinned support

    Args:
        model_name: Model name
        instance_name: Instance name
        bc_name: Boundary condition name
        location: Location coordinates

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Pinned Support
# ============================================================================
print("Creating pinned support...")

# Select vertex
assembly = mdb.models['{model_name}'].rootAssembly
vertex = assembly.instances['{instance_name}'].vertices.findAt({location})
region = assembly.Set(vertices=(vertex,), name='Set_{bc_name}')

# Create pinned support
mdb.models['{model_name}'].DisplacementBC(
    name='{bc_name}',
    createStepName='Initial',
    region=region,
    u1=SET,
    u2=SET,
    u3=SET,
    ur1=UNSET,
    ur2=UNSET,
    ur3=UNSET,
    amplitude=UNSET,
    distributionType=UNIFORM,
    fieldName='',
    localCsys=None
)

print("Pinned support created: " + '{bc_name}')
'''
    return code


def create_fixed_support(
    model_name: str = 'Model',
    instance_name: str = 'Part-1-1',
    bc_name: str = 'Fixed',
    location: tuple = (0.0, 0.0, 0.0)
) -> str:
    """
    Create fixed support

    Args:
        model_name: Model name
        instance_name: Instance name
        bc_name: Boundary condition name
        location: Location coordinates

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Fixed Support
# ============================================================================
print("Creating fixed support...")

# Select vertex
assembly = mdb.models['{model_name}'].rootAssembly
vertex = assembly.instances['{instance_name}'].vertices.findAt({location})
region = assembly.Set(vertices=(vertex,), name='Set_{bc_name}')

# Create fixed support
mdb.models['{model_name}'].EncastreBC(
    name='{bc_name}',
    createStepName='Initial',
    region=region,
    localCsys=None
)

print("Fixed support created: " + '{bc_name}')
'''
    return code
