# Section Assignment

Assign sections to part geometry with orientation support.

## Key Operations

### 1. Assign to Cells (Solid)
```python
part = mdb.models['Model'].parts['Part']

# Create set for all cells
part.Set(
    cells=part.cells,
    name='AllCells'
)

# Assign section
part.SectionAssignment(
    region=part.sets['AllCells'],
    sectionName='SolidSection',
    offset=0.0,
    offsetType=MIDDLE_SURFACE,
    offsetField='',
    thicknessAssignment=FROM_SECTION
)
```

### 2. Assign to Faces (Shell)
```python
part.Set(faces=part.faces, name='AllFaces')

part.SectionAssignment(
    region=part.sets['AllFaces'],
    sectionName='ShellSection',
    offset=0.0,
    offsetType=MIDDLE_SURFACE,
    offsetField='',
    thicknessAssignment=FROM_SECTION
)
```

### 3. Assign to Wire (Beam)
```python
part.Set(edges=part.edges, name='AllEdges')

part.SectionAssignment(
    region=part.sets['AllEdges'],
    sectionName='BeamSection',
    offset=0.0,
    offsetType=MIDDLE_SURFACE,
    offsetField=''
)
```

## Quick Checklist

- [ ] Create Set first, then assign
- [ ] Critical: Confirm topo type(cells/faces/edges) before assignment
- [ ] Don't use SectionAssignment for CompositeLayup
- [ ] Use part.sets['Name'], NOT geometry directly
- [ ] Save CAE file

## Output

Assigns section to part geometry.
