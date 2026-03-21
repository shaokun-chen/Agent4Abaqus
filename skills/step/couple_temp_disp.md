# Coupled Temperature-Displacement Step

Create coupled temperature-displacement analysis step for thermal-mechanical simulation.

## Key Operations

### 0. Import Required Modules
```python
import step
```

### 1. Create Coupled Temp-Disp Step
```python
model = mdb.models['Model']

if 'Initial' in model.steps.keys():
    del model.steps['Initial']

model.StaticStep(
    name='Step-1',
    previous='Initial',
    timePeriod=1.0,
    initialInc=0.1,
    maxInc=1.0,
    minInc=1e-8,
    nlgeom=OFF,
    stabilizationMethod=DISPLACEMENT,
    stabilizationMagnitude=0.0002
)
```

### 2. With Heat Transfer
```python
model.HeatTransferStep(
    name='Step-1',
    previous='Initial',
    timePeriod=1.0,
    initialInc=0.1,
    maxInc=1.0,
    minInc=1e-8,
    amplitude=RAMP,
    deltmx=100.0,
    maxtime=1e6
)
```

### 3. Fully Coupled Analysis
```python
model.StaticStep(
    name='Step-1',
    previous='Initial',
    timePeriod=1.0,
    initialInc=0.1,
    maxInc=1.0,
    minInc=1e-8,
    cetol=None,
    creepcoef=None,
    creepStrainTolerance=1e-6,
    deltmx=100.0,
    dlmx=1.0,
    etol=0.001,
    idealization=NO_IDEALIZATION,
    mxdem=3.0,
    nlgeom=OFF,
    noahar=OFF,
    PALPHA=0.0,
    P-AMPH=AMPH,
    RATTLE=0.0,
    REMOVE=OFF,
    STABILIZE=0.0,
    TOL=1e-8,
    XPL=OFF
)
```

## Parameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| name | Step name | 'Step-1' |
| previous | Previous step name | 'Initial' |
| timePeriod | Total time period | 1.0 |
| initialInc | Initial increment | 0.1 |
| maxInc | Maximum increment | 1.0 |
| minInc | Minimum increment | 1e-8 |
| nlgeom | Large displacement | ON/OFF |
| deltmx | Max temperature change | 100.0 |

## Quick Checklist

- [ ] Ensure model has temperature DOFs
- [ ] Define appropriate output requests
- [ ] Save CAE file

## Output

Creates coupled temperature-displacement analysis step for thermal-mechanical simulation.
