# Shell Element Types

Set element types for shell elements.

## Key Operations

### 0. Import Required Modules
```python
import mesh
from mesh import ElemType # Must import ElemType from mesh module!
```

### 1. Set Shell Element Type
```python
part = mdb.models['Model'].parts['ShellPart']

# Set element types - use part.faces
part.setElementType(
    elemTypes=(
        ElemType(elemCode=S4R, elemLibrary=STANDARD),
        ElemType(elemCode=S3, elemLibrary=STANDARD)
    ),
    regions=(part.faces,)
)
```

### Common Element Codes

#### Quadrilateral Elements

| Element | Description | Use Case |
|---------|-------------|----------|
| S4R | 4-node shell, reduced integration | **Default for most cases** - general purpose |
| S4 | 4-node shell, full integration | Higher accuracy, slower than S4R |
| S4R5 | 4-node shell, thin | For thin shells (thickness < 1/10 span) |
| S4I | 4-node shell, incompatible modes | Better bending accuracy |
| S3 | 3-node triangular shell | For complex geometry transitions |
| S3R | 3-node triangular, reduced | Better than S3 for most cases |

#### Other Shell Elements

| Element | Description | Use Case |
|---------|-------------|----------|
| STRI3 | 3-node triangular | Simple triangular element |
| STRI65 | 6-node triangular | Higher order triangular |
| SAX1 | Axisymmetric shell | For axisymmetric problems |

## Element Selection Guide

### Recommended Workflow

1. **Default Choice**: Use S4R for most cases
2. **Thin Shells**: Use S4R5
3. **Complex Geometry**: Use S4R + S3R (as backup)
4. **High Accuracy**: Use S4 or S4I

### By Analysis Type

| Analysis Type | Recommended Element |
|--------------|-------------------|
| Linear Static | S4R |
| Non-linear Large Strain | S4R, S4 |
| Dynamic | S4R |
| Thermal | S4R |
| Buckling | S4R, S4I |

### By Geometry

| Geometry | Recommended Element |
|----------|-------------------|
| Simple plate | S4R |
| Thin plate/shell | S4R5 |
| Complex CAD | S4R + S3R |
| Axisymmetric | SAX1 |

#### Cohesive Elements

| Element | Description | Use Case |
|---------|-------------|----------|
| COH2D4 | 4-node cohesive | **Default for 2D cohesive** |
| COH2D6 | 6-node cohesive | Higher accuracy |

#### Continuum Shell Elements

| Element | Description | Use Case |
|---------|-------------|----------|
| SC8R | 8-node continuum shell | **Default for continuum shell** |
| SC6R | 6-node continuum shell | For transitions |

#### Membrane Elements

| Element | Description | Use Case |
|---------|-------------|----------|
| M3D3 | 3-node membrane | Plane stress only |
| M3D4 | 4-node membrane | Plane stress only |

## Quick Checklist

- [ ] Import ElemType from mesh module!
- [ ] Use part.faces or sets of faces
- [ ] elemTypes must be tuple with comma
- [ ] Save CAE file

## Output

Sets element types for shell.
