import os
import sys
import shutil
import time
import datetime
import tempfile
import py_compile
import subprocess
import difflib

try:
    import ollama
except ImportError:
    print("Error: The 'ollama' library is not installed. Please run: pip install ollama")
    sys.exit(1)

# --- CORE ENGINE SCRIPT (IMMUTABLE) ---
# This script manages the evolutionary loop. It reads the 'skills.py' file,
# asks the LLM to mutate it, runs fitness tests, and saves the new version.
# THIS FILE DOES NOT MUTATE ITSELF. IT MUTATES 'skills.py'.

OLLAMA_MODEL = "llama3.2:latest"
SKILLS_FILE = "skills.py"
BACKUP_DIR = "backups"
AUDIT_DIR = "audits"
CHANGELOG_FILE = "evolution_log.md"
BACKLOG_FILE = "backlog.txt"

def read_skills():
    """Reads the current skills source code."""
    if not os.path.exists(SKILLS_FILE):
        # Create an initial empty skills file if it doesn't exist
        with open(SKILLS_FILE, 'w', encoding='utf-8') as f:
            f.write("# This file contains the mutable skills of the agent.\n")
    with open(SKILLS_FILE, 'r', encoding='utf-8') as f:
        return f.read()

def backup_skills():
    """Creates a backup of the skills script before mutating."""
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
        
    timestamp = int(time.time())
    backup_name = f"{SKILLS_FILE}.{timestamp}.bak"
    backup_path = os.path.join(BACKUP_DIR, backup_name)
    shutil.copy2(SKILLS_FILE, backup_path)
    print(f"[*] Backup saved to: {backup_path}")
    return backup_path

