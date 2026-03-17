# INTERACTION Stage Skills

Create interactions (contacts) and constraints.

> **NOTE**: All parameters should be adjusted based on actual requirements from task plan. The values shown in examples are for reference only.

## Required Imports

```python
from abaqus import *
from abaqusConstants import *
import interaction
```

## Overview

INTERACTION stage creates contact interactions and constraints between surfaces.

## Version Detection

ABAQUS 2022 and earlier use `master`/`slave` parameters.
ABAQUS 2023 and later use `main`/`secondary` parameters.

```python
# Detect version and set parameter names
import abaqus
abaqus_version = int(abaqus.__version__.split('.')[0])  # e.g., 2023

if abaqus_version >= 2023:
    master_param = 'main'
    slave_param = 'secondary'
else:
    master_param = 'master'
    slave_param = 'slave'
```

## Key Operations

### 1. CRITICAL: Create Surface on rootAssembly (NOT on instance!)
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly
instance = rootAssembly.instances['Part-1']

# CRITICAL: Create Surface on rootAssembly, NOT on instance
# Wrong: instance.Surface(...)  # ❌
# Correct:
master_surface = rootAssembly.Surface(
    side1Faces=instance.faces.getByBoundingBox(xMin=0.049, xMax=0.051, yMin=0, yMax=0.1, zMin=0, zMax=0.05),
    name='MasterSurface'
)

slave_surface = rootAssembly.Surface(
    side1Faces=instance.faces.getByBoundingBox(xMin=-0.001, xMax=0.001, yMin=0, yMax=0.1, zMin=0, zMax=0.05),
    name='SlaveSurface'
)
```

### 2. Create Contact Interaction (SurfaceToSurfaceContactExp)

#### ABAQUS <= 2022 (master/slave)
```python
model.SurfaceToSurfaceContactExp(
    name='Contact-1',
    createStepName='Step-1',
    master=master_surface,      # Use 'master' for <=2022
    slave=slave_surface,        # Use 'slave' for <=2022
    sliding=FINITE,
    interactionProperty='Frictionless',
    adjustMethod=NONE,
    initialClearance=OMIT,
    continuationMethod=IMPORTANT_NODES
)
```

#### ABAQUS >= 2023 (main/secondary)
```python
model.SurfaceToSurfaceContactExp(
    name='Contact-1',
    createStepName='Step-1',
    main=master_surface,        # Use 'main' for >=2023
    secondary=slave_surface,     # Use 'secondary' for >=2023
    sliding=FINITE,
    interactionProperty='Frictionless',
    adjustMethod=NONE,
    initialClearance=OMIT,
    continuationMethod=IMPORTANT_NODES
)
```

#### Version-Aware Implementation
```python
# Get ABAQUS version
import abaqus
abaqus_version = int(abaqus.__version__.split('.')[0])

# Build kwargs based on version
if abaqus_version >= 2023:
    contact_kwargs = {
        'main': master_surface,
        'secondary': slave_surface
    }
else:
    contact_kwargs = {
        'master': master_surface,
        'slave': slave_surface
    }

# Create contact
model.SurfaceToSurfaceContactExp(
    name='Contact-1',
    createStepName='Step-1',
    sliding=FINITE,
    interactionProperty='Frictionless',
    **contact_kwargs
)
```

### 3. Create Self-Contact
```python
# Self-contact (same surface as master and slave)
model.SurfaceToSurfaceContactExp(
    name='SelfContact',
    createStepName='Step-1',
    main=contact_surface,
    secondary=contact_surface,
    sliding=FINITE,
    interactionProperty='Frictionless'
)
```

### 4. Create Frictional Contact
```python
# Frictional contact with coefficient 0.3
model.SurfaceToSurfaceContactExp(
    name='FrictionalContact',
    createStepName='Step-1',
    master=master_surface,
    slave=slave_surface,
    sliding=FINITE,
    interactionProperty='FrictionWithCoefficient',
    frictionCoefficient=0.3
)
```

### 5. Create Tie Constraint

#### Using Constraint command
```python
# Tie constraint - welds two surfaces together
model.Tie(
    name='Tie-1',
    master=master_surface,
    slave=slave_surface,
    positionTolerance=0.0,
    adjust=ON,
    constraint=KINEMATIC
)
```

### 6. Create Rigid Body Constraint
```python
# Rigid body constraint
model.RigidBody(
    name='RigidBody-1',
    surface=ref_surface,
    attachToRegion=ON
)
```

### 7. Create Coupling Constraint
```python
# Coupling constraint - couples reference point to region
# First create reference point
region1 = rootAssembly.ReferencePoint(point=(x, y, z))
rootAssembly.Set(referencePoints=(region1,), name='RP-Set')

# Then create coupling
model.Coupling(
    name='Coupling-1',
    controlPoint=rootAssembly.sets['RP-Set'],
    surface=slave_surface,
    influenceRadius=WHOLE_SURFACE,
    couplingType=KINEMATIC,
    localCsys=None
)
```

### 8. Create Interaction Property (Contact Property)
```python
# Create contact property
model.ContactProperty('Frictionless')
model.contactProperties['Frictionless'].NormalBehavior(
    pressureOverclosure=EXPONENTIAL,
    maxStiffness=None,
    table=((1e10, 0.0),),
    interactionPriority=0,
    allowSeparation=ON,
    constraintEnforcementMethod=DEFAULT
)

# Create frictional contact property
model.ContactProperty('FrictionWithCoefficient')
model.contactProperties['FrictionWithCoefficient'].TangentialBehavior(
    formulation=PENALTY,
    directionality=ISOTROPIC,
    slipRateDependency=OFF,
    pressureDependency=OFF,
    temperatureDependency=OFF,
    dependencies=0,
    table=((0.3,),),
    shearStressLimit=None,
    maximumElasticSlip=FRACTION,
    fraction=0.05,
    absoluteZeroDistance=None,
    table2=((20.0,),),
    maximumSlipDistance=None
)
model.contactProperties['FrictionWithCoefficient'].NormalBehavior(
    pressureOverclosure=EXPONENTIAL,
    maxStiffness=None,
    table=((1e10, 0.0),),
    interactionPriority=0,
    allowSeparation=ON,
    constraintEnforcementMethod=DEFAULT
)
```

## Contact Types Summary

| Contact Type | Method | Use Case |
|--------------|--------|----------|
| Surface-to-Surface | SurfaceToSurfaceContactExp | General contact between two surfaces |
| Self-Contact | SurfaceToSurfaceContactExp | Contact within same surface |
| Edge-to-Edge | EdgeToEdgeContact | Contact between edges |
| Tie | Tie | Weld two surfaces together |
| Rigid Body | RigidBody | Constrain region as rigid |
| Coupling | Coupling | Connect RP to region |

## Constraint Types Summary

| Constraint Type | Method | Use Case |
|-----------------|--------|----------|
| Tie | Tie | Permanent bond |
| Rigid Body | RigidBody | Rigid region |
| Coupling | Coupling | Connect RP to region |
| Multi-Point Constraint | MPC | Specify constraint equation |
| Display Body | DisplayBody | Visualization only |

## Common Parameters

### sliding
- `FINITE`: Finite sliding (allows large relative motion)
- `SMALL`: Small sliding

### interactionProperty
- `Frictionless`: No friction
- `FrictionWithCoefficient`: Friction with coefficient
- `Hard Contact`: Hard contact pressure-overclosure

### constraint (Tie)
- `KINEMATIC`: Kinematic coupling
- `DISTRIBUTING`: Distributing coupling
