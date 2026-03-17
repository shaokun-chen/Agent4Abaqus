# LOAD Stage Skills

Apply boundary conditions and loads.

> **NOTE**: All parameters (load magnitudes, boundary condition locations, coordinates) should be adjusted based on actual requirements from task plan. The values shown in examples are for reference only.

## Required Imports

```python
from abaqus import *
from abaqusConstants import *
import load
```

## Overview

LOAD stage applies boundary conditions (BC) and loads to the assembly. This includes fixed supports, displacements, pressures, forces, etc.

## Key Operations

### 1. CRITICAL: Create Set on rootAssembly (NOT on instance!)
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly
instance = rootAssembly.instances['Part-1']

# CRITICAL: Create Set on rootAssembly, NOT on instance
# Wrong: instance.Set(...)  # ❌ PartInstance has no Set method!
# Correct:
rootAssembly.Set(
    faces=instance.faces.getByBoundingBox(xMin=-0.001, xMax=0.001, yMin=0, yMax=10, zMin=0, zMax=10),
    name='FixedFace'
)
```

### 2. Apply Boundary Condition
```python
# Encastre (fixed support)
rootAssembly.Set(faces=instance.faces.getByBoundingBox(...), name='Fixed')
mdb.models['Model'].EncastreBC(
    name='BC-Fixed',
    createStepName='Step-1',
    region=rootAssembly.sets['Fixed']
)

# Displacement BC
rootAssembly.Set(faces=instance.faces.getByBoundingBox(...), name='Displ')
mdb.models['Model'].DisplacementBC(
    name='BC-XFixed',
    createStepName='Step-1',
    region=rootAssembly.sets['Displ'],
    u1=SET, u2=UNSET, u3=UNSET,
    ur1=SET, ur2=UNSET, ur3=UNSET
)
```

### 3. Apply Load
```python
# CRITICAL: Different load types need different region types:
# - BC (EncastreBC, DisplacementBC): Use Set
# - Pressure load: Use Surface (NOT Set!)
# - ConcentratedForce: Use Set (vertex/edge)

# ========== Concentrated Force (needs Set on vertex/edge) ==========
mdb.models['Model'].ConcentratedForce(
    name='ForceLoad',
    createStepName='Step-1',
    region=rootAssembly.sets['LoadPoint'],  # ✅ Use Set for vertex or RP
    cf1=1000.0
)

# ========== Pressure Load (needs Surface) ==========
# Create Surface on rootAssembly, NOT Set!
rootAssembly.Surface(
    side1Faces=instance.faces.getByBoundingBox(xMin=0, xMax=1, yMin=0.49, yMax=0.51, zMin=0, zMax=0.01),
    name='PressureSurface'
)

# Apply Pressure Load
mdb.models['Model'].Pressure(
    name='PressureLoad',
    createStepName='Step-1',
    region=rootAssembly.surfaces['PressureSurface'],  # ✅ Use surfaces, NOT sets
    magnitude=100000.0,
    distributionType=UNIFORM
)

# ========== Surface Load (needs Surface) ==========
# Create Surface on rootAssembly, NOT Set!
rootAssembly.Surface(
    side1Faces=instance.faces.getByBoundingBox(xMin=0, xMax=1, yMin=0.49, yMax=0.51, zMin=0, zMax=0.01),
    name='SurfaceLoadSurface'
)

mdb.model.SurfaceLoad(
    name='SurfaceLoad',
    createStepName='Step-1',
    region=a.surfaces['SurfaceLoadSurface'],
    magnitude=100000.0,
    directionVector=((0,0,0),(0,0,-1)),
    distributionType=UNIFORM
)

# ========== Line Load (needs Surface on edge) ==========
rootAssembly.Surface(
    side1Edges=instance.edges.getByBoundingBox(...),
    name='LineLoadSurface'
)

mdb.models['Model'].LineLoad(
    name='LineLoad',
    createStepName='Step-1',
    region=rootAssembly.surfaces['LineLoadSurface'],
    magnitude=100.0
)

