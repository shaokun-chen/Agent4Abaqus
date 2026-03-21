# Job Module

Create and submit ABAQUS analysis job.

## Key Operations

### 1. Create Job
```python
model_name = 'Model'
job_name = 'Job-1'

job = mdb.Job(
    name=job_name,
    model=model_name,
    description='Modal analysis job',
    type=ANALYSIS,
    memory=90,
    memoryUnits=PERCENTAGE,
    numCpus=4,
    numDomains=4,
    multiprocessingMode=DEFAULT
)
```

### 2. Save CAE and Write Input
```python
mdb.saveAs('ModelName')

job.writeInput(consistencyChecking=OFF)
```

### 3. Submit and Wait for Completion
```python
job.submit()
job.waitForCompletion()

print(f"Job {job_name} completed")
```

### 4. Monitor Job Status
```python
print(job.status)

while job.status not in ['COMPLETED', 'ABORTED', 'TERMINATED']:
    time.sleep(5)
    print(f"Job status: {job.status}")
```

### 5. Check Results
```python
if job.status == 'COMPLETED':
    print("Job completed successfully")
    odb = session.odbs['Job-1.odb']
else:
    print(f"Job failed with status: {job.status}")
```

## Detail
```python
(method) def Job(
    name: str,
    model: str,
    description: str = "",
    type: Literal[abaqusConstants.ANALYSIS, abaqusConstants.SYNTAXCHECK, abaqusConstants.RECOVER, abaqusConstants.RESTART] = ANALYSIS,
    queue: str | None = "",
    waitHours: int = 0,
    waitMinutes: int = 0,
    atTime: str | None = "",
    echoPrint: Boolean = OFF,
    contactPrint: Boolean = OFF,
    modelPrint: Boolean = OFF,
    historyPrint: Boolean = OFF,
    scratch: str = "",
    userSubroutine: str = "",
    numCpus: int = 1,
    memory: int = 90,
    memoryUnits: Literal[abaqusConstants.PERCENTAGE, abaqusConstants.MEGA_BYTES, abaqusConstants.GIGA_BYTES] = PERCENTAGE,
    explicitPrecision: Literal[abaqusConstants.SINGLE, abaqusConstants.FORCE_SINGLE, abaqusConstants.DOUBLE, abaqusConstants.DOUBLE_CONSTRAINT_ONLY, abaqusConstants.DOUBLE_PLUS_PACK] = SINGLE,
    nodalOutputPrecision: Literal[abaqusConstants.SINGLE, abaqusConstants.FULL] = SINGLE,
    numDomains: int = 1,
    activateLoadBalancing: Boolean = OFF,
    multiprocessingMode: Literal[abaqusConstants.DEFAULT, abaqusConstants.THREADS, abaqusConstants.MPI] = DEFAULT,
    licenseType: Literal[abaqusConstants.DEFAULT, abaqusConstants.TOKEN, abaqusConstants.CREDIT] = DEFAULT,
    ...
) -> ModelJob
```

## Quick Checklist

- [ ] Verify model is complete (parts, materials, steps, loads)
- [ ] Check job settings (memory, CPUs)
- [ ] Save CAE file before submit
- [ ] Wait for completion before checking results
- [ ] Save CAE file after job

## Output

Submits and monitors analysis job.
