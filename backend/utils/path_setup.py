import os
import sys

def setup_paths():
    """
    Set up the Python path to include the backend directory.
    This ensures consistent imports regardless of where the script is run from.
    """
    # Get the absolute path to the current file
    current_file = os.path.abspath(__file__)
    
    # Get the utils directory
    utils_dir = os.path.dirname(current_file)
    
    # Get the backend directory (parent of utils)
    backend_dir = os.path.dirname(utils_dir)
    
    # Get the project root directory (parent of backend)
    project_root = os.path.dirname(backend_dir)
    
    # Add directories to path if not already there
    if backend_dir not in sys.path:
        sys.path.insert(0, backend_dir)
        print(f"Added {backend_dir} to Python path")
    
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
        print(f"Added {project_root} to Python path")
    
    return backend_dir, project_root

if __name__ == "__main__":
    # Test the setup_paths function
    backend_dir, project_root = setup_paths()
    print(f"Backend directory: {backend_dir}")
    print(f"Project root: {project_root}")
    print(f"Python path: {sys.path}")
