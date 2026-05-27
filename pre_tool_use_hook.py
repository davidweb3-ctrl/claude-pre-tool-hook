#!/usr/bin/env python3
"""
Claude Code Pre-Tool-Use Hook
Blocks destructive bash commands before execution
"""

import json
import sys
import re
from datetime import datetime
from pathlib import Path

# Dangerous command patterns
DANGEROUS_PATTERNS = [
    (r'rm\s+-rf\s+/', 'Recursive force delete'),
    (r'rm\s+-rf\s+~', 'Recursive force delete home directory'),
    (r'DROP\s+TABLE', 'SQL DROP TABLE command'),
    (r'TRUNCATE\s+TABLE', 'SQL TRUNCATE command'),
    (r'git\s+push\s+--force', 'Force git push'),
    (r'git\s+push\s+-f', 'Force git push'),
    (r'DELETE\s+FROM\s+\w+\s*$', 'DELETE without WHERE clause'),
    (r'DELETE\s+FROM\s+\w+\s*;?\s*$', 'DELETE without WHERE clause'),
    (r'mv\s+.*\s+/dev/null', 'Move to /dev/null'),
    (r'>\s*/', 'Truncate root filesystem'),
    (r':\(\)\s*\{\s*:\|:&\s*\};\s*:', 'Fork bomb'),
]

BLOCKED_LOG = Path.home() / '.claude' / 'hooks' / 'blocked.log'

def log_blocked(command: str, reason: str, project_path: str):
    """Log blocked command to file"""
    BLOCKED_LOG.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().isoformat()
    with open(BLOCKED_LOG, 'a') as f:
        f.write(f"[{timestamp}] BLOCKED: {reason}\n")
        f.write(f"  Command: {command}\n")
        f.write(f"  Project: {project_path}\n")
        f.write("-" * 60 + "\n")

def check_command(tool_input: dict) -> tuple[bool, str]:
    """Check if command is dangerous"""
    command = tool_input.get('command', '')
    
    for pattern, reason in DANGEROUS_PATTERNS:
        if re.search(pattern, command, re.IGNORECASE):
            return True, reason
    
    return False, ""

def main():
    """Main hook entry point"""
    # Read tool use data from stdin
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        # Not JSON, allow through
        print(json.dumps({"allow": True}))
        return
    
    tool_name = data.get('tool', '')
    tool_input = data.get('input', {})
    
    # Only check bash commands
    if tool_name != 'bash':
        print(json.dumps({"allow": True}))
        return
    
    is_dangerous, reason = check_command(tool_input)
    
    if is_dangerous:
        command = tool_input.get('command', '')
        project_path = tool_input.get('cwd', str(Path.cwd()))
        
        log_blocked(command, reason, project_path)
        
        print(json.dumps({
            "allow": False,
            "message": f"🛡️ BLOCKED: {reason}\n\n"
                      f"The following command was blocked for safety:\n"
                      f"  $ {command}\n\n"
                      f"This command could cause data loss or system damage.\n"
                      f"If you're sure you want to run this, use the --force flag\n"
                      f"or modify the command to be less destructive.\n\n"
                      f"Blocked attempts are logged to: {BLOCKED_LOG}"
        }))
    else:
        print(json.dumps({"allow": True}))

if __name__ == '__main__':
    main()
