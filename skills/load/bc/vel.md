# Velocity Boundary Condition

Apply velocity boundary condition.

## Key Operations

### 0. Import Required Modules
```python
import load
```

### 1. Apply Velocity
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

model.VelocityBC(
    name='Velocity-1',
    createStepName='Step-1',
    region=rootAssembly.sets['Set-1'],
    v1=1.0, v2=0.0, v3=0.0,
    vr1=UNSET, vr2=UNSET, vr3=UNSET
)
```

### 2. Detail
```
(method) def VelocityBC(
    name: str,
    createStepName: str,
    region: Region,
    fieldName: str = "",
    v1: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    v2: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    v3: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    vr1: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    vr2: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    vr3: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    amplitude: str = UNSET,
    localCsys: str | None = None,
    distributionType: Literal[abaqusConstants.USER_DEFINED, abaqusConstants.FIELD, abaqusConstants.UNIFORM] = UNIFORM
) -> VelocityBC
```

## Quick Checklist

- [ ] Save CAE file

## Output

Applies velocity boundary condition.
