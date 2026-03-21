# Create Wire Part

Create 1D wire parts (beams, trusses).

## Key Operations

### 0. Import Required Modules
```python
import part
```

### 1. Create Wire from Points
```python
model = mdb.models['Model']

# Create sketch
sketch = model.ConstrainedSketch(name='Sketch-Wire', sheetSize=20.0)

# Draw lines for wire
sketch.Line(point1=(0, 0), point2=(10, 0))
sketch.Line(point1=(10, 0), point2=(10, 5))

# Create wire part
part = model.Part(name='WirePart', dimensionality=THREE_D, type=DEFORMABLE_BODY)
part.BaseWire(sketch=sketch)
```

### 2. Create Wire from Arc
```python
sketch = model.ConstrainedSketch(name='Sketch-Arc', sheetSize=20.0)
sketch.ArcByCenterEnds(center=(0, 0), point1=(5, 0), point2=(0, 5), direction=CLOCKWISE)

part = model.Part(name='ArcWire', dimensionality=THREE_D, type=DEFORMABLE_BODY)
part.BaseWire(sketch=sketch)
```

## Quick Checklist

- [ ] Use BaseWire method
- [ ] Save CAE file

## Output

Creates 1D wire part geometry.