def get_next_instruction():
    """Determines the next objective: either from the backlog or general optimization."""
    if os.path.exists(BACKLOG_FILE):
        with open(BACKLOG_FILE, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # Find the first pending task
        for i, line in enumerate(lines):
            line = line.strip()
            if line and not line.startswith("[x]") and not line.startswith("~~"):
                # Return the task and its line index so we can mark it done later
                return line, i
                
    # If no backlog or all tasks done, default to optimization
    return "Refactor the code to be more concise and efficient without losing any functionality.", -1

def mark_task_done(task_index):
    """Marks a task as completed in the backlog file."""
    if task_index >= 0 and os.path.exists(BACKLOG_FILE):
        with open(BACKLOG_FILE, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        if task_index < len(lines):
            task = lines[task_index].strip()
            # If it had a checkbox, mark it. Otherwise, prepend [x].
            if task.startswith("[ ]"):
                lines[task_index] = task.replace("[ ]", "[x]", 1) + "\n"
            else:
                lines[task_index] = f"[x] {task}\n"
                
            with open(BACKLOG_FILE, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            print(f"[*] Marked task as done in backlog.")

def ask_llm_for_mutation(current_code, instruction):
    """Sends the code to Ollama and asks for a mutated version."""
    prompt = f"""You are a specialized Python code mutation engine.
Your task is to take the following Python script (skills.py) and apply the requested modification.
IMPORTANT RULES:
1. You MUST return the complete, fully functional, and runnable Python script.
2. DO NOT return partial snippets. Return the ENTIRE script including your modifications.
3. DO NOT wrap the output in markdown code blocks like ```python. Return ONLY raw valid Python text. 
4. DO NOT add any conversational text before or after the code.
5. The code must be self-contained in 'skills.py'. If you need imports, include them.
6. CRITICAL: ALL executable code that is not a function or class definition MUST be placed inside an `if __name__ == "__main__":` block. This prevents side effects from firing when the module is validated.

REQUESTED MODIFICATION / TASK: {instruction}

CURRENT SCRIPT CODE (skills.py):
{current_code}
"""
    print(f"[*] Asking Ollama ({OLLAMA_MODEL}) to mutate the code based on instruction...")
    print(f"    Instruction: '{instruction}'")
    try:
        response = ollama.chat(model=OLLAMA_MODEL, messages=[{'role': 'user', 'content': prompt}])
        mutated_code = response['message']['content'].strip()
        
        if mutated_code.startswith("```python"): mutated_code = mutated_code[9:]
        if mutated_code.startswith("```"): mutated_code = mutated_code[3:]
        if mutated_code.endswith("```"): mutated_code = mutated_code[:-3]
             
        return mutated_code.strip()
    except Exception as e:
        print(f"[!] Error connecting to Ollama: {e}")
        return None

def generate_changelog(old_code, new_code, instruction):
    """Asks the LLM to summarize the changes made."""
    prompt = f"""Analyze the differences between the old code and the new code.
Provide a concise, 1-2 sentence summary of what was changed and why it fulfills the instruction: "{instruction}".
Respond ONLY with the summary text, no conversational filler.
"""
    try:
        response = ollama.chat(model=OLLAMA_MODEL, messages=[{'role': 'user', 'content': prompt}])
        return response['message']['content'].strip()
    except Exception:
        return "Automatic mutation applied."

def generate_diff_file(old_code, new_code):
    """Generates a physical .diff and .html file recording the exact changes."""
    if not os.path.exists(AUDIT_DIR):
        os.makedirs(AUDIT_DIR)
        
    timestamp = int(time.time())
    diff_filename = f"mutation_{timestamp}.diff"
    html_filename = f"mutation_{timestamp}.html"
    diff_path = os.path.join(AUDIT_DIR, diff_filename)
    html_path = os.path.join(AUDIT_DIR, html_filename)
    
    old_lines = old_code.splitlines(keepends=True)
    new_lines = new_code.splitlines(keepends=True)
    
    # Generate text diff
    diff = difflib.unified_diff(
        old_lines, new_lines, 
        fromfile='skills.py (old)', 
        tofile='skills.py (new)', 
        n=3
    )
    with open(diff_path, 'w', encoding='utf-8') as f:
        f.writelines(diff)
        
    # Generate HTML diff
    html_diff = difflib.HtmlDiff(wrapcolumn=80).make_file(
        old_lines, new_lines, 
        fromdesc='skills.py (old)', 
        todesc='skills.py (new)',
        context=True,
        numlines=3
    )
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html_diff)
        
    print(f"[*] Text diff generated: {diff_path}")
    print(f"[*] HTML diff generated: {html_path}")
    return diff_path, html_path

def log_evolution(summary, diff_path=None, html_path=None):
    """Writes the summary and diff links to the changelog file."""
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(CHANGELOG_FILE, 'a', encoding='utf-8') as f:
        f.write(f"- **[{now}]**: {summary}\n")
        if diff_path:
            f.write(f"  - 📝 [View Raw Diff]({diff_path})\n")
        if html_path:
            f.write(f"  - 🌐 [View HTML Diff]({html_path})\n")
    print(f"[*] Changelog updated.")

def validate_mutation(new_code):
    """Runs rigorous fitness tests on the new code."""
    try:
        # 1. Syntax Check
        fd, temp_path = tempfile.mkstemp(suffix=".py", text=True)
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(new_code)
            
        try:
            py_compile.compile(temp_path, doraise=True)
            print("  [+] Syntax check passed.")
        except py_compile.PyCompileError as e:
            print(f"  [-] Syntax Error in mutated code:\n{e}")
            os.remove(temp_path)
            return False
            
        # 2. Execution Fitness Test (Sandbox Import run)
        # We test if the module can be safely imported without crashing.
        # This prevents top-level side effects from executing during validation
        # because the LLM is instructed to put execution code under __main__.
        print("  [*] Running import fitness test...")
        try:
            temp_dir = os.path.dirname(temp_path).replace("\\", "/")
            temp_module = os.path.basename(temp_path)[:-3]
            import_cmd = f"import sys; sys.path.insert(0, '{temp_dir}'); import {temp_module}"
            
            result = subprocess.run([sys.executable, "-c", import_cmd], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("  [+] Import execution test passed.")
                is_valid = True
            else:
                print(f"  [-] Import execution test failed (Return code {result.returncode}).")
                print(f"      Error output: {result.stderr.strip()}")
                is_valid = False
        except subprocess.TimeoutExpired:
            print("  [-] Import execution test failed: Script timed out (possible infinite loop).")
            is_valid = False
            
        # Clean up
        os.remove(temp_path)
        return is_valid
        
    except Exception as e:
        print(f"[!] Error during validation: {e}")
        return False

def write_mutation(new_code):
    """Overwrites the skills script with the new code."""
    try:
        with open(SKILLS_FILE, 'w', encoding='utf-8') as f:
            f.write(new_code)
        print(f"[*] Mutation successful! {SKILLS_FILE} has been updated.")
    except Exception as e:
        print(f"[!] Critical Error writing mutation: {e}")

def main():
    print(f"=== Core Engine (Sandbox Manager) ===")
    print("[*] Starting infinite evolutionary loop. Press Ctrl+C to stop.")
    
    cycle_count = 1
    while True:
        print(f"\n--- Evolution Cycle #{cycle_count} ---")
        try:
            # 1. Determine Instruction
            instruction, task_index = get_next_instruction()
            
            # 2. Read current state
            current_code = read_skills()
            
            # 3. Reason & Generate Mutation
            new_code = ask_llm_for_mutation(current_code, instruction)
            
            if new_code and new_code != current_code:
                print("[*] Validating mutated code...")
                if validate_mutation(new_code):
                    # Backup before overwriting
                    backup_skills()
                    
                    # Generate diff audits (Text + HTML)
                    diff_path, html_path = generate_diff_file(current_code, new_code)
                    
                    # Write new code
                    write_mutation(new_code)
                    
                    # Generate and save changelog with diff links
                    summary = generate_changelog(current_code, new_code, instruction)
                    log_evolution(summary, diff_path, html_path)
                    
                    # Mark task done if applicable
                    mark_task_done(task_index)
                    
                    print(f"[*] Evolution cycle #{cycle_count} complete.")
                else:
                    print("[!] Validation failed. Mutation aborted. Code remains unchanged.")
            else:
                print("[!] No mutation generated or mutation is identical to current code.")
                
        except KeyboardInterrupt:
            print("\n[*] Stopping evolutionary loop by user request.")
            break
        except Exception as e:
            print(f"[!] Unexpected error in evolutionary loop: {e}")
            
        print("[*] Sleeping for 60 seconds before next cycle...")
        time.sleep(60)
        cycle_count += 1

if __name__ == "__main__":
    main()