# ========== Body Force (needs Set on cells) ==========
rootAssembly.Set(
    cells=instance.cells.getByBoundingBox(...),
    name='BodyForceRegion'
)

mdb.models['Model'].BodyForce(
    name='BodyLoad',
    createStepName='Step-1',
    region=rootAssembly.sets['BodyForceRegion'],
    magnitude1=1000.0
)
```

## Common Errors & Solutions

### Error: `'PartInstance' object has no attribute 'Set'`
```python
# Wrong - PartInstance has NO Set method!
instance = rootAssembly.instances['Part-1']
instance.Set(faces=..., name='Fixed')  # ❌

# Correct - Use rootAssembly.Set()
rootAssembly.Set(
    faces=instance.faces.getByBoundingBox(...),  # ✅
    name='Fixed'
)
```

### Error: `TypeError: region; found GeomSequence, expecting Region`
```python
# Wrong - getByBoundingBox returns GeomSequence
mdb.models['Model'].EncastreBC(
    region=instance.faces.getByBoundingBox(...),  # ❌ GeomSequence
    ...
)

# Correct - First create Set, then use it
rootAssembly.Set(faces=instance.faces.getByBoundingBox(...), name='Fixed')  # ✅ Create Set
mdb.models['Model'].EncastreBC(
    region=rootAssembly.sets['Fixed'],  # ✅ Region
    ...
)
```

### Error: `TypeError: region; found Surface, expecting Region` (or similar)
```python
# Wrong - Pressure needs Surface, BC needs Set
mdb.models['Model'].Pressure(
    region=rootAssembly.sets['LoadFace'],  # ❌ Set is wrong for Pressure!
    ...
)

# Correct - Pressure needs Surface
rootAssembly.Surface(side1Faces=instance.faces.getByBoundingBox(...), name='LoadSurface')
mdb.models['Model'].Pressure(
    region=rootAssembly.surfaces['LoadSurface'],  # ✅ Surface for Pressure
    ...
)
```

### Error: `TypeError: region; found Set, expecting SideSurface` (or similar)
```python
# Wrong - LineLoad needs SideSurface or Edge Surface
mdb.models['Model'].LineLoad(
    region=rootAssembly.sets['EdgeSet'],  # ❌ Set is wrong for LineLoad!
    ...
)

# Correct - LineLoad needs Surface on edges
rootAssembly.Surface(side1Edges=instance.edges.getByBoundingBox(...), name='EdgeSurface')
mdb.models['Model'].LineLoad(
    region=rootAssembly.surfaces['EdgeSurface'],  # ✅ Surface for LineLoad
    ...
)
```

### Error: `BC step does not exist`
```python
# Wrong - step doesn't exist
mdb.models['Model'].EncastreBC(..., createStepName='Step-1')  # ❌

# Correct - create step first or use initial step
initialStep = mdb.models['Model'].steps['Initial']
# Or create a step first
mdb.models['Model'].StaticStep(name='Step-1', previousStep=initialStep, ...)
```

## Required Imports
```python
from abaqus import *
from abaqusConstants import *
```

## Quick Checklist

- [ ] CRITICAL: Use rootAssembly.Set() NOT instance.Set()
- [ ] CRITICAL: Create Set first, then use sets['Name'] for BC/Load
- [ ] CRITICAL: Different loads need different region types:
  - EncastreBC, DisplacementBC → Use **Set**
  - Pressure → Use **Surface** (NOT Set!)
  - ConcentratedForce → Use **Set** (vertex/edge)
  - LineLoad → Use **Surface** (edge)
  - BodyForce → Use **Set** (cells)
- [ ] Use rootAssembly.Surface() for Pressure/LineLoad, NOT rootAssembly.Set()
- [ ] Use instance.faces/edges/vertices.getByBoundingBox() to select geometry
- [ ] Step must exist before applying BC/Load
- [ ] Save CAE file

## Output

LOAD stage should create:
- Sets on rootAssembly (for BC and some loads)
- Surfaces on rootAssembly (for Pressure, LineLoad)
- Boundary conditions
- Loads
- Updated CAE file
