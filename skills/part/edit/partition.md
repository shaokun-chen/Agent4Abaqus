# Partition Part

Partition part geometry for mesh control or geometric features.

## Key Operations

### 1. Partition by Sketch
```python
part = mdb.models['Model'].parts['Part']

# Create partition sketch
sketch = model.ConstrainedSketch(name='PartitionSketch', sheetSize=20.0)
sketch.Line(point1=(0, 0), point2=(5, 0))

# Partition by sketch
part.PartitionFaceBySketch(
    faces=part.faces.getByBoundingBox(xMin=0, xMax=10, yMin=0, yMax=10),
    sketch=sketch
)
```

### 2. Partition by Datum Plane
```python
# Create datum plane first
part.DatumPlaneByPrincipalPlane(
    offset=5.0,
    principalPlane=XYPLANE
)

# Partition by datum
part.PartitionCellByDatumPlane(
    datum=part.datums[3],
    cells=part.cells.getByBoundingBox(xMin=0, xMax=10, yMin=0, yMax=10)
)
```

## Quick Checklist

- [ ] Use partition for better mesh quality
- [ ] Save CAE file

## Output

Partitions part geometry.
