# Composite Section Layup

Assign composite definitions using **CompositeLayup only**
Supports:
- Shell (S4R, S3)
- Continuum Shell (SC8R, SC6R)
- Solid-like modeling via layup (not CompositeSolidSection)

---

## Key Operations

### 0. Import Required Modules
```python
from abaqus import *
from abaqusConstants import *
import section
````

---

### 1. Create Region

```python
part = mdb.models['Model'].parts['Part-1']
```

---

### 2. Create Composite Layup

```python
layup = part.CompositeLayup(
    name='CompositeLayup',
    description='Composite layup',
    elementType=SHELL,
    offsetType=MIDDLE_SURFACE,
    symmetric=OFF
)

'''
(method) def CompositeLayup(
    name: str,
    description: str = ""
    offsetType: LiteraL[abaqusConstants.TOP_SURFACE, abaqusConstants.MIDDLE_SURFACE,abaqusConstants.BOTTOM_SURFACE, abaqusConstants.GLOBAL, abaqusConstants.SINGLE_VALUE,abaqusConstants.OFFSET_FIELD, abaqusConstants.SHELL] = GLOBAL,
    offsetField: str = "",offsetValues: float = 0,
    elementType: LiteraL[abaqusConstants.SOLID, abaqusConstants.SHELL,abaqUsConstants.CONTINUUM_SHELL] = SHELL,
    symmetric: Boolean = OFF
) -> CompositeLayup
'''
```
---

### 3. Add Plies

```python
plies = [
    {'name': 'Ply1', 'material': 'CarbonFiber', 'thickness': 0.001, 'angle': 0.0},
    {'name': 'Ply2', 'material': 'GlassFiber', 'thickness': 0.001, 'angle': 45.0},
    {'name': 'Ply3', 'material': 'CarbonFiber', 'thickness': 0.001, 'angle': 90.0},
]
# can use single material or multiple materials

for ply in plies:
    layup.CompositePly(
        plyName=ply['name'],
        material=ply['material'],
        region=part.sets['AllFaces'],
        thicknessType=SPECIFY_THICKNESS,
        thickness=ply['thickness'],
        orientationType=SPECIFY_ORIENT,
        orientationValue=ply['angle']
    )
'''
(method) def CompositePly(
        thickness: float,
        region: Region,
        material: str,
        plyName: str,
        orientationType: Literal[abaqusConstants.ANGLE_45, abaqusConstants.ANGLE_0, abaqusConstants.CSYS, abaqusConstants.ANGLE_NEG45, abaqusConstants.SPECIFY_ORIENT, abaqusConstants.ANGLE_90],
        thicknessType: Literal[abaqusConstants.FIELD_THICKNESS, abaqusConstants.ANALYTICAL_FIELD_THICKNESS, abaqusConstants.SPECIFY_THICKNESS],
        orientationValue: float = 0,
        thicknessField: str = "",
        numIntPts: int = 3,
        axis: Literal[abaqusConstants.AXIS_1, abaqusConstants.AXIS_3, abaqusConstants.AXIS_2] = AXIS_1,
        angle: float = 0,
        additionalRotationType: Literal[abaqusConstants.ROTATION_NONE, abaqusConstants.ANGLE_0, abaqusConstants.ROTATION_FIELD, abaqusConstants.ROTATION_ANGLE] = ROTATION_NONE,
        orientation: SymbolicConstant | None = None,
        additionalRotationField: str = ""
    ) -> CompositePly
'''
```
---

## Supported Element Types

| Type            | Abaqus Elements |
| --------------- | --------------- |
| SHELL           | S4R, S3         |
| CONTINUUM_SHELL | SC8R, SC6R      |
| SOLID           | C3D8I           |

---

## Common Layup Sequences

| Notation       | Description        |
| -------------- | ------------------ |
| [0/90]s        | 0/90/90/0          |
| [0/45/-45/90]s | Quasi-isotropic    |
| [0]8           | 8 layers at 0°     |
| [(0/90)3]s     | Repeated symmetric |

---

## Important Notes

1. **CompositeLayup Only**

* Do NOT use:
  * HomogeneousShellSection
  * HomogeneousSolidSection
  * CompositeShellSection
  * CompositeSolidSection
  * SectionAssignment
---

2. **Region Requirement**

```python
# Shell / Continuum Shell → faces
part.Set(faces=part.faces[:], name='Region')
```

---

3. **Material Must Exist**

```python
model.Material(name='CarbonFiber')
model.materials['CarbonFiber'].Elastic(
    type=ENGINEERING_CONSTANTS,
    table=((140e9, 10e9, 10e9, 0.3, 0.3, 0.3, 5e9, 5e9, 3e9),)
)
```

---

4. **Continuum Shell Constraints**

* Must use SC8R / SC6R
* Do NOT use C3D8R

---

5. **Solid Modeling Limitation**

* CompositeLayup is **not valid for standard solid elements**
* For thick laminates:

  * Use continuum shell instead

---

## Common Errors

| Error                     | Solution                          |
| ------------------------- | --------------------------------- |
| `Material not found`      | Define material first             |
| `Region not assigned`     | Use layup.setValues(region=...)   |
| `Wrong element type`      | Check SC8R vs C3D8R              |
| `Layup not effective`     | Verify element type matches layup |
| `Missing orientationType` | Always define orientationType     |

---

## Quick Checklist

* [ ] Create materials first
* [ ] Use Shell or Continuum Shell elements
* [ ] If set is needed, use 'faces' for shell elements(shell topo), 'cells' for continuum shell elements(plate-like solid topo)
* [ ] Create CompositeLayup
* [ ] Assign region
* [ ] Add plies
* [ ] Verify orientation
* [ ] Save CAE file

---

## Output

Creates a unified composite laminate definition using **CompositeLayup**,
compatible with:

* Shell elements (for shell topology)
* Continuum shell elements (for plate-like solid topology)

(Not applicable to standard solid elements)
