# PART Stage Skills

Create geometric parts using sketch and 3D modeling.

> **NOTE**: All parameters (dimensions, coordinates, sizes) should be adjusted based on actual requirements from task plan. The values shown in examples are for reference only.

## Required Imports

```python
from abaqus import *
from abaqusConstants import *
import part
import sketch
```

## Overview

PART stage creates the geometry for the finite element model. This includes 2D sketches and 3D solid/shell parts.

## Key Operations

### 1. Create Sketch
```python
# Sketch is created from Model, not Part
model = mdb.models['Model']
sketch = model.ConstrainedSketch(name='Sketch', sheetSize=20.0)

# Draw geometry
sketch.rectangle(point1=(0, 0), point2=(10, 10))
sketch.circle(center=(0, 0), radius=5)
sketch.Line(...)
```

### 2. Create 3D Part
```python
# Extrude sketch to create 3D part
part = model.Part(name='Part', dimensionality=THREE_D, type=DEFORMABLE_BODY)
part.BaseSolidExtrude(sketch=sketch, depth=10.0)

# Or create shell part
part.BaseShell(sketch=sketch)

# Or create 2D planar part
part = model.Part(name='Part', dimensionality=TWO_D_PLANAR, type=DEFORMABLE_BODY)
part.BaseShell(sketch=sketch)
```

## Common Errors & Solutions

### Error: `AttributeError: 'Part' object has no attribute 'Sketch'`
```python
# Wrong - Sketch is not an attribute of Part
part.Sketch(...)
sketch = part.Sketch(...)  # ❌

# Correct - Sketch is created from Model
model = mdb.models['Model']
sketch = model.ConstrainedSketch(name='Sketch', sheetSize=20.0)  # ✅
```

### Error: `Feature creation failed`
```python
# Wrong - use hardcoded indices
face = part.faces[0]  # ❌

# Correct - use getByBoundingBox
face = part.faces.getByBoundingBox(xMin=0, xMax=10, yMin=0, yMax=10)  # ✅

# Or get all faces
faces = part.faces.getByBoundingBox(xMin=-1000, xMax=1000, yMin=-1000, yMax=1000)
```

### Error: `InvalidSketchGeometry` or geometry not found
```python
# Wrong - forgetting to draw before extrude
sketch = model.ConstrainedSketch(name='Sketch', sheetSize=20.0)
part.BaseSolidExtrude(sketch=sketch, depth=10.0)  # ❌ Sketch is empty!

# Correct - draw something first
sketch = model.ConstrainedSketch(name='Sketch', sheetSize=20.0)
sketch.rectangle(point1=(0, 0), point2=(10, 10))  # ✅ Draw first
part.BaseSolidExtrude(sketch=sketch, depth=10.0)
```

## Required Imports
```python
from abaqus import *
from abaqusConstants import *
from sketch import *
```

## Quick Checklist

- [ ] Create sketch from Model: `model.ConstrainedSketch(...)`
- [ ] Draw geometry before creating part
- [ ] Use getByBoundingBox, NOT indices
- [ ] Save CAE file: `mdb.saveAs(pathName=working_dir + '/' + 'Model.cae')`

## Output

PART stage should create:
- Model geometry (parts)
- Saved CAE file
