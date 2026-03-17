"""Job Template"""

from typing import Dict, Any
import os


def save_model(
    model_name: str = 'Model',
    working_dir: str = '.'
) -> str:
    """
    Save model to CAE file

    Args:
        model_name: Model name
        working_dir: Working directory

    Returns:
        ABAQUS Python code
    """
    cae_path = os.path.join(working_dir, model_name + '.cae')
    code = '''
# ============================================================================
# Save Model
# ============================================================================
print("Saving model...")

# Save CAE file
mdb.saveAs(pathName=r''' + "'" + cae_path + "'" + ''')

print("Model saved: " + ''' + "'" + r'{cae_path}' + "'" + ''')
'''.format(cae_path=cae_path)
    return code


def write_inp_file(
    model_name: str = 'Model',
    working_dir: str = '.'
) -> str:
    """
    Write INP file

    Args:
        model_name: Model name
        working_dir: Working directory

    Returns:
        ABAQUS Python code
    """
    inp_path = os.path.join(working_dir, model_name + '.inp')
    code = '''
# ============================================================================
# Write INP File
# ============================================================================
print("Writing INP file...")

# Write INP file
mdb.models['{model_name}'].writeInputFile(
    fileName=r''' + "'" + inp_path + "'" + ''',
    modelUnspecified=ON,
    userSubroutine=OFF
)

print("INP file written: " + ''' + "'" + r'{inp_path}' + "'" + ''')
'''.format(inp_path=inp_path, model_name=model_name)
    return code


def create_and_submit_job(
    model_name: str = 'Model',
    job_name: str = 'Job-1',
    working_dir: str = '.',
    num_cpus: int = 1,
    wait_for_completion: bool = True
) -> str:
    """
    Create and submit job

    Args:
        model_name: Model name
        job_name: Job name
        working_dir: Working directory
        num_cpus: Number of CPUs
        wait_for_completion: Wait for completion

    Returns:
        ABAQUS Python code
    """
    if wait_for_completion:
        wait_code = '''
# Wait for job completion
mdb.jobs['{job_name}'].waitForCompletion()
print("Job " + str({job_name}) + " completed")
'''.format(job_name=job_name)
    else:
        wait_code = '''
# Submit job (do not wait)
print("Job " + str({job_name}) + " submitted")
'''.format(job_name=job_name)

    code = '''
# ============================================================================
# Create and Submit Job
# ============================================================================
print("Creating job...")

# Create job
mdb.Job(
    name=''' + "'" + job_name + "'" + ''',
    model=''' + "'" + model_name + "'" + ''',
    description='',
    type=ANALYSIS,
    atTime=None,
    waitMinutes=0,
    waitHours=0,
    queue=None,
    memory=90,
    memoryUnits=PERCENTAGE,
    getMemoryFromAnalysis=True,
    explicitPrecision=SINGLE,
    nodalOutputPrecision=SINGLE,
    echoPrint=OFF,
    modelPrint=OFF,
    contactPrint=OFF,
    historyPrint=OFF,
    userSubroutine='',
    scratch='',
    resultsFormat=ODB,
    multiprocessingMode=DEFAULT,
    numCpus=''' + str(num_cpus) + ''',
    numGPUs=0
)

# Submit job
mdb.jobs[''' + "'" + job_name + "'" + '''].submit(consistencyChecking=OFF)
''' + wait_code
    return code


def create_complete_job_script(
    model_name: str = 'Model',
    job_name: str = 'Job-1',
    working_dir: str = '.',
    num_cpus: int = 1,
    wait_for_completion: bool = True
) -> str:
    """
    Create complete job script (save CAE, write INP, submit job)

    Args:
        model_name: Model name
        job_name: Job name
        working_dir: Working directory
        num_cpus: Number of CPUs
        wait_for_completion: Wait for completion

    Returns:
        ABAQUS Python code
    """
    code = save_model(model_name, working_dir)
    code += write_inp_file(model_name, working_dir)
    code += create_and_submit_job(model_name, job_name, working_dir, num_cpus, wait_for_completion)
    return code
