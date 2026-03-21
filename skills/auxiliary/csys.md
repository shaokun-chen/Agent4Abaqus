# Coordinate System

Define and manage coordinate systems in ABAQUS.

## Key Operations

### 0. Import Required Modules
```python
import assembly
from abaqusConstants import CARTESIAN, CYLINDRICAL, SPHERICAL
```

### 1. Create Cartesian Coordinate System
```python
rootAssembly = mdb.models['Model'].rootAssembly

# Create By Three Points
datum = rootAssembly.DatumCsysByThreePoints(
    name='Datum-CSYS-1',
    coordSysType=CARTESIAN,
    point1=(0, 0, 0),
    point2=(1, 0, 0),
    point3=(0, 1, 0)
)
```

### 2. Create Cylindrical Coordinate System
```python
datum = mdb.models['Model'].rootAssembly.DatumCsysByThreePoints(
    name='Datum-CSYS-Cylindrical',
    coordSysType=CYLINDRICAL,
    point1=(0, 0, 0),
    point2=(1, 0, 0),
    point3=(0, 1, 0)
)
```

### 3. Create Spherical Coordinate System
```python
datum = mdb.models['Model'].rootAssembly.DatumCsysByThreePoints(
    name='Datum-CSYS-Spherical',
    coordSysType=SPHERICAL,
    point1=(0, 0, 0),
    point2=(1, 0, 0),
    point3=(0, 1, 0)
)
```

### 4. Create Datum by Axis
```python
# Create from edge direction
datum = orig.DatumCsysByAxis(
    name='Datum-CSYS-Axis',
    axis=(0, 0, 1),      # Z-axis direction
    point1=(0, 0, 0)     # Origin
)
```

## Method Signatures

```python
(method) def DatumCsysByThreePoints(
    name: str,
    coordSysType: Literal[CARTESIAN, CYLINDRICAL, SPHERICAL] = CARTESIAN,
    point1: tuple = (0.0, 0.0, 0.0),
    point2: tuple = (1.0, 0.0, 0.0),
    point3: tuple = (0.0, 1.0, 0.0),
    assembly: Assembly = None
) -> DatumCsys

(method) def DatumCsysByAxis(
    name: str,
    axis: tuple,
    point1: tuple,
    coordSysType: Literal[CARTESIAN, CYLINDRICAL, SPHERICAL] = CARTESIAN,
    assembly: Assembly = None
) -> DatumCsys
```

## Coordinate System Types

| Type | Description | Use Case |
|------|-------------|----------|
| CARTESIAN | X, Y, Z axes | General 3D analysis |
| CYLINDRICAL | R, θ, Z | Axisymmetric problems |
| SPHERICAL | R, θ, φ | Spherical symmetry |

## Quick Checklist

- [ ] Use correct coordSysType for problem
- [ ] Define point1 (origin), point2 (X-axis), point3 (XY-plane)
- [ ] For cylindrical, point2 is on R-axis, point3 is in θ direction
- [ ] Save CAE file

## Output

Creates coordinate system datum for mesh orientation, boundary conditions, etc.