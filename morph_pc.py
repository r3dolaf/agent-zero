import os
import sys
import shutil
import time
import re
import datetime
import tempfile
import py_compile
import random

try:
    import ollama
except ImportError:
    print("Error: The 'ollama' library is not installed. Please run: pip install ollama")
    sys.exit(1)

# --- THE GENOMA SCRIPT ---
# This script is designed to read itself, propose an improvement via a local LLM,
# create a backup, and overwrite itself with the new code.
# BE CAREFUL: This is a self-modifying program.

OLLAMA_MODEL = "llama3.2:latest"
SCRIPT_NAME = os.path.basename(__file__)
BACKUP_DIR = "backups"

class AgentStats:
    def __init__(self):
        pass

    def get_current_datetime(self):
        now = datetime.datetime.now()
        current_datetime = now.strftime("%Y-%m-%d %H:%M:%S")
        return current_datetime

    def generate_random_number(self):
        return random.randint(1, 100)

def read_self(agent_stats):
    """Reads the current script's source code."""
    with open(__file__, 'r', encoding='utf-8') as f:
        return f.read()

def backup_self(agent_stats, version=None):
    """Creates a backup of the current script before mutating."""
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
        
    timestamp = int(time.time())
    backup_name = f"{SCRIPT_NAME}.{timestamp}.bak"
    if version:
         backup_name = f"{SCRIPT_NAME}.v{version}.bak"
         
    backup_path = os.path.join(BACKUP_DIR, backup_name)
    shutil.copy2(__file__, backup_path)
    print(f"[*] Backup saved to: {backup_path}")
    return backup_path

def ask_llm_for_mutation(agent_stats, current_code, instruction):
    """Sends the code to Ollama and asks for a mutated version."""
    
    prompt = f"""You are a specialized Python code mutation engine.
Your task is to take the following Python script and apply the requested modification.
IMPORTANT RULES:
1. You MUST return the complete, fully functional, and runnable Python script.
2. DO NOT return partial snippets. Return the ENTIRE script including your modifications.
3. DO NOT wrap the output in markdown code blocks like ```python. Return ONLY raw valid Python text. 
4. DO NOT add any conversational text before or after the code.

REQUESTED MODIFICATION: {instruction}

CURRENT SCRIPT CODE:
{current_code}
"""
    print(f"[*] Asking Ollama ({OLLAMA_MODEL}) to mutate the code...")
    try:
        response = ollama.chat(model=OLLAMA_MODEL, messages=[
            {
                'role': 'user',
                'content': prompt
            }
        ])
        
        mutated_code = response['message']['content'].strip()
        
        # Strip markdown if the LLM ignored rule #3
        if mutated_code.startswith("```python"):
            mutated_code = mutated_code[9:]
        if mutated_code.startswith("```"):
            mutated_code = mutated_code[3:]
        if mutated_code.endswith("```"):
             mutated_code = mutated_code[:-3]
             
        return mutated_code.strip()
        
    except Exception as e:
        print(f"[!] Error connecting to Ollama: {e}")
        return None

def validate_mutation(agent_stats, new_code):
    """Saves the new code to a temporary file and checks for syntax errors."""
    try:
        # Create a temporary file
        fd, temp_path = tempfile.mkstemp(suffix=".py", text=True)
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(new_code)
            
        # Try to compile it to check for syntax errors
        try:
            py_compile.compile(temp_path, doraise=True)
            print("[*] Syntax check passed.")
            is_valid = True
        except py_compile.PyCompileError as e:
            print(f"[!] Syntax Error in mutated code:\n{e}")
            is_valid = False
            
        # Clean up temp file
        os.remove(temp_path)
        return is_valid
        
    except Exception as e:
        print(f"[!] Error during validation: {e}")
        return False

def write_mutation(agent_stats, new_code):
    """Overwrites the current script with the new code."""
    try:
        with open(__file__, 'w', encoding='utf-8') as f:
            f.write(new_code)
        print(f"[*] Mutation successful! Script has been overwritten.")
    except Exception as e:
        print(f"[!] Critical Error writing mutation: {e}")

def main():
    print(f"=== Morphing Agent Core [{SCRIPT_NAME}] ===")
    
    # Check if the user passed an instruction as an argument
    if len(sys.argv) < 2:
        print("Usage: python morph_pc.py \"Instruction on how to improve the script\"")
        print("Example: python morph_pc.py \"Add a function that prints a random joke\"")
        sys.exit(0)
        
    instruction = sys.argv[1]
    
    # 1. Read self
    current_code = read_self(AgentStats())
    print(f"[*] Read {len(current_code)} characters of own source code.")
    
    # 2. Backup
    backup_path = backup_self(AgentStats())
    print(f"[*] Backup saved to: {backup_path}")
    
    # 3. Reason & Mutate
    new_code = ask_llm_for_mutation(AgentStats(), current_code, instruction)
    
    if new_code and new_code != current_code:
        print("[*] Validating mutated code...")
        if validate_mutation(AgentStats(), new_code):
            # 4. Write
            write_mutation(AgentStats(), new_code)
            print("[*] The program has evolved. Please run it again.")
            print(f"[*] The program started at: {AgentStats().get_current_datetime()}")
            print(f"[*] The program printed a random number: {AgentStats().generate_random_number()}")
        else:
            print("[!] Validation failed. The LLM generated invalid Python code. Mutation aborted.")
    else:
        print("[!] No mutation generated or mutation is identical to current code.")
        print(f"[*] The program started at: {AgentStats().get_current_datetime()}")

if __name__ == "__main__":
    main()