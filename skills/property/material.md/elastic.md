# Elastic Material

Define linear elastic material properties.

## Key Operations

### 0. Import Required Modules
```python
import material
```

### 1. Isotropic Elastic
```python
model = mdb.models['Model']

# Create material
material = model.Material(name='Steel')
material.Elastic(table=((200000.0, 0.3), ))  # (E, nu)
```

### 2. Lamina Elastic
```python
material = model.Material(name='Lamina')
material.Elastic(
    type=LAMINA,
    table=(
        (E1, E2, nu12, G12, G13, G23),
    )
)
```

### 3. Orthotropic Elastic
```python
material = model.Material(name='Orthotropic')
material.Elastic(type=ENGINEERING_CONSTANTS, table=((
    150000.0, 15000.0, 15000.0,  # E1, E2, E3
    0.3, 0.3, 0.3,               # nu12, nu13, nu23
    10000.0, 10000.0, 5000.0     # G12, G13, G23
), ))
# or
material = model.Material(name='Orthotropic')
material.Elastic(type=ORTHOTROPIC, table=((
    200000.0, 100000.0, 200000.0, # D1111, D1122, D2222
    100000.0, 100000.0, 200000.0, # D1133, D2233, D3333
    80000.0, 80000.0, 80000.0     # D1212, D1313, D2323
), ))
```

### 4. Anisotropic (Fully Orthotropic)
```python
material = model.Material(name='Anisotropic')

material.Elastic(
    type=ANISOTROPIC,
    table=(
        (
            200000.0, 100000.0, 100000.0,  # D11, D22, D33
            0.0, 0.0, 0.0,                  # D12, D13, D23
            80000.0, 80000.0, 80000.0,      # D44, D55, D66
            0.0, 0.0, 0.0,                  # D14, D15, D16
            0.0, 0.0, 0.0,                  # D24, D25, D26
            0.0, 0.0, 0.0,                  # D34, D35, D36
            0.0, 0.0, 0.0                   # D45, D46, D56
        ),
    )
)
```

### 5. Engineering Constants
```python
material = model.Material(name='EngineeringConstants')
material.Elastic(type=ENGINEERING_CONSTANTS, table=(
    (150000.0, 15000.0, 15000.0,  # E1, E2, E3
     0.3, 0.3, 0.3,               # nu12, nu13, nu23
     10000.0, 10000.0, 5000.0)    # G12, G13, G23
))
```

### 7. With Temperature Dependency
```python
material = model.Material(name='SteelTempDep')
material.Elastic(table=(
    (200000.0, 0.3, 20.0),   # E, nu, temperature
    (190000.0, 0.3, 100.0),
    (180000.0, 0.3, 200.0),
    (170000.0, 0.3, 300.0),
))
```

### 8. With Density (for Dynamic Analysis)
```python
material = model.Material(name='SteelDynamic')
material.Elastic(table=((200000.0, 0.3), ))
material.Density(table=((7.85e-9, ), ))  # ton/mm³
```

### 9. Detail
```
(method) def Elastic(
    table: tuple | NDArray,
    type: Literal[abaqusConstants.ISOTROPIC, abaqusConstants.ORTHOTROPIC, abaqusConstants.ANISOTROPIC, abaqusConstants.ENGINEERING_CONSTANTS, abaqusConstants.LAMINA, abaqusConstants.TRACTION, abaqusConstants.COUPLED_TRACTION, abaqusConstants.SHORT_FIBER, abaqusConstants.SHEAR, abaqusConstants.BILAMINA] = ISOTROPIC,
    noCompression: Boolean = OFF,
    noTension: Boolean = OFF,
    temperatureDependency: Boolean = OFF,
    dependencies: int = 0,
    moduli: Literal[abaqusConstants.LONG_TERM, abaqusConstants.INSTANTANEOUS] = LONG_TERM
) -> Elastic
```

## Quick Checklist

- [ ] For composites: confirm fiber direction (1-direction)
- [ ] For temperature-dependent: ensure temperature range is correct
- [ ] Save CAE file

## Output

Creates elastic material definition.
