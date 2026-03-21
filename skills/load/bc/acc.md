# Acceleration Boundary Condition

Apply acceleration boundary condition.

## Key Operations

### 0. Import Required Modules
```python
import load
```

### 1. Apply Acceleration
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

model.AccelerationBC(
    name='Accel-1',
    createStepName='Step-1',
    region=rootAssembly.sets['Set-1'],
    a1=9.8, a2=0.0, a3=0.0
)
```

### 2. Detail
```
(method) def AccelerationBC(
    name: str,
    createStepName: str,
    region: Region,
    fieldName: str = "",
    a1: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    a2: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    a3: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    ar1: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    ar2: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    ar3: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    amplitude: str = UNSET,
    localCsys: str | None = None,
    distributionType: Literal[abaqusConstants.USER_DEFINED, abaqusConstants.FIELD, abaqusConstants.UNIFORM] = UNIFORM
) -> AccelerationBC
```

## Quick Checklist

- [ ] Save CAE file

## Output

Applies acceleration boundary condition.
