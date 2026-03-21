# Plastic Material

Define plastic (plasticity) material properties.

## Key Operations

### 0. Import Required Modules
```python
import material
```

### 1. Metal Plasticity
```python
material = mdb.models['Model'].materials['Steel']

# Plastic properties (yield stress, plastic strain)
material.Plastic(table=(
    (250.0, 0.0),      # (yield stress, plastic strain)
    (300.0, 0.05),
    (350.0, 0.10),
    (400.0, 0.15)
))
```
### 2. Detail
```python
(method) def Plastic(
    table: tuple | NDArray,
    hardening: Literal[abaqusConstants.ISOTROPIC, abaqusConstants.KINEMATIC, abaqusConstants.COMBINED, abaqusConstants.JOHNSON_COOK, abaqusConstants.USER] = ISOTROPIC,
    rate: Boolean = OFF,
    dataType: Literal[abaqusConstants.HALF_CYCLE, abaqusConstants.PARAMETERS, abaqusConstants.STABILIZED] = HALF_CYCLE,
    strainRangeDependency: Boolean = OFF,
    numBackstresses: int = 1,
    temperatureDependency: Boolean = OFF,
    dependencies: int = 0,
    extrapolation: Literal[abaqusConstants.CONSTANT, abaqusConstants.LINEAR] = CONSTANT
) -> Plastic
```

## Quick Checklist

- [ ] First row must have 0 plastic strain
- [ ] Use Elastic material first
- [ ] Use consistent stress units
- [ ] Save CAE file

## Output

Creates plasticity material definition.