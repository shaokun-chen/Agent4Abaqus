# Predefined Temperature Field

Define initial temperature distribution.

## Key Operations

### 1. Uniform Temperature
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

model.Temperature(
    name='InitialTemp',
    createStepName='Initial',
    region=rootAssembly.sets['AllElements'],
    magnitude=25.0
)
```

### 2. Non-uniform Temperature from ODB
```python
model.Temperature(
    name='TempFromODB',
    createStepName='Step-1',
    region=rootAssembly.sets['AllElements'],
    fileName='previous_job.odb',
    step=1,
    frame=1
)
```

### 3. Film Condition (Convection)
```python
model.Temperature(
    name='FilmTemp',
    createStepName='Step-1',
    region=rootAssembly.surfaces['Surface-1'],
    magnitude=100.0,
    subStrategyType=FILM
)
```

## Quick Checklist

- [ ] Use Temperature for thermal predefined field
- [ ] Use Initial step for initial conditions
- [ ] Save CAE file

## Output

Sets temperature predefined field.
