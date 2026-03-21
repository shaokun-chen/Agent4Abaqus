# Set

Create sets for BC, loads, and section assignments.

## Selection Methods

### 1. getByBoundingBox
Select geometry within a bounding box.

```python
part = mdb.models['Model'].parts['Part']
rootAssembly = mdb.models['Model'].rootAssembly

# Select cells within bounding box
cells = part.cells.getByBoundingBox(
    xMin=0, xMax=10,
    yMin=0, yMax=10,
    zMin=0, zMax=10
)

# Select faces on assembly instance
instance = rootAssembly.instances['Part-1']
faces = instance.faces.getByBoundingBox(
    xMin=0, xMax=10,
    yMin=0, yMax=10,
    zMin=-100, zMax=100
)
```

### 2. getByBoundingCylinder
Select geometry within a cylinder.

```python
# Select cells within cylinder
cells = part.cells.getByBoundingCylinder(
    point1=(0, 0, 0),
    point2=(0, 0, 10),
    radius=5.0
)

# Select edges within cylinder
edges = part.edges.getByBoundingCylinder(
    point1=(0, 0, 0),
    point2=(0, 0, 10),
    radius=2.0
)
```

### 3. findAt
Select geometry at specific coordinates.

```python
# Select faces at specific point (returns tuple!)
faces = part.faces.findAt(
    ((5.0, 2.5, 3.0),),  # Tuple of coordinates
)
# Result is a tuple, use faces[0] if single

# Multiple points
faces = part.faces.findAt(
    ((0.0, 0.0, 0.0),),
    ((10.0, 0.0, 0.0),),
    ((5.0, 5.0, 0.0),)
)
```

### 4. getClosest
Select geometry closest to a point.

```python
# Get closest faces to a point
result = part.faces.getClosest(
    coordinates=((5.0, 2.5, 3.0),)
)
# Returns: {faceObj: (x, y, z), ...}

# Get closest edge to a point
result = part.edges.getClosest(
    coordinates=((5.0, 0.0, 0.0),)
)
# Get the closest edge object
closest_edge = result[0][0]
```

### 5. getSequenceFromMask
Select geometry using mask (for advanced users).

```python
# Get all faces
mask = part.faces.getMask()
faces = part.faces.getSequenceFromMask(mask=mask)
```

### 6. By Index (NOT Recommended)
```python
# WRONG - indices may change!
face = part.faces[0]  # ❌

# If you must use index
face = part.faces[0:1]  # Returns sequence  # ⚠️ Use only when necessary
```

## Create Set

### 1. Part Level Set
```python
part = mdb.models['Model'].parts['Part']

# Create Set from cells
part.Set(
    cells=part.cells.getByBoundingBox(xMin=0, xMax=10, yMin=0, yMax=10, zMin=0, zMax=10),
    name='AllCells'
)

# Create Set from faces
part.Set(
    faces=part.faces.getByBoundingBox(xMin=0, xMax=10, yMin=0, yMax=10, zMin=-100, zMax=100),
    name='AllFaces'
)

# Create Set from edges
part.Set(
    edges=part.edges.getByBoundingBox(xMin=0, xMax=10, yMin=-100, yMax=100, zMin=-100, zMax=100),
    name='AllEdges'
)

# Create Set from vertices
part.Set(
    vertices=part.vertices.getByBoundingBox(xMin=0, xMax=10, yMin=0, yMax=10, zMin=0, zMax=10),
    name='AllVertices'
)
```

### 2. Assembly Level Set (CRITICAL!)
```python
rootAssembly = mdb.models['Model'].rootAssembly
instance = rootAssembly.instances['Part-1']

# CRITICAL: Create Set on rootAssembly, NOT on instance!
# Wrong: instance.Set(...)  # ❌ PartInstance has no Set!

# Correct: Use rootAssembly.Set() with instance geometry
rootAssembly.Set(
    faces=instance.faces.getByBoundingBox(xMin=0, xMax=10, yMin=0, yMax=10, zMin=-100, zMax=100),
    name='FixedFace'
)

rootAssembly.Set(
    edges=instance.edges.getByBoundingBox(xMin=0, xMax=10, yMin=-100, yMax=100, zMin=-100, zMax=100),
    name='LoadEdge'
)

rootAssembly.Set(
    vertices=instance.vertices.getByBoundingBox(xMin=0, xMax=10, yMin=0, yMax=10, zMin=0, zMax=10),
    name='LoadPoint'
)
```

### 3. Reference Point Set
```python
# Create reference point
rp = rootAssembly.ReferencePoint(point=(5.0, 0.0, 0.0))

# Create set from reference point
rootAssembly.Set(
    referencePoints=(rp,),
    name='RP-Set'
)
```

## Quick Checklist

- [ ] Use getByBoundingBox for most cases
- [ ] CRITICAL: Assembly level - use rootAssembly.Set(), NOT instance.Set()
- [ ] For BC/Load: use sets['Name'] as region
- [ ] Save CAE file

## Output

Creates Set for use in BC, loads, and section assignments.
