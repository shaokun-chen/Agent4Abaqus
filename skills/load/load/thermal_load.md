# Thermal Load

Apply heat flux, convection, etc.

## Key Operations

### 1. Surface Heat Flux
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

model.SurfaceHeatFlux(
    name='HeatFlux-1',
    createStepName='Step-1',
    region=rootAssembly.surfaces['Surface-1'],
    magnitude=1000.0
)
```

### 2. Body Heat Flux
```python
model.BodyHeatFlux(
    name='BodyHeatFlux-1',
    createStepName='Step-1',
    region=rootAssembly.sets['AllElements'],
    magnitude=100.0
)
```

### 3. Convection
```python
model.Convection(
    name='Convection-1',
    createStepName='Step-1',
    region=rootAssembly.surfaces['Surface-1'],
    filmCoeff=10.0,
    sinkTemp=25.0
)
```

## Quick Checklist

- [ ] Save CAE file

## Output

Applies thermal loads.
