import os
import sys
import importlib

def check_import(module_name):
    """Check if a module can be imported"""
    try:
        module = importlib.import_module(module_name)
        return True, module
    except ImportError as e:
        return False, str(e)

if __name__ == "__main__":
    # Set up path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    backend_dir = current_dir  # This script should be in the backend directory
    project_root = os.path.dirname(backend_dir)
    
    sys.path.insert(0, backend_dir)
    sys.path.insert(0, project_root)
    
    print(f"Current directory: {current_dir}")
    print(f"Backend directory: {backend_dir}")
    print(f"Project root: {project_root}")
    print(f"Python path: {sys.path}")
    
    # Modules to check
    modules_to_check = [
        "database.chroma_client",
        "services.SimilaritySearch",
        "utils.intent",
        "utils.llm_functions",
        "services.individual_details",
        "services.linked_inc",
        "utils.csv_processor",
        "config"
    ]
    
    # Check each module
    for module in modules_to_check:
        success, result = check_import(module)
        if success:
            print(f"✅ Successfully imported {module}")
        else:
            print(f"❌ Failed to import {module}: {result}")

    # Try absolute imports
    abs_modules = ["backend." + module for module in modules_to_check]
    print("\nTrying with 'backend.' prefix:")
    for module in abs_modules:
        success, result = check_import(module)
        if success:
            print(f"✅ Successfully imported {module}")
        else:
            print(f"❌ Failed to import {module}: {result}")
