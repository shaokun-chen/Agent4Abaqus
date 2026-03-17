"""Assembly Template"""

from typing import Dict, Any


def create_instance(
    model_name: str = 'Model',
    part_name: str = 'Part-1',
    instance_name: str = 'Part-1-1'
) -> str:
    """
    Create part instance

    Args:
        model_name: Model name
        part_name: Part name
        instance_name: Instance name

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Assembly
# ============================================================================
print("Creating assembly...")

# Create part instance
assembly = mdb.models['{model_name}'].rootAssembly
instance = assembly.Instance(name='{instance_name}', part=mdb.models['{model_name}'].parts['{part_name}'], dependent=ON)

print("Assembly created: " + '{instance_name}')
'''
    return code
