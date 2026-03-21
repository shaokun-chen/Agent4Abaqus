# Implicit Dynamic Step

Create implicit dynamic analysis step.

## Key Operations

### 0. Import Required Modules
```python
import step
```

### 1. Create Implicit Dynamic Step
```python
model = mdb.models['Model']

model.ImplicitDynamicStep(
    name='Step-1',
    previous='Initial',
    timePeriod=1.0,
    initialInc=0.01,
    maxInc=0.1,
    minInc=1e-8,
    nlgeom=OFF
)
```

### 2. With Large Displacement
```python
model.ImplicitDynamicStep(
    name='Step-1',
    previous='Initial',
    timePeriod=1.0,
    initialInc=0.01,
    nlgeom=ON
)
```

### 3. With Damping
```python
model.ImplicitDynamicStep(
    name='Step-1',
    previous='Initial',
    timePeriod=1.0,
    initialInc=0.01,
    stepMethod=FIXED_TIME_INCREMENTATION,
    matrixStorage=SOLVER_DEFAULT,
    amplitude=None,
   extrapolation=EXTRAPOLATION,
    improvedDtMethod=ON
)
```

## Quick Checklist

- [ ] nlgeom=ON for large displacement
- [ ] Save CAE file

## Output

Creates implicit dynamic step.
