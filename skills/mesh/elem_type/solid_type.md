# Solid Element Types

Set element types for solid (3D) elements.

## Key Operations

### 0. Import Required Modules
```python
import mesh
from mesh import ElemType # Must import ElemType from mesh module!
```

### 1. Set Solid Element Type
```python
part = mdb.models['Model'].parts['Part']

# Set element types - CRITICAL: use part.cells directly, NOT sets!
part.setElementType(
    elemTypes=(
        ElemType(elemCode=C3D8R, elemLibrary=STANDARD, 
            kinematicSplit=AVERAGE_STRAIN, hourglassControl=DEFAULT),
        ElemType(elemCode=C3D6, elemLibrary=STANDARD),
        ElemType(elemCode=C3D4, elemLibrary=STANDARD)
    ),
    regions=(part.cells,)
)
```

### Common Element Codes

#### Hexahedral (Brick) Elements

| Element | Description | Use Case |
|---------|-------------|----------|
| C3D8R | 8-node brick, reduced integration | **Default for most cases** - good accuracy/speed balance |
| C3D8I | 8-node brick, incompatible modes | Better bending accuracy than C3D8R |
| C3D8 | 8-node brick, full integration | Higher accuracy, slower |
| C3D20R | 20-node brick, reduced integration | High accuracy for complex stress states |
| C3D20 | 20-node brick, full integration | Highest accuracy, computationally expensive |
| C3D20P | 20-node brick, full integration, pressure | For incompressible or nearly incompressible materials |

#### Tetrahedral Elements

| Element | Description | Use Case |
|---------|-------------|----------|
| C3D10 | 10-node tetrahedron, quadratic | **Default for complex geometry** - good for irregular meshes |
| C3D10M | 10-node tetrahedron, modified | Better hourglass control than C3D10 |
| C3D4 | 4-node tetrahedron, linear | Fast but less accurate - only for coarse meshes |

#### Wedge (Prism) Elements

| Element | Description | Use Case |
|---------|-------------|----------|
| C3D6 | 6-node wedge | Transition between hex and tet meshes |
| C3D15 | 15-node wedge | Higher order for better accuracy |

## Element Selection Guide

### Recommended Workflow

1. **Default Choice**: Use C3D8R for hex meshes
2. **Complex Geometry**: Use C3D10 for tet meshes
3. **High Accuracy Needed**: Use C3D20R or C3D20
4. **Bending Problems**: Use C3D8I (incompatible modes)

### By Analysis Type

| Analysis Type | Recommended Element |
|--------------|-------------------|
| Linear Static | C3D8R, C3D10 |
| Non-linear Static | C3D8R, C3D8I, C3D10M |
| Dynamic Explicit | C3D8R, C3D4 (coarse) |
| Modal Analysis | C3D8R, C3D10 |
| Thermal | DC3D8, DC3D10 |
| Coupled Thermal-Structural | C3D8RT, C3D10MT |
| Consolidation/Geotechnical | C3D8P, C3D10P |
| Electromagnetic | EC3D8R, EC3D10E |

### By Geometry

| Geometry | Recommended Element |
|----------|-------------------|
| Simple box/cylinder | C3D8R |
| Complex CAD geometry | C3D10 |
| Thin features | C3D8R (if possible), C3D10M |
| Mixed hex-tet | C3D8R + C3D10 + C3D6 |

#### Thermal Elements (Heat Transfer)

| Element | Description | Use Case |
|---------|-------------|----------|
| DC3D8 | 8-node brick, diffusive | **Default for 3D heat transfer** |
| DC3D8R | 8-node brick, reduced | Reduced integration |
| DC3D20 | 20-node brick | Higher accuracy |
| DC3D20R | 20-node brick, reduced | High accuracy, efficient |
| DC3D10 | 10-node tetrahedron | For complex geometry |
| DC3D10M | 10-node tetrahedron, modified | Better than DC3D10 |
| DC3D4 | 4-node tetrahedron | Linear, coarse mesh |

#### Coupled Thermal-Structural Elements

| Element | Description | Use Case |
|---------|-------------|----------|
| C3D8RT | 8-node brick, thermal, reduced | **Default for 3D coupled** |
| C3D8T | 8-node brick, thermal, full | Higher accuracy |
| C3D8HT | 8-node brick, hybrid, thermal | For incompressible |
| C3D20RT | 20-node brick, thermal, reduced | High accuracy |
| C3D20T | 20-node brick, thermal, full | Highest accuracy |
| C3D10MT | 10-node tet, modified thermal | For complex geometry |
| C3D10T | 10-node tet, thermal | Standard tet |

#### Geotechnical (Soil) Elements

| Element | Description | Use Case |
|---------|-------------|----------|
| C3D8P | 8-node brick, pore pressure | **Default for 3D consolidation** |
| C3D8RP | 8-node brick, reduced, pore | Reduced integration |
| C3D20P | 20-node brick, pore pressure | Higher accuracy |
| C3D20RP | 20-node brick, reduced, pore | High accuracy |
| C3D10P | 10-node tetrahedron, pore | For complex geometry |
| C3D10MP | 10-node tet, modified, pore | Better hourglass |

#### Electromagnetic Elements

| Element | Description | Use Case |
|---------|-------------|----------|
| EC3D8R | 8-node brick, electromagnetic | **Default for 3D EM** |
| EC3D8E | 8-node brick, edge-based | For high frequency |
| EC3D20R | 20-node brick, EM | Higher accuracy |
| EC3D10E | 10-node tet, edge-based | For complex geometry |

## Quick Checklist

- [ ] Import ElemType from mesh module!
- [ ] Use part.cells or sets of cells
- [ ] elemTypes must be tuple with comma
- [ ] Element prefix: C = Structural, DC = Thermal, EC = Electromagnetic
- [ ] Element suffix: P = Pore pressure, T = Thermal coupled
- [ ] Save CAE file

## Output

Sets element types for solid.
