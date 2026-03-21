# Shell Section

Create shell section (homogeneous or composite).

## Key Operations

### 0. Import Required Modules
```python
import section
```

### 1. Homogeneous Shell Section
```python
model = mdb.models['Model']

# Create shell section
model.HomogeneousShellSection(
    name='ShellSection',
    preIntegrate=OFF,
    material='Steel',
    thicknessType=UNIFORM,
    thickness=0.01,
    thicknessField=''
)

'''
(method) HomogeneousShellSection(
    name: str,
    material: str,
    thickness: float = 0,
    numIntPts: int = 5,
    thicknessType: Literal[abaqusConstants.UNIFORM, abaqusConstants.ANALYTICAL_FIELD, abaqusConstants.DISCRETE_FIELD, abaqusConstants.NODAL_ANALYTICAL_FIELD, abaqusConstants.NODAL_DISCRETE_FIELD] = UNIFORM,
    preIntegrate: Boolean = OFF,
    poissonDefinition: Literal[abaqusConstants.DEFAULT, abaqusConstants.VALUE] = DEFAULT,
    poisson: float = 0,
    integrationRule: Literal[abaqusConstants.SIMPSON, abaqusConstants.GAUSS] = SIMPSON,
    temperature: Literal[abaqusConstants.GRADIENT, abaqusConstants.POINTWISE] = GRADIENT,
    idealization: Literal[abaqusConstants.NO_IDEALIZATION, abaqusConstants.SMEAR_ALL_LAYERS, abaqusConstants.MEMBRANE, abaqusConstants.BENDING] = NO_IDEALIZATION,
    nTemp: int | None = None,
    thicknessModulus: float | None = None,
    useDensity: Boolean = OFF,
    density: float = 0,
    thicknessField: str = "",
    nodalThicknessField: str = ""
)
'''
```

## Quick Checklist

- [ ] Material must exist first
- [ ] If set is needed, use 'faces' to select geometry
- [ ] Don't use CompositeShellSection
- [ ] Don't use *ShellSection for CompositeLayup
- [ ] Save CAE file

## Output

Creates shell section definition.
