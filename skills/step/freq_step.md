# Frequency Step

Create frequency (modal) analysis step.

## Key Operations

### 0. Import Required Modules
```python
import step
```

### 1. Create Frequency Step
```python
model = mdb.models['Model']

# Create frequency step
model.FrequencyStep(
    name='Step-1',
    previous='Initial',
    numEigen=10,
    shift=0.0
)
```

### 2. Signature
```python
(method) def FrequencyStep(
    name: str,
    previous: str,
    eigensolver: Literal[abaqusConstants.AMS, abaqusConstants.LANCZOS, abaqusConstants.SUBSPACE],
    numEigen: Literal[abaqusConstants.ALL] = ALL,
    description: str = "",
    shift: float = 0,
    minEigen: float | None = None,
    maxEigen: float | None = None,
    vectors: int | None = None,
    maxIterations: int = 30,
    blockSize: Literal[abaqusConstants.DEFAULT] = DEFAULT,
    maxBlocks: Literal[abaqusConstants.DEFAULT] = DEFAULT,
    normalization: Literal[abaqusConstants.MASS, abaqusConstants.DISPLACEMENT] = DISPLACEMENT,
    propertyEvaluationFrequency: float | None = None,
    projectDamping: Boolean = ON,
    acousticCoupling: Literal[abaqusConstants.AC_OFF, abaqusConstants.AC_ON, abaqusConstants.TIE, abaqusConstants.AC_PROJECTION] = AC_ON,
    acousticRangeFactor: float = 1,
    frictionDamping: Boolean = OFF,
    matrixStorage: Literal[abaqusConstants.SYMMETRIC, abaqusConstants.SOLVER_DEFAULT, abaqusConstants.UNSYMMETRIC] = SOLVER_DEFAULT,
    maintainAttributes: Boolean = False,
    simLinearDynamics: Boolean = OFF,
    residualModes: Boolean = OFF,
    substructureCutoffMultiplier: float = 5,
    firstCutoffMultiplier: float = 1,
    secondCutoffMultiplier: float = 1,
    residualModeRegion: str | None = None,
    residualModeDof: str | None = None,
    limitSavedEigenvectorRegion: SymbolicConstant | None = None
) -> FrequencyStep
```

## Quick Checklist

- [ ] DO NOT set historyOutputRequests for frequency step (not applicable for modal analysis)
- [ ] Save CAE file

## Output

Creates frequency analysis step.
