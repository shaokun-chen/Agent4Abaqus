"""Beam Part Template"""

from typing import Dict, Any


def create_beam_part(model_name: str = 'Beam', length: float = 10.0) -> str:
    """
    Create beam part

    Args:
        model_name: Model name
        length: Beam length

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Beam Part
# ============================================================================
print("Creating beam part...")

# Create model
if '{model_name}' in mdb.models.keys():
    del mdb.models['{model_name}']
myModel = mdb.Model(name='{model_name}')

# Create sketch
mySketch = myModel.ConstrainedSketch(name='BeamProfile', sheetSize={length * 2})
mySketch.Line(point1=(0.0, 0.0), point2=({length}, 0.0))

# Create wire part
myPart = myModel.Part(name='Beam', dimensionality=THREE_D, type=DEFORMABLE_BODY)
myPart.BaseWire(sketch=mySketch)

print("Beam part created, length=" + str({length}) + "m")
'''
    return code


def create_rectangular_beam_section(
    model_name: str = 'Beam',
    section_name: str = 'BeamSection',
    width: float = 0.2,
    height: float = 0.4
) -> str:
    """
    Create rectangular beam section

    Args:
        model_name: Model name
        section_name: Section name
        width: Section width
        height: Section height

    Returns:
        ABAQUS Python code
    """
    code = f'''
# ============================================================================
# Create Rectangular Beam Section
# ============================================================================
print("Creating rectangular beam section...")

# Create rectangular profile
profile = mdb.models['{model_name}'].RectangularProfile(
    name='{section_name}_Profile',
    a={width},
    b={height}
)

# Create beam section
mdb.models['{model_name}'].BeamSection(
    name='{section_name}',
    integration=DURING_ANALYSIS,
    poissonRatio=0.0,
    profile='{section_name}_Profile',
    material='Steel',
    temperatureVar=LINEAR,
    consistentMassMatrix=False
)

print("Rectangular beam section created, size=" + str({width}) + "x" + str({height}) + "m")
'''
    return code
