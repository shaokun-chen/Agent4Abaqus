# Heat Flux

Apply heat flux (surface or body).

## Key Operations

### 1. Surface Heat Flux
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly

model.SurfaceHeatFlux(
    name='HeatFlux-1',
    createStepName='Step-Heat',
    region=rootAssembly.surfaces['Surface-1'],
    magnitude=1000.0,
    distributionType=UNIFORM
)
```

### 2. Body Heat Flux
```python
model.BodyHeatFlux(
    name='BodyHeatFlux-1',
    createStepName='Step-Heat',
    region=rootAssembly.sets['AllElements'],
    magnitude=100.0,
    distributionType=UNIFORM
)
```

## Quick Checklist

- [ ] Use Surface for surface heat flux
- [ ] Use Set for body heat flux
- [ ] Save CAE file

## Output

Applies heat flux load.
