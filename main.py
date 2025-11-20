from code_processor import CodeProcessor
from config import ENHANCED_DIR, BACKUP_DIR
from pathlib import Path
import sys
import os
from colorama import init, Fore

init()  # Initialize colorama

def display_diff(original, enhanced):
    """Display a simple diff between original and enhanced code"""
    original_lines = original.split('\n')
    enhanced_lines = enhanced.split('\n')
    
    print("\n" + Fore.YELLOW + "=== CODE ENHANCEMENT DIFF ===" + Fore.RESET)
    
    max_len = max(len(original_lines), len(enhanced_lines))
    for i in range(max_len):
        original_line = original_lines[i] if i < len(original_lines) else ""
        enhanced_line = enhanced_lines[i] if i < len(enhanced_lines) else ""
        
        if original_line != enhanced_line:
            print(Fore.RED + f"- {original_line}" + Fore.RESET)
            print(Fore.GREEN + f"+ {enhanced_line}" + Fore.RESET)
        else:
            print(f"  {original_line}")

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <python_file.py> [model_name]")
        print("Available models: mistral, phi2")
        return
    
    file_path = Path(sys.argv[1])
    model_name = sys.argv[2] if len(sys.argv) > 2 else "mistral"
    
    if not file_path.exists():
        print(f"Error: File {file_path} not found")
        return
    
    processor = CodeProcessor(model_name)
    
    try:
        original_code, enhanced_code, enhanced_path = processor.process_file(file_path)
        
        # Show the enhanced code
        print(f"\nEnhanced code saved to: {enhanced_path}")
        display_diff(original_code, enhanced_code)
        
        # Ask user for confirmation to replace
        while True:
            response = input("\nReplace original file with enhanced version? (y/n/diff/quit): ").lower()
            
            if response == 'y':
                # Create backup first
                backup_path = processor.backup_file(file_path)
                print(f"Backup created at: {backup_path}")
                
                # Replace original
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(enhanced_code)
                print("Original file has been replaced with enhanced version.")
                break
                
            elif response == 'n':
                print("Original file left unchanged.")
                break
                
            elif response == 'diff':
                display_diff(original_code, enhanced_code)
                
            elif response in ('q', 'quit'):
                print("Operation cancelled.")
                break
                
            else:
                print("Please enter 'y', 'n', 'diff', or 'quit'")
                
    except Exception as e:
        print(f"Error processing file: {e}")

if __name__ == "__main__":
    main()