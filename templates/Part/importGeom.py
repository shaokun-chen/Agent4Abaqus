"""Import Geometry Template"""

from typing import Dict, Any


def import_step_file(
    model_name: str = 'ImportedModel',
    file_path: str = 'geometry.step',
    part_name: str = 'ImportedPart'
) -> str:
    """
    Import STEP file

    Args:
        model_name: Model name
        file_path: STEP file path
        part_name: Part name

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Import STEP Geometry File
# ============================================================================
print("Importing STEP geometry file...")

# Create model
if '{model_name}' in mdb.models.keys():
    del mdb.models['{model_name}']
myModel = mdb.Model(name='{model_name}')

# Import STEP file
myPart = myModel.PartFromGeometryFile(
    name='{part_name}',
    geometryFile='{file_path}',
    combine=False,
    scaleFromFile=OFF,
    useAbsPathName=OFF
)

print("STEP file imported: " + str(file_path))
'''
    return code


def import_iges_file(
    model_name: str = 'ImportedModel',
    file_path: str = 'geometry.iges',
    part_name: str = 'ImportedPart'
) -> str:
    """
    Import IGES file

    Args:
        model_name: Model name
        file_path: IGES file path
        part_name: Part name

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Import IGES Geometry File
# ============================================================================
print("Importing IGES geometry file...")

# Create model
if '{model_name}' in mdb.models.keys():
    del mdb.models['{model_name}']
myModel = mdb.Model(name='{model_name}')

# Import IGES file
myPart = myModel.PartFromGeometryFile(
    name='{part_name}',
    geometryFile='{file_path}',
    combine=False,
    scaleFromFile=OFF,
    useAbsPathName=OFF
)

print("IGES file imported: " + str(file_path))
'''
    return code
