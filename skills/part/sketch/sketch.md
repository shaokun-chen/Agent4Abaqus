# Sketch Basics

Create 2D sketches for part geometry.

## Key Operations

### 1. Create Sketch
```python
model = mdb.models['Model']
sketch = model.ConstrainedSketch(name='Sketch-1', sheetSize=20.0)
```

### 2. Basic Geometry
```python
# Rectangle
sketch.rectangle(point1=(0, 0), point2=(10, 5))

# Circle by center and point
sketch.circle(center=(0, 0), radius=5)

# Circle by center and perimeter
sketch.CircleByCenterPerimeter(center=(0, 0), point1=(5, 0))

# Line
sketch.Line(point1=(0, 0), point2=(10, 0))

# Arc by center and ends
sketch.ArcByCenterEnds(center=(0, 0), point1=(5, 0), point2=(0, 5), direction=CLOCKWISE)

# Spline
sketch.Spline(points=((0, 0), (5, 5), (10, 0)))
```

### 3. Unset and Delete
```python
sketch.unsetPrimaryObject()
del sketch
```

## Quick Checklist

- [ ] Create sketch from Model
- [ ] Draw geometry before creating part
- [ ] Save CAE file

## Output

Creates 2D sketch geometry.
