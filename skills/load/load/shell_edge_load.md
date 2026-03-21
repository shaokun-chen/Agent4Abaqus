# Shell Edge Load

Apply edge load on shell elements.

## Key Operations

### 1. Shell Edge Load
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

model.ShellEdgeLoad(
    name='EdgeLoad-1',
    createStepName='BuckleStep',
    distributionType=UNIFORM,
    field='',
    localCsys=None,
    magnitude=-1.0,
    name='Load-1',
    region=rootAssembly.sets['Set-LoadEdges'],
    traction=NORMAL
)
```

### 2. Signature
```python
(method) def ShellEdgeLoad(
    name: str,
    createStepName: str,
    region: Region,
    magnitude: float,
    distributionType: Literal[abaqusConstants.USER_DEFINED, abaqusConstants.FIELD, abaqusConstants.UNIFORM] = UNIFORM,
    field: str = "",
    amplitude: str = UNSET,
    angle: float = 0,
    axis: Literal[abaqusConstants.AXIS_1, abaqusConstants.AXIS_3, abaqusConstants.AXIS_2, abaqusConstants.GENERAL] = AXIS_1,
    localCsys: int = GENERAL,
    userCsys: str = GENERAL,
    directionVector: tuple = (),
    follower: Boolean = ON,
    resultant: Boolean = OFF,
    traction: Literal[abaqusConstants.TRANSVERSE, abaqusConstants.SHEAR, abaqusConstants.GENERAL, abaqusConstants.NORMAL, abaqusConstants.MOMENT] = NORMAL
) -> ShellEdgeLoad
```

## Quick Checklist

- [ ] Use edge Set for region
- [ ] Define direction vector
- [ ] Save CAE file

## Output

Applies shell edge load.
