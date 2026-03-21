# Mohr-Coulomb Plasticity

Define Mohr-Coulomb plasticity material properties for geological materials (soil, rock, concrete).

## Key Operations

### 0. Import Required Modules
```python
import material
```

### 1. Mohr-Coulomb Material Definition
```python
material = mdb.models['Model'].materials['Concrete']

material.MohrCoulombPlasticity(
    table=(
        (30.0, 0.0),  # (cohesion, friction angle in degrees)
        (35.0, 5.0),
        (40.0, 10.0),
    ),
    deviatoricEccentricity=0.5,
    meridionalEccentricity=0.5,
)
material.MohrCoulombPlasticity.MohrCoulombHardening(
    table=(
        (10e3, 0.0),   # cohesion c vs plastic strain
        (20e3, 0.05),
        (30e3, 0.1),
    )
)
```

## Method Signature
```python
(method) def MohrCoulombPlasticity(
    table: tuple | NDArray,
    deviatoricEccentricity: float | None = None,
    meridionalEccentricity: float = 0,
    temperatureDependency: Boolean = OFF,
    dependencies: int = 0,
    useTensionCutoff: Boolean = OFF
) -> MohrCoulombPlasticity

(method) def MohrCoulombHardening(
    table: tuple,
    temperatureDependency: Boolean = OFF,
    dependencies: int = 0
) -> None
```

## Parameters

| Parameter | Description |
|-----------|-------------|
| table | (cohesion, friction angle) pairs |
| deviatoricEccentricity | Flow stress eccentricity (default 0.5) |
| meridionalEccentricity | Meridional eccentricity (default 0.5) |
| temperatureDependency | Enable temperature dependency |
| dependencies | Number of field variable dependencies |
| useTensionCutoff | Use tension cutoff option |

## Common Parameters Table

| Material | Cohesion (MPa) | Friction Angle (°) |
|----------|----------------|-------------------|
| Clay | 0.01-0.1 | 15-25 |
| Sand | 0.0-0.01 | 30-40 |
| Concrete | 1.0-5.0 | 30-40 |
| Rock | 5.0-20.0 | 40-60 |

## Quick Checklist

- [ ] Define Elastic properties first
- [ ] Set reasonable cohesion and friction angle
- [ ] Use deviatoricEccentricity for smooth surface
- [ ] Only one kind of plasticity property per material, if use Mohr-Coulomb, do not use other plasticity properties
- [ ] Save CAE file

## Output

Creates Mohr-Coulomb plasticity material definition.