"""Code parser for detecting and parsing code from screen."""

import logging
import re
from typing import Optional, List, Dict

logger = logging.getLogger(__name__)


class CodeParser:
    """Parses code from screen text."""
    
    def __init__(self):
        self.language_patterns = {
            'python': [
                r'def\s+\w+\s*\([^)]*\):',
                r'class\s+\w+.*?:',
                r'import\s+\w+',
                r'from\s+\w+\s+import',
            ],
            'javascript': [
                r'function\s+\w+\s*\(',
                r'const\s+\w+\s*=',
                r'let\s+\w+\s*=',
                r'var\s+\w+\s*=',
            ],
            'html': [
                r'<\w+.*?>',
                r'</\w+>',
            ],
        }
    
    def detect_language(self, text: str) -> Optional[str]:
        """
        Detect programming language from text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Language name or None
        """
        if not text:
            return None
        
        score = {}
        for language, patterns in self.language_patterns.items():
            matches = 0
            for pattern in patterns:
                matches += len(re.findall(pattern, text, re.MULTILINE))
            score[language] = matches
        
        if score:
            detected = max(score.items(), key=lambda x: x[1])
            return detected[0] if detected[1] > 0 else None
        
        return None
    
    def extract_code_blocks(self, text: str, language: Optional[str] = None) -> List[str]:
        """
        Extract code blocks from text.
        
        Args:
            text: Text to parse
            language: Optional language hint
            
        Returns:
            List of code block strings
        """
        blocks = []
        
        # Try to detect language if not provided
        if not language:
            language = self.detect_language(text)
        
        # Extract code-like blocks (lines with code patterns)
        lines = text.split('\n')
        current_block = []
        
        for line in lines:
            # Check if line looks like code
            if self._is_code_line(line, language):
                current_block.append(line)
            else:
                if current_block:
                    blocks.append('\n'.join(current_block))
                    current_block = []
        
        if current_block:
            blocks.append('\n'.join(current_block))
        
        return blocks
    
    def _is_code_line(self, line: str, language: Optional[str] = None) -> bool:
        """Check if a line looks like code."""
        line = line.strip()
        
        if not line or len(line) < 2:
            return False
        
        # Skip comments
        if line.startswith('#'):
            return False
        
        # Check for code indicators
        code_indicators = [
            r'\w+\s*=',  # Assignment
            r'\w+\s*\(',  # Function call
            r'\.\w+\s*\(',  # Method call
            r'^\s*(if|for|while|def|class|import|from)\s+',  # Keywords
            r'[{}[\](),]',  # Brackets/parentheses
        ]
        
        for pattern in code_indicators:
            if re.search(pattern, line):
                return True
        
        return False
    
    def parse_error_message(self, error_text: str) -> Dict[str, str]:
        """
        Parse error message to extract structured information.
        
        Args:
            error_text: Error message text
            
        Returns:
            Dictionary with error details
        """
        error_info = {
            'type': None,
            'message': error_text,
            'file': None,
            'line': None,
        }
        
        # Extract error type
        error_type_patterns = [
            r'(\w+Error):',
            r'(\w+Exception):',
            r'Error: (.*)',
        ]
        
        for pattern in error_type_patterns:
            match = re.search(pattern, error_text)
            if match:
                error_info['type'] = match.group(1) if match.lastindex >= 1 else match.group(0)
                break
        
        # Extract file and line number
        file_line_pattern = r'File\s+"([^"]+)",\s+line\s+(\d+)'
        match = re.search(file_line_pattern, error_text)
        if match:
            error_info['file'] = match.group(1)
            error_info['line'] = int(match.group(2))
        
        return error_info

