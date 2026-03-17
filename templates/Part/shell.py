"""Shell Part Template"""

from typing import Dict, Any


def create_rectangular_plate_part(
    model_name: str = 'Plate',
    length: float = 2.0,
    width: float = 1.0
) -> str:
    """
    Create rectangular plate part

    Args:
        model_name: Model name
        length: Plate length
        width: Plate width

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Rectangular Plate Part
# ============================================================================
print("Creating rectangular plate part...")

# Create model
if '{model_name}' in mdb.models.keys():
    del mdb.models['{model_name}']
myModel = mdb.Model(name='{model_name}')

# Create sketch
mySketch = myModel.ConstrainedSketch(name='PlateProfile', sheetSize=max({length}, {width}) * 2)
mySketch.rectangle(point1=(0.0, 0.0), point2=({length}, {width}))

# Create shell part
myPart = myModel.Part(name='Plate', dimensionality=THREE_D, type=DEFORMABLE_BODY)
myPart.BaseShell(sketch=mySketch)

print("Rectangular plate created, dimensions=" + str({length}) + "x" + str({width}) + "m")
'''
    return code


def create_cylindrical_shell_part(
    model_name: str = 'CylindricalShell',
    radius: float = 1.0,
    length: float = 2.0,
    angle: float = 360.0
) -> str:
    """
    Create cylindrical shell part

    Args:
        model_name: Model name
        radius: Cylinder radius
        length: Cylinder length
        angle: Angle in degrees

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Cylindrical Shell Part
# ============================================================================
print("Creating cylindrical shell part...")

# Create model
if '{model_name}' in mdb.models.keys():
    del mdb.models['{model_name}']
myModel = mdb.Model(name='{model_name}')

# Create sketch
mySketch = myModel.ConstrainedSketch(name='CylindricalProfile', sheetSize={radius * 3})
'''

    if angle >= 360:
        code += f'''
# Full cylinder
mySketch.CircleByCenterPerimeter(center=(0.0, 0.0), point1=({radius}, 0.0))
'''
    else:
        code += f'''
# Partial cylinder
import math
start_angle = 0
end_angle = {angle}
mySketch.ArcByCenterEnds(
    center=(0.0, 0.0),
    point1=({radius}, 0.0),
    point2=({radius * __import__('math').cos(__import__('math').radians(angle))}, {radius * __import__('math').sin(__import__('math').radians(angle))}),
    direction=CLOCKWISE
)
mySketch.Line(point1=({radius}, 0.0), point2=(0.0, 0.0))
mySketch.Line(point1=(0.0, 0.0), point2=({radius * __import__('math').cos(__import__('math').radians(angle))}, {radius * __import__('math').sin(__import__('math').radians(angle))}))
'''

    code += f'''
# Extrude to create shell
myPart = myModel.Part(name='CylindricalShell', dimensionality=THREE_D, type=DEFORMABLE_BODY)
myPart.BaseShellExtrude(sketch=mySketch, depth={length})

print("Cylindrical shell created, radius=" + str({radius}) + "m, length=" + str({length}) + "m")
'''
    return code
