# Surface

Create surfaces for pressure loads and contact interactions.

## Selection Methods

### 1. direct
Select geometry directly.

```python
part = mdb.models['Model'].parts['Part']
rootAssembly = mdb.models['Model'].rootAssembly
instance = rootAssembly.instances['Part-1']
# Select faces directly
faces = instance.faces[i]

# Select edges directly
edges = instance.edges[i]
```

### 2. getByBoundingBox
Select geometry within a bounding box.

```python
part = mdb.models['Model'].parts['Part']
rootAssembly = mdb.models['Model'].rootAssembly
instance = rootAssembly.instances['Part-1']

# Select faces within bounding box
faces = instance.faces.getByBoundingBox(
    xMin=0, xMax=10,
    yMin=0, yMax=10,
    zMin=-100, zMax=100
)

# Select edges within bounding box
edges = instance.edges.getByBoundingBox(
    xMin=0, xMax=10,
    yMin=-100, yMax=100,
    zMin=-100, zMax=100
)
```

### 3. getByBoundingCylinder
Select geometry within a cylinder.

```python
# Select faces within cylinder
faces = instance.faces.getByBoundingCylinder(
    point1=(0, 0, 0),
    point2=(0, 0, 10),
    radius=5.0
)

# Select edges within cylinder
edges = instance.edges.getByBoundingCylinder(
    point1=(0, 0, 0),
    point2=(0, 0, 10),
    radius=2.0
)
```

### 4. findAt
Select geometry at specific coordinates.

```python
# Select faces at specific point
faces = instance.faces.findAt(
    ((5.0, 2.5, 3.0),),  # Tuple of coordinates
)

# Multiple points
faces = instance.faces.findAt(
    ((0.0, 0.0, 0.0),),
    ((10.0, 0.0, 0.0),)
)
```

### 5. getClosest
Select geometry closest to a point.

```python
# Get closest faces to a point
result = instance.faces.getClosest(
    point=(5.0, 2.5, 3.0)
)
# Returns: {faceObj: (x, y, z), ...}

# Get the closest face object
closest_face = result[0][0]
```

### 6. getSequenceFromMask
Select geometry using mask (for advanced users).

```python
# Get all faces
mask = instance.faces.getMask()
faces = instance.faces.getSequenceFromMask(mask=mask)
```

## Create Surface

### 1. Assembly Level Surface (CRITICAL!)
```python
# Correct: Use rootAssembly.Surface() with instance geometry
rootAssembly.Surface(
    side1Faces=faces,
    name='PressureSurface'
)
# For shell, side1Faces is the top of the shell,and side2Faces is the bottom of the shell. 
# For solid, side1Faces is the solid surface.

# For edges (for line load)
rootAssembly.Surface(
    side1Edges=edges,
    name='LineLoadSurface'
)
```

### 2. Surface Sides

| Parameter | Use Case |
|-----------|----------|
| `side1Faces` | Single side selection |
| `side2Faces` | Opposite side selection |
| `faceStack` | Stack of faces |

### 3. Multiple Surfaces

```python
# Create surface on one face
rootAssembly.Surface(
    side1Faces=instance.faces.getByBoundingBox(xMin=0, xMax=10, yMin=0, yMax=10, zMin=-100, zMax=100),
    name='MasterSurface'
)

# Create surface on another face
rootAssembly.Surface(
    side1Faces=instance.faces.getByBoundingBox(xMin=-10, xMax=0, yMin=0, yMax=10, zMin=-100, zMax=100),
    name='SlaveSurface'
)
```

## Usage Examples

### 1. Pressure Load
```python
# Create surface
rootAssembly.Surface(
    side1Faces=instance.faces.getByBoundingBox(xMin=0, xMax=10, yMin=0, yMax=10, zMin=-100, zMax=100),
    name='PressureSurface'
)

# Apply pressure
mdb.models['Model'].Pressure(
    name='Pressure-1',
    createStepName='Step-1',
    region=rootAssembly.surfaces['PressureSurface'],  # Use surfaces['Name']
    magnitude=100000.0
)
```

### 2. Contact
```python
# Create surfaces
master_surface = rootAssembly.Surface(
    side1Faces=instance1.faces.getByBoundingBox(...),
    name='MasterSurface'
)

slave_surface = rootAssembly.Surface(
    side1Faces=instance2.faces.getByBoundingBox(...),
    name='SlaveSurface'
)

# Create contact
import abaqus
version = int(abaqus.__version__.split('.')[0])

if version >= 2023:
    mdb.models['Model'].SurfaceToSurfaceContactExp(
        name='Contact-1',
        createStepName='Step-1',
        main=master_surface,
        secondary=slave_surface,
        sliding=FINITE,
        interactionProperty='Frictionless'
    )
else:
    mdb.models['Model'].SurfaceToSurfaceContactExp(
        name='Contact-1',
        createStepName='Step-1',
        master=master_surface,
        slave=slave_surface,
        sliding=FINITE,
        interactionProperty='Frictionless'
    )
```

## Quick Checklist

- [ ] Use getByBoundingBox for most cases
- [ ] CRITICAL: Create Surface on rootAssembly, NOT instance
- [ ] For Pressure/Contact: use surfaces['Name'] as region
- [ ] Use side1Faces for faces, side1Edges for edges
- [ ] Save CAE file

## Output

Creates Surface for use in pressure loads and contact interactions.
