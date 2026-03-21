# Pipe Pressure

Apply pressure inside or outside a pipe.

## Key Operations

### 1. Internal Pressure
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

model.PipePressure(
    name='InternalPressure',
    createStepName='Step-1',
    region=rootAssembly.sets['PipeRegion'],
    magnitude=10.0,
    direction=1,
    distributionType=HYDROSTATIC,
    fluidBulkModulus=2000.0
)
```

### 2. External Pressure
```python
model.PipePressure(
    name='ExternalPressure',
    createStepName='Step-1',
    region=rootAssembly.sets['PipeRegion'],
    magnitude=5.0,
    direction=-1,
    distributionType=UNIFORM
)
```

## Quick Checklist

- [ ] Create Set for pipe region
- [ ] Use direction=1 for internal, -1 for external
- [ ] Save CAE file

## Output

Applies pipe pressure.
