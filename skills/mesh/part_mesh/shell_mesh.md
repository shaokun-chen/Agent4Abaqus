# Part Mesh - Shell

Generate mesh on shell parts.

## Key Operations

### 0. Import Required Modules
```python
import mesh
from mesh import ElemType
```

### 1. Seed and Mesh Shell
```python
part = mdb.models['Model'].parts['ShellPart']

# Global seed
part.seedPart(size=0.5, deviationFactor=0.1, minSizeFactor=0.1)

# Generate mesh
part.generateMesh()
```

## Quick Checklist

- [ ] Seed part before generating mesh
- [ ] Do not set mesh controls if not necessary
- [ ] Save CAE file

## Output

Generates mesh on shell part.
