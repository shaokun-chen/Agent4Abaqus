# Linear Buckling Step

Create linear buckling analysis step.

## Key Operations

### 0. Import Required Modules
```python
import step
```

### 1. Create Buckling Step
```python
model = mdb.models['Model']

# Create linear buckling step
model.BuckleStep(
    name='BuckleStep',
    previous='Initial',
    numEigen=10,          # 求前10阶屈曲模态
    vectors=18,           # Lanczos向量数（一般 > numEigen）
    maxIterations=300
)
```

### Signature
```python
(method) def BuckleStep(
    name: str,
    previous: str,
    numEigen: int,
    description: str = "",
    eigensolver: Literal[abaqusConstants.LANCZOS, abaqusConstants.SUBSPACE] = SUBSPACE,
    minEigen: float | None = None,
    maxEigen: float | None = None,
    vectors: int | None = None,
    maxIterations: int = 30,
    blockSize: Literal[abaqusConstants.DEFAULT] = DEFAULT,
    maxBlocks: Literal[abaqusConstants.LANCZOS, abaqusConstants.DEFAULT] = DEFAULT,
    matrixStorage: Literal[abaqusConstants.SYMMETRIC, abaqusConstants.SOLVER_DEFAULT, abaqusConstants.UNSYMMETRIC] = SOLVER_DEFAULT,
    maintainAttributes: Boolean = False
) -> BuckleStep
```

## Quick Checklist

- [ ] Save CAE file

## Output

Creates linear buckling step.
