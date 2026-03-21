# Linear Perturbation Step

Create linear perturbation analysis steps in Abaqus (correct API usage).

## Key Operations

### 0. Import Required Modules
```python
from abaqus import *
from abaqusConstants import *
import step
````

### 1. Create Static Perturbation Step

```python
model = mdb.models['Model']

model.StaticStep(
    name='Step-Perturbation',
    previous='Step-1',
    perturbation=ON,
    description='Linear static perturbation step'
)
```

---

### 2. Create Frequency (Modal) Step

```python
model.FrequencyStep(
    name='Step-Freq',
    previous='Step-1',
    numEigen=10,
    eigensolver=LANCZOS,
    description='Eigenvalue extraction (modal analysis)'
)
```

---

### 3. Create Buckling Step

```python
model.BuckleStep(
    name='Step-Buckle',
    previous='Step-1',
    numEigen=5,
    eigensolver=LANCZOS,
    description='Linear buckling analysis'
)
```

---

### 4. (Optional) Modal Step (alias of Frequency)

```python
model.FrequencyStep(
    name='Step-Modal',
    previous='Step-1',
    numEigen=10,
    description='Modal analysis (same as FrequencyStep)'
)
```

---

## Important Notes

* Abaqus does NOT have `LinearPerturbationStep`
* Linear perturbation is implemented via:

  * `StaticStep(perturbation=ON)`
  * `FrequencyStep`
  * `BuckleStep`
* `previous` step MUST exist
* Perturbation steps typically follow a preload/static step

---

## Quick Checklist

* [ ] Use correct Step API (StaticStep / FrequencyStep / BuckleStep)
* [ ] Do NOT use LinearPerturbationStep (invalid)
* [ ] Ensure previous step exists (usually 'Step-1')
* [ ] Set perturbation=ON for static perturbation
* [ ] Save CAE file after step creation

---

## Output

Creates valid linear perturbation analysis steps compatible with Abaqus Python API.


