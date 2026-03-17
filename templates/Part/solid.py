"""Solid Part Template"""

from typing import Dict, Any


def create_block_part(
    model_name: str = 'Block',
    length: float = 1.0,
    width: float = 1.0,
    height: float = 1.0
) -> str:
    """
    Create block part

    Args:
        model_name: Model name
        length: Length
        width: Width
        height: Height

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Block Part
# ============================================================================
print("Creating block part...")

# Create model
if '{model_name}' in mdb.models.keys():
    del mdb.models['{model_name}']
myModel = mdb.Model(name='{model_name}')

# Create sketch
mySketch = myModel.ConstrainedSketch(name='BlockProfile', sheetSize=max({length}, {width}) * 2)
mySketch.rectangle(point1=(0.0, 0.0), point2=({length}, {width}))

# Extrude to create solid
myPart = myModel.Part(name='Block', dimensionality=THREE_D, type=DEFORMABLE_BODY)
myPart.BaseExtrude(sketch=mySketch, depth={height})

print("Block part created, dimensions=" + str({length}) + "x" + str({width}) + "x" + str({height}) + "m")
'''
    return code


def create_cylinder_part(
    model_name: str = 'Cylinder',
    radius: float = 0.5,
    height: float = 2.0
) -> str:
    """
    Create cylinder part

    Args:
        model_name: Model name
        radius: Radius
        height: Height

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Cylinder Part
# ============================================================================
print("Creating cylinder part...")

# Create model
if '{model_name}' in mdb.models.keys():
    del mdb.models['{model_name}']
myModel = mdb.Model(name='{model_name}')

# Create sketch
mySketch = myModel.ConstrainedSketch(name='CylinderProfile', sheetSize={radius * 3})
mySketch.CircleByCenterPerimeter(center=(0.0, 0.0), point1=({radius}, 0.0))

# Extrude to create solid
myPart = myModel.Part(name='Cylinder', dimensionality=THREE_D, type=DEFORMABLE_BODY)
myPart.BaseExtrude(sketch=mySketch, depth={height})

print("Cylinder part created, radius=" + str({radius}) + "m, height=" + str({height}) + "m")
'''
    return code
