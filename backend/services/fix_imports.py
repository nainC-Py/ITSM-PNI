import os
import sys
import importlib.util
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def check_module_exists(module_name):
    """Check if a module exists without importing it"""
    try:
        spec = importlib.util.find_spec(module_name)
        if spec is not None:
            return True
        return False
    except (ImportError, AttributeError):
        return False

def setup_import_paths():
    """Set up the correct import paths based on the current environment"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    backend_dir = os.path.dirname(current_dir)  # backend dir
    project_root = os.path.dirname(backend_dir)  # project root
    
    # Add all possible paths
    paths_to_add = [
        current_dir,  # Current directory (services)
        backend_dir,  # Backend directory
        project_root  # Project root
    ]
    
    for path in paths_to_add:
        if path not in sys.path:
            sys.path.insert(0, path)
            logging.info(f"Added {path} to sys.path")
    
    return backend_dir, project_root

def find_module_path(module_name, possible_prefixes=None):
    """Find the correct import path for a module"""
    if possible_prefixes is None:
        possible_prefixes = ["", "backend."]
    
    for prefix in possible_prefixes:
        full_name = f"{prefix}{module_name}"
        if check_module_exists(full_name):
            return full_name
    
    return None

if __name__ == "__main__":
    # Set up import paths
    backend_dir, project_root = setup_import_paths()
    
    # Test modules with different prefixes
    modules_to_test = [
        "database.chroma_client",
        "services.SimilaritySearch",
        "utils.intent",
        "utils.llm_functions",
        "config",
        "services.individual_details"
    ]
    
    for module in modules_to_test:
        path = find_module_path(module)
        if path:
            logging.info(f"Found module: {path}")
        else:
            logging.error(f"Module not found: {module}")
