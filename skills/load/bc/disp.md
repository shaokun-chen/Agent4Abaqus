# Displacement Boundary Condition

Apply displacement boundary condition.

## Key Operations

### 0. Import Required Modules
```python
import load
```

### 1. TypeBC (example: EncastreBC)
```python
model = mdb.models['Model']
rootAssembly = model.rootAssembly
instance = rootAssembly.instances['Part-1']

# Create set on rootAssembly
# Fix face
rootAssembly.Set(
    faces=instance.faces.getByBoundingBox(...),
    name='FixedFace'
)
# Fix edge
rootAssembly.Set(
    edges=instance.edges.getByBoundingBox(...),
    name='FixedEdge'
)
# Besides getByBoundingBox, you can use other methods to select geometry,

# Apply encastre BC
model.EncastreBC(
    name='Fixed',
    createStepName='Step-1',
    region=rootAssembly.sets['FixedFace']
)
# other TypeBC: PinnedBC, XasymmBC, YasymmBC, ZasymmBC, XsymmBC, YsymmBC, ZsymmBC
```

### 2. Displacement BC
```python
# Fixed in X, free in Y and Z
model.DisplacementBC(
    name='BC-XFixed',
    createStepName='Step-1',
    region=rootAssembly.sets['FixedFace'],
    u1=0, u2=UNSET, u3=UNSET,
    ur1=0, ur2=UNSET, ur3=UNSET
)
```

### 3. Detail
```
(method) def EncastreBC(
    name: str,
    createStepName: str,
    region: Region,
    buckleCase: Literal[abaqusConstants.STRESS_PERTURBATION, abaqusConstants.NOT_APPLICABLE, abaqusConstants.BUCKLING_MODES, abaqusConstants.BUCKLE, abaqusConstants.PERTURBATION_AND_BUCKLING] = NOT_APPLICABLE,
    localCsys: str | None = None
) -> TypeBC
# other TypeBC has similar parameters

(method) def DisplacementBC(
    name: str,
    createStepName: str,
    region: Region,
    fieldName: str = "",
    u1: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    u2: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    u3: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    ur1: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    ur2: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    ur3: float | Literal[abaqusConstants.SET, abaqusConstants.UNSET] = UNSET,
    fixed: Boolean = OFF,
    amplitude: str = UNSET,
    distributionType: Literal[abaqusConstants.USER_DEFINED, abaqusConstants.FIELD, abaqusConstants.UNIFORM, abaqusConstants.DISCRETE_FIELD] = UNIFORM,
    localCsys: str | None = None,
    buckleCase: Literal[abaqusConstants.STRESS_PERTURBATION, abaqusConstants.NOT_APPLICABLE, abaqusConstants.BUCKLING_MODES, abaqusConstants.BUCKLE, abaqusConstants.PERTURBATION_AND_BUCKLING] = NOT_APPLICABLE
) -> DisplacementBC
```

## Quick Checklist

- [ ] Use rootAssembly.Set() (NOT instance.Set())
- [ ] Set must exist before BC
- [ ] Save CAE file

## Output

Applies displacement boundary condition.
