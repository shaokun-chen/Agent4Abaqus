# Create Solid Part

Create 3D solid parts using extrusion, revolution, or sweep.

## Key Operations

### 0. Import Required Modules
```python
import part
```


### 1. Create Box/Rectangular Solid
```python
model = mdb.models['Model']

# Create sketch first
sketch = model.ConstrainedSketch(name='Sketch-Box', sheetSize=20.0)
sketch.rectangle(point1=(0, 0), point2=(10, 5))

# Extrude to create solid
part = model.Part(name='BoxPart', dimensionality=THREE_D, type=DEFORMABLE_BODY)
part.BaseSolidExtrude(sketch=sketch, depth=3.0)
```

### 2. Create Cylinder
```python
sketch = model.ConstrainedSketch(name='Sketch-Cyl', sheetSize=20.0)
sketch.circle(center=(0, 0), radius=5)

part = model.Part(name='CylinderPart', dimensionality=THREE_D, type=DEFORMABLE_BODY)
part.BaseSolidExtrude(sketch=sketch, depth=10.0)
```

### 3. Create Sphere
```python
sketch = model.ConstrainedSketch(name='Sketch-Sphere', sheetSize=20.0)
sketch.CircleByCenterPerimeter(center=(0, 0), point1=(5, 0))

part = model.Part(name='SpherePart', dimensionality=THREE_D, type=DEFORMABLE_BODY)
part.BaseRevolution(sketch=sketch, angle=360.0, flipRevDirection=OFF, sketchOrientation=RIGHT, axis=(0, 0, 0), axisDirection=(1, 0, 0))
```

### 4. Create L-shaped Section
```python
sketch = model.ConstrainedSketch(name='Sketch-L', sheetSize=20.0)
# Draw L-shape using lines
sketch.Line(point1=(0, 0), point2=(10, 0))
sketch.Line(point1=(10, 0), point2=(10, 2))
sketch.Line(point1=(10, 2), point2=(2, 2))
sketch.Line(point1=(2, 2), point2=(2, 5))
sketch.Line(point1=(2, 5), point2=(0, 5))
sketch.Line(point1=(0, 5), point2=(0, 0))

part = model.Part(name='LShape', dimensionality=THREE_D, type=DEFORMABLE_BODY)
part.BaseSolidExtrude(sketch=sketch, depth=2.0)
```

## Quick Checklist

- [ ] Create sketch from Model (not Part)
- [ ] Draw geometry before extrusion/revolution
- [ ] Use getByBoundingBox for geometry selection
- [ ] Save CAE file

## Output

Creates 3D solid part geometry.
