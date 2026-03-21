# Part Mesh - Solid

Generate mesh on solid parts.

## Key Operations

### 0. Import Required Modules
```python
import mesh
from mesh import ElemType
```

### 1. Seed Part
```python
part = mdb.models['Model'].parts['Part']

# Global seed
part.seedPart(size=2.0, deviationFactor=0.1, minSizeFactor=0.1)

# Generate mesh
part.generateMesh()
```

### 2. Local Seed on Edges
```python
# Seed on specific edges
part.seedEdgeByNumber(
    constraint=FINER,
    edges=part.edges.getByBoundingBox(xMin=0, xMax=10, yMin=0, yMax=10, zMin=0, zMax=10),
    number=20
)
```

## Quick Checklist

- [ ] Seed part before generating mesh
- [ ] Do not set mesh controls if not necessary
- [ ] Save CAE file

## Output

Generates mesh on solid part.
