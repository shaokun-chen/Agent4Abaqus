# Connector BC

Apply connector load.

## Key Operations

### 0. Import Required Modules
```python
import load
```

### 1. Connector Force
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

model.ConnectorForce(
    name='Connector-1',
    createStepName='Step-1',
    region=rootAssembly.sets['ConnectorSet'],
    fastenerName='Fastener-1',
    fastenerSetName='FastenerSet-1',
    f1=100,
    f2=200,
    f3=300,
    amplitude='Amplitude-1'
)
```

### 2. Connector Moment
```python
model.ConnectorMoment(
    name='Connector-1',
    createStepName='Step-1',
    region=rootAssembly.sets['ConnectorSet'],
    fastenerName='Fastener-1',
    fastenerSetName='FastenerSet-1',
    m1=100,
    m2=200,
    m3=300,
    amplitude='Amplitude-1'
)
```

### 3. Detail
```
(method) def ConnectorForce(
    name: str,
    createStepName: str,
    region: str = "",
    fastenerName: str = "",
    fastenerSetName: str = "",
    f1: float | None = None,
    f2: float | None = None,
    f3: float | None = None,
    amplitude: str = UNSET
) -> ConnectorForce
# ConnectorMoment is similar to ConnectorForce
```

## Quick Checklist

- [ ] Save CAE file

## Output

Applies connector boundary condition.