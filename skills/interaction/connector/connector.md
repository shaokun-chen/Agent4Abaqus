# Connector

Create and manage connectors for kinematic coupling, hinge joints, and other connection types.

## Key Operations

### 0. Import Required Modules
```python
from abaqus import *
from abaqusConstants import *
```

### 1. Create Wire Feature
```python
session = mdb.models['Model'].rootAssembly
session.WirePolyLine(
    points=((0, 0, 0), (10, 0, 0)),
    mergeType=IMPRINT,
    meshable=ON
)
```

### 2. Create Connector
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

# Hinge Connector
rootAssembly.engineeringFeatures.ConnectorLock(
    name='Lock-1',
    createStepName='Initial',
    region=rootAssembly.instances['Part-1'].sets['PinSet']
)

# Cartesian Connector (for translation constraints)
rootAssembly.engineeringFeatures.ConnectorCartesian(
    name='Cartesian-1',
    createStepName='Step-1',
    region=rootAssembly.instances['Part-1'].sets['SliderSet'],
    csys=rootAssembly.datums[3]
)

# Rotational Connector
rootAssembly.engineeringFeatures.ConnectorOrientation(
    name='Orient-1',
    createStepName='Initial',
    region=rootAssembly.instances['Part-1'].sets['BeamSet'],
    localCsys=rootAssembly.datums[4]
)
```

### 3. MPC (Multi-Point Constraint) Connector
```python
rootAssembly.engineeringFeatures.MPCProps(
    name='MPC-1',
    mpcType=BEAM_MPC,
    surface=rootAssembly.instances['Part-1'].surfaces['Surf-1']
)
```

### 4. Coupling Connector
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

region = rootAssembly.instances['Part-1'].sets['RefPointSet']
rootAssembly.ReferencePoint(
    point=(0, 0, 0),
    name='RP-1'
)

model.Coupling(
    name='Coupling-1',
    controlPoint=rootAssembly.sets['RP-1'],
    surface=rootAssembly.instances['Part-1'].surfaces['Surf-1'],
    influenceRadius=WHOLE_SURFACE,
    couplingType=KINEMATIC,
    localCsys=None,
    u1=ON, u2=ON, u3=ON, ur1=ON, ur2=ON, ur3=ON
)
```

---

## Connector Types

| Type | Description | Use Case |
|------|-------------|----------|
| KINEMATIC | Kinematic coupling | Rigid connection |
| DISTRIBUTING | Distributing coupling | Load distribution |
| BEAM_MPC | Beam MPC | Beam-like connection |
| HINGE | Hinge | Pin joint |
| SLOT | Slot | Slider joint |

---

## Important Notes

1. **Region Must be Set**
   - Use `rootAssembly.Set()` or `instance.Set()` to create sets first

2. **Reference Points**
   - Use `rootAssembly.ReferencePoint()` for control points
   - Reference points can be used as control points in coupling

3. **Coordinate System**
   - Use `rootAssembly.datums[]` for local coordinate systems
   - Required for directional connectors

---

## Common Errors

| Error | Solution |
|-------|----------|
| `Region is not a set` | Create set first using Set() |
| `No datums found` | Create coordinate system first |
| `Connector type invalid` | Check valid connector types |

---

## Quick Checklist

- [ ] Create wire or use existing geometry
- [ ] Create Reference Points if needed
- [ ] Define local coordinate systems for directional connectors
- [ ] Create sets for connector regions
- [ ] Use correct connector type for application
- [ ] Save CAE file

---

## Output

Creates kinematic or distributing connections between parts/regions.