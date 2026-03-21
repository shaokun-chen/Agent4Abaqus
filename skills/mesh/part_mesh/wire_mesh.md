# Part Mesh - Wire

Generate mesh on wire parts.

## Key Operations

### 0. Import Required Modules
```python
import mesh
from mesh import ElemType
```

### 1. Seed and Mesh Wire
```python
part = mdb.models['Model'].parts['WirePart']

# Global seed
part.seedPart(size=0.5, deviationFactor=0.1, minSizeFactor=0.1)

# Generate mesh
part.generateMesh()
```

## Quick Checklist

- [ ] Seed part before generating mesh
- [ ] Don't set mesh controls
- [ ] Save CAE file

## Output

Generates mesh on wire part.
