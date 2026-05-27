# Claude Code Pre-Tool-Use Hook

A security hook for Claude Code that blocks destructive bash commands before they are executed.

## Features

- ✅ Blocks dangerous patterns: `rm -rf`, `DROP TABLE`, `git push --force`, etc.
- ✅ Logs all blocked attempts to `~/.claude/hooks/blocked.log`
- ✅ Clear user feedback explaining why commands were blocked
- ✅ Does not interfere with normal bash commands
- ✅ Easy 2-command installation

## Installation

```bash
# 1. Clone/copy the hook to your Claude hooks directory
mkdir -p ~/.claude/hooks
cp pre_tool_use_hook.py ~/.claude/hooks/
chmod +x ~/.claude/hooks/pre_tool_use_hook.py

# 2. Configure Claude Code to use the hook
echo 'export CLAUDE_HOOK_PRE_TOOL_USE="~/.claude/hooks/pre_tool_use_hook.py"' >> ~/.bashrc
```

## Blocked Commands

The hook blocks these dangerous patterns:

- `rm -rf /` or `rm -rf ~` - Recursive force delete
- `DROP TABLE` - SQL table deletion
- `TRUNCATE TABLE` - SQL table truncation
- `git push --force` or `git push -f` - Force git push
- `DELETE FROM` without WHERE clause - SQL mass deletion
- `mv * /dev/null` - Move to null device
- `> /` - Truncate root filesystem
- Fork bombs

## Testing

```bash
# Test the hook
echo '{"tool": "bash", "input": {"command": "rm -rf /", "cwd": "/home/user"}}' | python3 pre_tool_use_hook.py
```

## License

MIT
