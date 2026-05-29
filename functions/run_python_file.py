import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description=f"Execute content of the provided python file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to execute, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="list of arguments for the executable",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
    ),
)

def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if file_path[-3:] != ".py":
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file]

        if args:
            command.extend(args)

        response = subprocess.run(command, capture_output=True, text=True, timeout=30)

        output = []

        if response.returncode:
            output.append(f"Process exited with code {response.returncode}")

        if not response.stdout and not response.stderr:
            output.append("No output produced")
        else:
            if response.stdout:
                output.append(f"STDOUT: {response.stdout}")
            if response.stderr:
                output.append(f"STDERR: {response.stderr}")

        return "\n".join(output)

    except Exception as e:
        return f"Error: executing python file: {e}"

