import re
import shutil
import time
from pathlib import Path
from tqdm import tqdm
from typing import Tuple, Optional
from llm_handler import LLMHandler
from config import ENHANCED_DIR, BACKUP_DIR

class CodeProcessor:
    def __init__(self, model_name: str = "mistral"):
        self.llm = LLMHandler(model_name)
        self.max_retries = 3
        self.chunk_size = 1500  # Characters per chunk
        
    def _create_prompt(self, code: str, is_full_file: bool = False) -> str:
        """Create a prompt for the LLM to enhance the code."""
        scope_note = " (including global variables)" if is_full_file else ""
        return f"""You are an expert Python code refactoring assistant. Improve this Python code by:

1. Renaming ALL variables{scope_note} to be more descriptive
2. Adding clear, concise comments where helpful
3. Maintaining EXACT functionality
4. Keeping consistent style (PEP 8)
5. Preserving all imports and shebangs

Rules:
- Never change the code's behavior
- Keep all type hints if present
- Return ONLY the enhanced code in a Python block
- Maintain all whitespace and formatting

Original code:
```python
{code}
Enhanced code:

python
"""

    def _split_code(self, code: str) -> list[str]:
        """Split code into logical chunks while preserving structure."""
        # First try splitting by top-level functions/classes
        chunks = re.split(r'(?=\n(def|class)\s)', code)
        
        # If chunks are still too large, split by blocks
        if any(len(chunk) > self.chunk_size for chunk in chunks):
            chunks = re.split(r'(?=\n[ \t]*(if|for|while|with|def|class)\s)', code)
            
        # Combine small adjacent chunks
        merged = []
        current_chunk = ""
        for chunk in chunks:
            if len(current_chunk) + len(chunk) <= self.chunk_size:
                current_chunk += chunk
            else:
                if current_chunk:
                    merged.append(current_chunk)
                current_chunk = chunk
        if current_chunk:
            merged.append(current_chunk)
            
        return merged

    def _validate_enhancement(self, original: str, enhanced: str) -> bool:
        """Improved validation that checks code structure without bool iteration."""
        if not isinstance(enhanced, str) or not enhanced.strip():
            return False

        orig_lines = original.split('\n')
        enh_lines = enhanced.split('\n')
    
        # Check reasonable line count ratio
        if not (0.5 <= len(enh_lines)/max(1, len(orig_lines)) <= 2.0):
            return False
        
        # Check critical elements are preserved
        required_keywords = {'def', 'class', 'import', 'from', 'return'}
        original_keywords = {kw for kw in required_keywords if kw in original}
        enhanced_keywords = {kw for kw in required_keywords if kw in enhanced}
    
        return original_keywords.issubset(enhanced_keywords)

    def _process_chunk(self, chunk: str, is_full_file: bool = False) -> str:
        """Process a single code chunk with better error handling."""
        prompt = self._create_prompt(chunk, is_full_file)
    
        for attempt in range(1, self.max_retries + 1):
            try:
                enhanced = self.llm.generate(prompt)
                if not enhanced:
                    continue
                
                # Clean LLM output
                enhanced = re.sub(r'^```python\n?', '', enhanced, flags=re.IGNORECASE)
                enhanced = re.sub(r'\n?```$', '', enhanced)
            
                if self._validate_enhancement(chunk, enhanced):
                    return enhanced.strip()
                
            except Exception as e:
                print(f"Attempt {attempt} failed: {str(e)}")
                time.sleep(1)
            
        return chunk  # Fallback to original if all attempts fail

    def enhance_code(self, code: str) -> str:
        """Enhance the entire code file with consistency."""
        # First try processing the whole file for global consistency
        full_enhanced = self._process_chunk(code, is_full_file=True)
        
        if self._validate_enhancement(code, full_enhanced):
            return full_enhanced
            
        # Fallback to chunked processing if full-file fails
        chunks = self._split_code(code)
        enhanced_chunks = []
        
        for chunk in tqdm(chunks, desc="Processing code"):
            enhanced = self._process_chunk(chunk)
            enhanced_chunks.append(enhanced)
            time.sleep(0.5)  # Rate limiting
            
        return '\n'.join(enhanced_chunks)

    def process_file(self, file_path: Path) -> Tuple[str, str, Path]:
        """Process a Python file with enhanced error handling."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                original = f.read()
                
            print(f"\nProcessing {file_path.name}...")
            enhanced = self.enhance_code(original)
            
            # Save enhanced version
            enhanced_path = ENHANCED_DIR / file_path.name
            with open(enhanced_path, 'w', encoding='utf-8') as f:
                f.write(enhanced)
                
            return original, enhanced, enhanced_path
            
        except Exception as e:
            print(f"Error processing {file_path}: {str(e)}")
            raise

    def backup_file(self, file_path: Path) -> Path:
        """Create a timestamped backup of the file."""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        backup_path = BACKUP_DIR / f"{file_path.stem}_{timestamp}{file_path.suffix}"
        
        try:
            shutil.copy2(file_path, backup_path)
            return backup_path
        except Exception as e:
            print(f"Backup failed: {str(e)}")
            raise

    def verify_consistency(self, original: str, enhanced: str) -> bool:
        """Verify variable renaming consistency throughout the file."""
        # Extract all renamed identifiers
        original_vars = set(re.findall(r'\b([a-z_][a-z0-9_]*)\b', original, re.I))
        enhanced_vars = set(re.findall(r'\b([a-z_][a-z0-9_]*)\b', enhanced, re.I))
        
        # Check for new, more descriptive names
        return len(enhanced_vars - original_vars) > 0 and "temp" not in enhanced.lower()
