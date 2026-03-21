# Wire Element Types

Set element types for wire (1D) elements.

## Key Operations

### 0. Import Required Modules
```python
import mesh
from mesh import ElemType # Must import ElemType from mesh module!
```

### 1. Set Wire Element Type
```python
part = mdb.models['Model'].parts['WirePart']

# Set element types - use part.edges
part.setElementType(
    elemTypes=(
        ElemType(elemCode=B31, elemLibrary=STANDARD),
        ElemType(elemCode=B32, elemLibrary=STANDARD)
    ),
    regions=(part.edges,)
)
```

### Common Element Codes

#### Beam Elements (Timoshenko)

| Element | Description | Use Case |
|---------|-------------|----------|
| B31 | 2-node beam, Timoshenko | **Default for most cases** - good accuracy/speed |
| B32 | 3-node beam, Timoshenko | Higher accuracy for curved beams |
| B31H | 2-node beam, hybrid | For warping in open sections |
| B32H | 3-node beam, hybrid | Higher order hybrid |
| B33 | 2-node beam, Euler-Bernoulli | For thin beams (shear deformation neglected) |

#### Truss Elements

| Element | Description | Use Case |
|---------|-------------|----------|
| T3D2 | 2-node 3D truss | **Default for trusses** - axial load only |
| T3D3 | 3-node 3D truss | Higher accuracy for long trusses |
| T2D2 | 2-node 2D truss | For planar trusses |
| T2D3 | 3-node 2D truss | Higher accuracy for 2D |

#### Other Wire Elements

| Element | Description | Use Case |
|---------|-------------|----------|
| PIPE2D2 | 2-node pipe | For pipe elements in 2D |
| PIPE3D2 | 2-node pipe | For pipe elements in 3D |
| ELBOW | Elbow pipe | For curved pipes |

## Element Selection Guide

### Recommended Workflow

1. **Default Choice**: Use B31 for beams
2. **Curved/Complex**: Use B32
3. **Trusses**: Use T3D2
4. **Thin Beams**: Use B33 (Euler-Bernoulli)

### By Analysis Type

| Analysis Type | Recommended Element |
|--------------|-------------------|
| Linear Static | B31, T3D2 |
| Non-linear | B31, B32 |
| Modal | B31, T3D2 |
| Buckling | B31, B32 |

### By Component

| Component | Recommended Element |
|----------|-------------------|
| Frame structure | B31, B32 |
| Truss structure | T3D2, T3D3 |
| Cable | T3D2 |
| Thin beam | B33 |
| Pipe | PIPE2D2, PIPE3D2 |

## Quick Checklist

- [ ] Import ElemType from mesh module!
- [ ] Use part.edges or sets of edges
- [ ] elemTypes must be tuple with comma
- [ ] Save CAE file

## Output

Sets element types for wire.
