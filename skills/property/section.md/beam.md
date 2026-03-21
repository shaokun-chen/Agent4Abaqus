# Beam Section

Create beam section for 1D elements.

## Key Operations

### 0. Import Required Modules
```python
import section
```

### 1. Rectangular Beam Section
```python
model = mdb.models['Model']

# Rectangular beam section
model.RectangularProfile(name='RectProfile', a=0.2, b=0.4)

model.BeamSection(
    name='BeamSection',
    profile='RectProfile',
    material='Steel',
    integration=SIMPSON,
    poissonRatio=0.3,
    temperature=GRADIENT,
    nodalThickness=((0.01, ), )
)
```

### 2. I-Beam Section
```python
model.IProfile(name='IProfile', l=0.2, h=0.4, b1=0.1, b2=0.2, t1=0.01, t2=0.02, t3=0.03)

model.BeamSection(
    name='IBeamSection',
    profile='IProfile',
    material='Steel',
    integration=SIMPSON
)
```

### 3. T-Beam Section
```python
model.TProfile(name='TProfile', b=0.1, h=0.4, l=0.2, tf=0.01, tw=0.008)

model.BeamSection(
    name='TBeamSection',
    profile='TProfile',
    material='Steel',
    integration=SIMPSON
)
```

### 4. Circular Beam Section
```python
model.CircularProfile(name='CircularProfile', r=0.1)

model.BeamSection(
    name='CircularBeamSection',
    profile='CircularProfile',
    material='Steel',
    integration=SIMPSON
)
```

### 5. Circular Pipe Section
```python
model.PipeProfile(name='CircularPipeProfile', r=0.1, t=0.01)

model.BeamSection(
    name='CircularPipeBeamSection',
    profile='CircularPipeProfile',
    material='Steel',
    integration=SIMPSON
)
```

###

## Quick Checklist

- [ ] Create profile first
- [ ] Material must exist first
- [ ] If set is needed, use 'edges' to select geometry
- [ ] Save CAE file

## Output

Creates beam section definition.
