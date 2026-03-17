"""Load Template"""

from typing import Dict, Any


def create_concentrated_force(
    model_name: str = 'Model',
    instance_name: str = 'Part-1-1',
    load_name: str = 'Force',
    location: tuple = (5.0, 0.0, 0.0),
    magnitude: tuple = (0.0, -10000.0, 0.0),
    step_name: str = 'Step-1'
) -> str:
    """
    Create concentrated force

    Args:
        model_name: Model name
        instance_name: Instance name
        load_name: Load name
        location: Location coordinates
        magnitude: Force components (Fx, Fy, Fz)
        step_name: Step name

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Concentrated Force
# ============================================================================
print("Creating concentrated force...")

# Select vertex
assembly = mdb.models['{model_name}'].rootAssembly
vertex = assembly.instances['{instance_name}'].vertices.findAt({location})
region = assembly.Set(vertices=(vertex,), name='Set_{load_name}')

# Create concentrated force
mdb.models['{model_name}'].ConcentratedForce(
    name='{load_name}',
    createStepName='{step_name}',
    region=region,
    cf1={magnitude[0]},
    cf2={magnitude[1]},
    cf3={magnitude[2]},
    distributionType=UNIFORM,
    field='',
    localCsys=None
)

print("Concentrated force created: " + '{load_name}')
print("  Location: " + str({location}))
print("  Magnitude: " + str({magnitude}) + " N")
'''
    return code


def create_pressure_load(
    model_name: str = 'Model',
    instance_name: str = 'Part-1-1',
    load_name: str = 'Pressure',
    magnitude: float = 1000.0,
    step_name: str = 'Step-1'
) -> str:
    """
    Create pressure load

    Args:
        model_name: Model name
        instance_name: Instance name
        load_name: Load name
        magnitude: Pressure magnitude
        step_name: Step name

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Pressure Load
# ============================================================================
print("Creating pressure load...")

# Select faces
assembly = mdb.models['{model_name}'].rootAssembly
faces = assembly.instances['{instance_name}'].faces
region = assembly.Set(faces=faces, name='Set_{load_name}')

# Create pressure
mdb.models['{model_name}'].Pressure(
    name='{load_name}',
    createStepName='{step_name}',
    region=region,
    distributionType=UNIFORM,
    field='',
    magnitude={magnitude},
    amplitude=UNSET
)

print("Pressure load created: " + '{load_name}')
print("  Magnitude: " + str({magnitude}) + " Pa")
'''
    return code
