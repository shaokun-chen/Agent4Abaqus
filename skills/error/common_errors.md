# Common Error Fixes

Common errors and solutions when generating ABAQUS scripts.

## Part Errors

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
```

### Error: `InvalidSketchGeometry`
```python
# Wrong - forgetting to draw before extrude
sketch = model.ConstrainedSketch(name='Sketch', sheetSize=20.0)
part.BaseSolidExtrude(sketch=sketch, depth=10.0)  # ❌ Sketch is empty!

# Correct - draw something first
sketch.rectangle(point1=(0, 0), point2=(10, 10))  # ✅
```

## Assembly Errors

### Error: `AttributeError: 'Assembly' has no attribute 'Instance'`
```python
# Wrong - 'Instance' is a method, not attribute
rootAssembly.Instance(...)  # ❌

# Correct
rootAssembly.Instance(name='Part-1', part=model.parts['Part'], dependent=ON)  # ✅
```

### Error: `Instance name already exists`
```python
# Wrong - directly create instance
rootAssembly.Instance(name='Part-1', ...)  # ❌

# Correct - delete existing first
if 'Part-1' in rootAssembly.instances.keys():
    del rootAssembly.instances['Part-1']
```

## Property Errors

### Error: `TypeError: region; found GeomSequence, expecting Region`
```python
# Wrong - getByBoundingBox returns GeomSequence
part.SectionAssignment(
    region=part.cells.getByBoundingBox(...),  # ❌
    sectionName='SteelSection'
)

# Correct - Create Set first
part.Set(cells=part.cells.getByBoundingBox(...), name='AllCells')
part.SectionAssignment(
    region=part.sets['AllCells'],  # ✅
    sectionName='SteelSection'
)
#cells could be replace with faces or edges
```

## Load Errors

### Error: `'PartInstance' object has no attribute 'Set'`
```python
# Wrong - PartInstance has NO Set method!
instance = rootAssembly.instances['Part-1']
instance.Set(faces=..., name='Fixed')  # ❌

# Correct - Use rootAssembly.Set()
rootAssembly.Set(faces=instance.faces.getByBoundingBox(...), name='Fixed')  # ✅
```

### Error: `TypeError: region; found Surface, expecting Region`
```python
# Wrong - Pressure needs Surface, BC needs Set
mdb.models['Model'].Pressure(
    region=rootAssembly.sets['LoadFace'],  # ❌
    ...
)

# Correct - Pressure needs Surface
rootAssembly.Surface(side1Faces=..., name='LoadSurface')
mdb.models['Model'].Pressure(
    region=rootAssembly.surfaces['LoadSurface'],  # ✅
    ...
)
```

## Mesh Errors

### Error: `TypeError: regions; found CellArray, expecting Set`
```python
# Wrong - setMeshControls needs CellArray from Set
part.setMeshControls(
    regions=part.sets['MeshRegion'],  # ❌
    algorithm=MEDIAL_AXIS
)

# Correct - use .cells to get CellArray
part.setMeshControls(
    regions=part.sets['MeshRegion'].cells,  # ✅
    algorithm=MEDIAL_AXIS
)
```

### Error: `TypeError: arg1; found tuple, expecting float`
```python
# Wrong - elemType= (singular) is wrong
part.setElementType(
    regions=part.cells,
    elemType=(ElemType(...),)  # ❌
)

# Correct - use elemTypes= (plural) with tuple
part.setElementType(
    regions=part.cells,
    elemTypes=(ElemType(elemCode=C3D8R, elemLibrary=STANDARD),)  # ✅
)
```

### Error: `TypeError: regions; found Set, expecting GeomSequence`
```python
# Wrong - setElementType needs GeomSequence, NOT Set
part.setElementType(
    regions=part.sets['AllCells'],  # ❌
    ...
)

