# Hyperelastic Material

Define hyperelastic material properties for rubber-like materials.

## Key Operations

### 0. Import Required Modules
```python
import material
```


### 1. Neo-Hookean
```python
material = mdb.models['Model'].materials['Rubber']
material.Hyperelastic(
    materialType=ISOTROPIC,
    behaviorType=NEO_HOOKE,
    testData=OFF,
    table=((1.0, 0.0),)  # (mu, D1)
)
```

### 2. Mooney-Rivlin
```python
material.Hyperelastic(
    materialType=ISOTROPIC,
    behaviorType=MOONEY_RIVLIN,
    testData=OFF,
    table=(
        (0.2, 0.0, 0.0),   # (C10, C01, D1)
        (0.3, 0.1, 0.0)
    )
)
```

### 3. Detail
```
(method) def Hyperelastic(
    table: tuple | NDArray,
    type: Literal[abaqusConstants.ARRUDA_BOYCE, abaqusConstants.MARLOW, abaqusConstants.MOONEY_RIVLIN, abaqusConstants.NEO_HOOKE, abaqusConstants.OGDEN, abaqusConstants.POLYNOMIAL, abaqusConstants.REDUCED_POLYNOMIAL, abaqusConstants.USER, abaqusConstants.VAN_DER_WAALS, abaqusConstants.YEOH, abaqusConstants.UNKNOWN] = UNKNOWN,
    moduliTimeScale: Literal[abaqusConstants.LONG_TERM, abaqusConstants.INSTANTANEOUS] = LONG_TERM,
    temperatureDependency: Boolean = OFF,
    n: int = 1,
    beta: float | Literal[abaqusConstants.FITTED_VALUE, abaqusConstants.VAN_DER_WAALS] = FITTED_VALUE,
    testData: Boolean = ON,
    compressible: Boolean = OFF,
    properties: int = 0,
    deviatoricResponse: Literal[abaqusConstants.UNIAXIAL, abaqusConstants.BIAXIAL, abaqusConstants.PLANAR] = UNIAXIAL,
    volumetricResponse: Literal[abaqusConstants.DEFAULT, abaqusConstants.VOLUMETRIC_DATA, abaqusConstants.POISSON_RATIO, abaqusConstants.LATERAL_NOMINAL_STRAIN] = DEFAULT,
    poissonRatio: float = 0,
    materialType: Literal[abaqusConstants.ISOTROPIC, abaqusConstants.ANISOTROPIC] = ISOTROPIC,
    anisotropicType: Literal[abaqusConstants.FUNG_ANISOTROPIC, abaqusConstants.FUNG_ORTHOTROPIC, abaqusConstants.HOLZAPFEL, abaqusConstants.USER_DEFINED] = FUNG_ANISOTROPIC,
    formulation: Literal[abaqusConstants.STRAIN, abaqusConstants.INVARIANT] = STRAIN,
    behaviorType: Literal[abaqusConstants.INCOMPRESSIBLE, abaqusConstants.COMPRESSIBLE] = INCOMPRESSIBLE,
    dependencies: int = 0,
    localDirections: int = 0
) -> Hyperelastic
```

## Quick Checklist

- [ ] Use testData=ON for curve fitting
- [ ] Save CAE file

## Output

Creates hyperelastic material definition.
