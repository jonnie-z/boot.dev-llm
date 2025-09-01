import os
import subprocess

from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    abs_working_dir = os.path.abspath(working_directory)
    target_file = os.path.abspath(os.path.join(working_directory, file_path))

    if not target_file.startswith(abs_working_dir):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(target_file):
        return f'Error: File "{file_path}" not found.'
    
    if not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'
    
    try:
        commands = ["python3", target_file]
        if args:
            commands.extend(args)
        
        result = subprocess.run(commands, capture_output=True, cwd=abs_working_dir, timeout=30, text=True)

        output = []

        if result.stdout:
            output.append(f"STDOUT:{result.stdout}")
        if result.stderr:
            output.append(f"STDERR:{result.stderr}")
        if result.returncode != 0:
            output.append(f"Process exited with code {result.returncode}")
            
        return "\n".join(output) if output else "No output produced."
        
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Uses Python installation to run the script in the specified file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path of the file to be executed, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="A list of the arguments to be used with the executed python file.",
                nullable=True,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="String to be passed as argument for the script to be run.",
                ),
            ),
        },
    ),
)