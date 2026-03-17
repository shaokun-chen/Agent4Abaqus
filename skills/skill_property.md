# PROPERTY Stage Skills

Define materials, sections, and assign them to parts.

> **NOTE**: All parameters (material properties, section dimensions, etc.) should be adjusted based on actual requirements from task plan. The values shown in examples are for reference only.

## Required Imports

```python
from abaqus import *
from abaqusConstants import *
import material
import section
```

## Overview

PROPERTY stage defines material properties, creates sections, and assigns them to parts.

## Key Operations

### 1. Create Material
```python
model = mdb.models['Model']

# Create material
material = model.Material(name='Steel')
material.Elastic(table=((200000.0, 0.3), ))  # Young's modulus, Poisson's ratio
material.Density(table=((7850.0, ), ))  # kg/m^3
```

### 2. Create Section
```python
# Solid section
model.HomogeneousSolidSection(name='SteelSection', 
                              material='Steel',
                              thickness=1.0)

# Shell section
model.HomogeneousShellSection(name='ShellSection',
                               preIntegrate=OFF,
                               material='Steel',
                               thicknessType=UNIFORM,
                               thickness=0.01,
                               thicknessField='')
```

### 3. Assign Section to Part
```python
part = model.parts['Part']

# CRITICAL: Must create Set first, then assign section
part.SectionAssignment(region=part,
                      sectionName='SteelSection',
                      offset=0.0,
                      offsetType=MIDDLE_SURFACE,
                      offsetField='')

# if use set
# if it's solid, set should be cells
# if it's shell, set should be faces
```

## Common Errors & Solutions

### Error: `TypeError: region; found GeomSequence, expecting Region`
```python
# Wrong - getByBoundingBox returns GeomSequence, not Region
part.SectionAssignment(
    region=part.cells.getByBoundingBox(...),  # ❌ GeomSequence
    sectionName='SteelSection'
)

# Correct - First create Set, then use it
part.Set(cells=part.cells.getByBoundingBox(...), name='AllCells')  # ✅ Create Set
part.SectionAssignment(
    region=part.sets['AllCells'],  # ✅ Region
    sectionName='SteelSection'
)
```

### Error: `AttributeError: 'Part' object has no attribute 'SectionAssignment'`
```python
# Wrong
part.SectionAssignment(...)  # ❌ Wrong object

# Correct - SectionAssignment is on Part object
mdb.models['Model'].parts['Part'].SectionAssignment(...)  # ✅
```

### Error: `SectionAssignment failed: invalid region`
```python
# Wrong - region is empty
part.SectionAssignment(
    region=part.Set(cells=..., name='EmptySet'),  # ❌ Empty set
    ...
)

# Correct - ensure cells are selected
part.Set(cells=part.cells.getByBoundingBox(xMin=0, xMax=100, yMin=0, yMax=100), name='AllCells')
```

## Required Imports
```python
from abaqus import *
from abaqusConstants import *
```

## Quick Checklist

- [ ] Create material with properties
- [ ] Create section with material reference
- [ ] CRITICAL: Create Set first before SectionAssignment
- [ ] Use part.sets['Name'], NOT part.cells.getByBoundingBox() directly
- [ ] Save CAE file

## Output

PROPERTY stage should create:
- Material definitions
- Section definitions
- Section assignments to parts
- Updated CAE file
