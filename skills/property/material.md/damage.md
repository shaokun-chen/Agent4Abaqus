# Damage Material

Define damage material properties for failure analysis.

## Key Operations

### 0. Import Required Modules
```python
import material
```

### 1. Ductile Damage
```python
material = mdb.models['Model'].materials['Steel']

material.DuctileDamageInitiation(
    table=((0.15, 0.0),)  # (failure strain, displacement ratio)
)
```

### 2. Detail
```
(method) def DuctileDamageInitiation(
    table: tuple | NDArray,
    definition: Literal[abaqusConstants.MSFLD, abaqusConstants.FLD] = MSFLD,
    feq: float = 10,
    fnn: float = 10,
    fnt: float = 10,
    frequency: int = 1,
    ks: float = 0,
    numberImperfections: int = 4,
    temperatureDependency: Boolean = OFF,
    dependencies: int = 0,
    alpha: float = 0,
    omega: float = 1,
    tolerance: float = 0,
    direction: Literal[abaqusConstants.NMORI, abaqusConstants.TMORI] = NMORI
) -> DamageInitiation
```

## Quick Checklist

- [ ] Use with plasticity for progressive damage
- [ ] Save CAE file

## Output

Creates damage material definition.
