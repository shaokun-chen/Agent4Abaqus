# MESH Stage Skills

Apply mesh controls and generate mesh.

> **NOTE**: All parameters (mesh size, seed number, element types) should be adjusted based on actual requirements from task plan. The values shown in examples are for reference only.

## Required Imports

```python
from abaqus import *
from abaqusConstants import *
import mesh
from mesh import ElemType
```

## Overview

MESH stage applies mesh controls, seeds the mesh, and generates the mesh on the assembly.

## Key Operations

### 1. Seed Part/Assembly
```python
part = mdb.models['Model'].parts['Part']

# Global seed
part.seedPart(size=2.0, deviationFactor=0.1, minSizeFactor=0.1)

# Local seed on edges
part.seedEdgeByNumber(constraint=FINER, edges=part.edges.getByBoundingBox(...), number=10)
```

### 2. Set Mesh Controls (Usually NOT needed - skip unless required!)
```python
# Usually NOT needed - ABAQUS will use default mesh controls
# Only use setMeshControls if you need special mesh shape (e.g., TET, HEX)

# Correct - Use .cells to get CellArray from Set
part.Set(cells=part.cells.getByBoundingBox(xMin=0, xMax=100, yMin=0, yMax=100), name='MeshRegion')
part.setMeshControls(
    regions=part.sets['MeshRegion'].cells,
    algorithm=MEDIAL_AXIS,
    elemShape=TET
)
# (usually not needed to write, rarely needed - use only if required!)
```

### 3. Set Element Type
```python
# CRITICAL: setElementType needs GeomSequence (cells), NOT Set!
# Wrong: part.setElementType(regions=part.sets['AllCells'], ...)  # ❌

# Correct - Use part.cells directly
# CRITICAL: elemTypes must be a tuple, even for single element!
part.setElementType(
    elemTypes=(ElemType(elemCode=C3D8R, elemLibrary=STANDARD, 
    kinematicSplit=AVERAGE_STRAIN, hourglassControl=DEFAULT), ElemType(
    elemCode=C3D6, elemLibrary=STANDARD), ElemType(elemCode=C3D4, 
    elemLibrary=STANDARD)), regions=(
    part.cells, ))

# For shell elements (2D):
part.setElementType(
    regions=part.sets['MeshRegion'],#or (part.faces,)
    elemTypes=(ElemType(elemCode=S4R, elemLibrary=STANDARD), ElemType(
    elemCode=S3, elemLibrary=STANDARD))  # ✅ Tuple with comma
)
```

### 4. Generate Mesh
```python
# Generate mesh on part
part.generateMesh()

# Generate mesh on assembly
assembly = mdb.models['Model'].rootAssembly
assembly.generateMesh()
```

## Common Errors & Solutions

### Error: `TypeError: regions; found CellArray, expecting Set`
```python
# Wrong - setMeshControls needs CellArray, not Set directly
part.setMeshControls(
    regions=part.sets['MeshRegion'],  # ❌ Set is wrong type!
    algorithm=MEDIAL_AXIS
)

# Wrong - using getByBoundingBox returns CellArray
part.setMeshControls(
    regions=part.cells.getByBoundingBox(...),  # ❌ CellArray
    algorithm=MEDIAL_AXIS
)

# Correct - First create Set, then use .cells to get CellArray
part.Set(cells=part.cells.getByBoundingBox(...), name='MeshRegion')
part.setMeshControls(
    regions=part.sets['MeshRegion'].cells,  # ✅ Use .cells to get CellArray
    algorithm=MEDIAL_AXIS
)
```

### Error: `TypeError: arg1; found tuple, expecting float`
```python
# Wrong - elemType= (singular) is wrong
part.setElementType(
    regions=part.cells,
    elemType=(ElemType(...),)  # ❌ 'elemType' should be 'elemTypes' (plural!)
)

# Correct - use elemTypes= (plural) with tuple
part.setElementType(
    regions=part.cells,
    elemTypes=(ElemType(elemCode=C3D8R, elemLibrary=STANDARD),)  # ✅ 'elemTypes' (plural)
)
```

### Error: `TypeError: regions; found Set, expecting GeomSequence`
```python
# Wrong - setElementType needs GeomSequence, NOT Set
part.setElementType(
    regions=part.sets['AllCells'],  # ❌ Set
    ...
)

# Correct - Use part.cells directly
part.setElementType(
    regions=part.cells,  # ✅ CellArray/GeomSequence
    ...
)
```

### Error: `NameError: name 'MEDIAL_AXIS' is not defined`
```python
# Wrong - missing imports
part.setMeshControls(regions=..., algorithm=MEDIAL_AXIS)  # ❌

# Correct - Add imports
from abaqus import *
from abaqusConstants import *

part.setMeshControls(regions=..., algorithm=MEDIAL_AXIS)  # ✅
```

### Error: `Mesh cannot be generated: part has no geometry`
```python
# Wrong - part is empty
part.generateMesh()  # ❌ Part has no geometry

# Correct - Ensure part has geometry
# Check that geometry was created in PART stage
```

## Required Imports
```python
from abaqus import *
from abaqusConstants import *
```

## Quick Checklist

- [ ] Usually NOT needed: setMeshControls - skip unless special mesh shape required
- [ ] If needed: setMeshControls requires CellArray (use `part.sets['Name'].cells`, NOT Set directly)
- [ ] CRITICAL: setElementType needs GeomSequence (use part.cells, NOT sets)
- [ ] CRITICAL: elemTypes must be a tuple: `(ElemType(...),)` - note the comma!
- [ ] Add imports: from abaqusConstants import *
- [ ] Seed part before generating mesh
- [ ] Save CAE file

## Output

MESH stage should create:
- Mesh seeds
- Mesh controls
- Element types
- Generated mesh
- Updated CAE file