# Correct - Use part.cells directly
part.setElementType(regions=part.cells, ...)  # ✅
```

### Error: `NameError: name 'ElemType' is not defined`
```python
# Wrong - ElemType is not imported
part.setElementType(
    regions=part.cells,
    elemTypes=(ElemType(elemCode=C3D8R, elemLibrary=STANDARD),)  # ❌
)

# Correct - Import ElemType from mesh module
from mesh import ElemType  # ✅
part.setElementType(
    regions=part.cells,
    elemTypes=(ElemType(elemCode=C3D8R, elemLibrary=STANDARD),)  # ✅
)
```

### Error: `Some regions cannot be Mapped`
```python
# Wrong - technique in setMeshControls causes mapping error
part.setMeshControls(
    regions=part.cells,
    algorithm=MEDIAL_AXIS,
    technique=SWEEP  # ❌ Causes "Some regions cannot be Mapped"
)

# Correct - Either omit setMeshControls or omit technique parameter
part.setMeshControls(
    regions=part.cells,
    algorithm=MEDIAL_AXIS  # ✅ No technique parameter
)
# OR simply don't use setMeshControls
```

## Step Errors

### Error: `TypeError: keyword error on previousStepName`
```python
# Wrong - wrong parameter name!
model.StaticStep(name='Step-1', previousStepName='Initial', ...)  # ❌

# Correct - use 'previous' parameter
model.StaticStep(name='Step-1', previous='Initial', ...)  # ✅
```

### Error: `KeyError: fieldOutputRequests`
```python
# Wrong - DON'T delete default fieldOutputRequests!
del model.fieldOutputRequests['F-Output-1']  # ❌

# Correct - Just use default or modify existing
model.fieldOutputRequests['F-Output-1'].setValues(...)
```

### Error: `Modal Analysis: DO NOT add historyOutputRequests`
```python
# WRONG - DO NOT add historyOutputRequests for modal analysis!
model.HistoryOutputRequest(name='H-Output-1', ...)  # ❌

# Correct - just create the step, outputs are automatic
model.FrequencyStep(name='Step-1', previous='Initial', numEigen=10)
```

## Job Errors

### Error: `Job name already exists`
```python
# Wrong
mdb.Job(name='Job-1', ...)  # ❌

# Correct
if 'Job-1' in mdb.jobs.keys():
    del mdb.jobs['Job-1']
mdb.Job(name='Job-1', ...)  # ✅
```

### Error: `Cannot submit job: model has no mesh`
```python
# Wrong - mesh doesn't exist
mdb.jobs['Job-1'].submit()  # ❌

# Correct
assembly = mdb.models['Model'].rootAssembly
assembly.generateMesh()  # ✅
```

### Error: `Cannot submit job: model has no steps`
```python
# Wrong - no analysis step
mdb.jobs['Job-1'].submit()  # ❌

# Correct
mdb.models['Model'].StaticStep(name='Step-1', previous='Initial', ...)
```

## Encoding Errors

### Error: `Failed to encode Unicode object to locale` / `UnicodeDecodeError`
```python
# Wrong - Chinese characters in any string!
model.StaticStep(name='Step-1', previous='Initial', description='静力分析')  # ❌
mdb.Job(name='Job-1', description='模态分析')  # ❌
mdb.models['Model'].Part(name='零件1', ...)  # ❌

# Correct - ONLY use English for ALL identifiers and strings
model.StaticStep(name='Step-1', previous='Initial', description='static analysis')  # ✅
mdb.Job(name='Job-1', description='Modal analysis')  # ✅
mdb.models['Model'].Part(name='Part-1', ...)  # ✅
```

**CRITICAL: NEVER use Chinese characters in any ABAQUS script code, comments, or descriptions.**

## Version Detection

ABAQUS 2022 and earlier use `master`/`slave` parameters.
ABAQUS 2023 and later use `main`/`secondary` parameters.

```python
import abaqus
abaqus_version = int(abaqus.__version__.split('.')[0])

if abaqus_version >= 2023:
    master_param = 'main'
    slave_param = 'secondary'
else:
    master_param = 'master'
    slave_param = 'slave'
```
