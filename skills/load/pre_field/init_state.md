# Initial State

Define initial stress, strain, or other field variables.

## Key Operations

### 1. Initial Stress
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

model.InitialState(
    name='InitialStress',
    region=rootAssembly.sets['AllElements'],
    sigma1=-100.0,
    sigma2=-100.0,
    sigma3=-100.0
)
```

### 2. Initial Pore Pressure
```python
model.InitialState(
    name='InitialPorePressure',
    region=rootAssembly.sets['SoilRegion'],
    porePressure=0.0
)
```

## Quick Checklist

- [ ] Define in Initial step
- [ ] Use appropriate field variables
- [ ] Save CAE file

## Output

Sets initial conditions.
