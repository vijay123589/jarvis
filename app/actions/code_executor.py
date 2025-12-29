"""Code execution and validation."""

import logging
import subprocess
import tempfile
import os
from typing import Optional, Dict

logger = logging.getLogger(__name__)


class CodeExecutor:
    """Executes code and validates solutions."""
    
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp(prefix="jarvis_code_")
    
    def execute_python(self, code: str, timeout: int = 30) -> Dict[str, any]:
        """
        Execute Python code.
        
        Args:
            code: Python code to execute
            timeout: Execution timeout in seconds
            
        Returns:
            Dictionary with execution results
        """
        try:
            # Create temporary file
            temp_file = os.path.join(self.temp_dir, "temp_code.py")
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(code)
            
            # Execute
            result = subprocess.run(
                ["python", temp_file],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode
            }
        
        except subprocess.TimeoutExpired:
            logger.error("Code execution timed out")
            return {
                "success": False,
                "stdout": "",
                "stderr": "Execution timed out",
                "return_code": -1
            }
        except Exception as e:
            logger.error(f"Error executing Python code: {e}")
            return {
                "success": False,
                "stdout": "",
                "stderr": str(e),
                "return_code": -1
            }
    
    def execute_command(self, command: str, timeout: int = 30) -> Dict[str, any]:
        """
        Execute system command.
        
        Args:
            command: Command to execute
            timeout: Execution timeout in seconds
            
        Returns:
            Dictionary with execution results
        """
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode
            }
        
        except subprocess.TimeoutExpired:
            logger.error("Command execution timed out")
            return {
                "success": False,
                "stdout": "",
                "stderr": "Execution timed out",
                "return_code": -1
            }
        except Exception as e:
            logger.error(f"Error executing command: {e}")
            return {
                "success": False,
                "stdout": "",
                "stderr": str(e),
                "return_code": -1
            }
    
    def validate_solution(self, code: str, expected_output: str = None) -> bool:
        """
        Validate code solution (basic implementation).
        
        Args:
            code: Code to validate
            expected_output: Expected output (optional)
            
        Returns:
            True if validation passes
        """
        result = self.execute_python(code)
        
        if not result["success"]:
            return False
        
        if expected_output:
            return expected_output in result["stdout"]
        
        return True

