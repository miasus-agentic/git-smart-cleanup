# Git Smart Cleanup 🧹

A powerful Python CLI tool to analyze and clean up local Git branches intelligently. Keep your repository tidy by identifying merged, stale, and abandoned branches with detailed statistics.

## Features

- 🔍 **Branch Analysis** - View all branches with commit dates, authors, and messages
- 📊 **Stale Branch Detection** - Find branches older than a specified number of days
- ✅ **Merged Branch Identification** - Highlight branches that have been merged
- 🎨 **Colorful CLI Output** - Easy-to-read color-coded information
- 🗑️ **Interactive Cleanup** - Safely delete multiple branches with confirmation
- ⚡ **Fast & Lightweight** - No external dependencies, pure Python

## Installation

```bash
# Clone the repository
git clone https://github.com/miasus-agentic/git-smart-cleanup.git
cd git-smart-cleanup

# Make the script executable
chmod +x git-cleanup.py

# Optional: Create a symlink for easy access
sudo ln -s $(pwd)/git-cleanup.py /usr/local/bin/git-cleanup
```

## Usage

### Analyze All Branches

View detailed information about all local branches:

```bash
python git-cleanup.py --analyze
```

**Output:**
```
=== Git Smart Cleanup ===
Current branch: main

feature-auth (ACTIVE)
  Last commit: 5 days ago (2026-05-31)
  Author: John Doe
  Message: Add authentication middleware...

bugfix-typo (MERGED)
  Last commit: 15 days ago (2026-05-21)
  Author: Jane Smith
  Message: Fix typo in header component...
```

### Find Stale Branches

Identify branches that haven't been updated in a while:

```bash
# Show branches older than 30 days
python git-cleanup.py --stale 30

# Show branches older than 90 days
python git-cleanup.py --stale 90
```

### Show Only Merged Branches

List branches that have been merged into the current branch:

```bash
python git-cleanup.py --merged
```

### Interactive Cleanup

Interactively delete branches older than a specified number of days:

```bash
python git-cleanup.py --cleanup 90
```

This will:
1. Show all branches older than 90 days
2. Ask for confirmation
3. Delete confirmed branches (force delete if not merged)

### Delete Specific Branch

Delete a single branch:

```bash
# Normal delete (fails if not merged)
python git-cleanup.py --delete feature-old

# Force delete
python git-cleanup.py --delete feature-old --force
```

## Command Reference

| Option | Short | Description |
|--------|-------|-------------|
| `--analyze` | `-a` | Analyze all branches with detailed info |
| `--stale DAYS` | `-s DAYS` | Show branches older than DAYS |
| `--merged` | `-m` | Show only merged branches |
| `--cleanup DAYS` | `-c DAYS` | Interactively delete branches older than DAYS |
| `--delete BRANCH` | `-d BRANCH` | Delete a specific branch |
| `--force` | `-f` | Force delete (use with --delete) |

## Examples

### Daily Workflow

Check for merged branches after a successful merge:

```bash
python git-cleanup.py --merged
```

### Weekly Cleanup

Find and clean up stale branches every week:

```bash
# Check what's stale
python git-cleanup.py --stale 30

# Clean up interactively
python git-cleanup.py --cleanup 30
```

### Monthly Audit

Review all branches monthly:

```bash
python git-cleanup.py --analyze
```

## Color Coding

- 🟢 **Green** - Merged branches or recently updated (< 30 days)
- 🟡 **Yellow** - Active branches or moderately old (30-90 days)
- 🔴 **Red** - Stale branches (> 90 days)

## Requirements

- Python 3.6+
- Git installed and accessible in PATH
- Must be run from within a Git repository

## How It Works

The tool uses native Git commands to:
1. List all local branches
2. Get commit metadata (date, author, message)
3. Determine merge status
4. Calculate branch age
5. Provide safe deletion with proper Git flags

## Safety Features

- Never deletes the current branch
- Shows detailed information before deletion
- Requires confirmation for bulk deletions
- Uses proper Git delete flags (soft/force)
- Color-codes branches by risk level

## Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests

## License

MIT License - feel free to use this tool in your projects!

## Author

Created for developers who want to keep their Git repositories clean and organized.

---

**Pro Tip:** Add an alias to your shell configuration for quick access:

```bash
# Add to ~/.bashrc or ~/.zshrc
alias gclean='python /path/to/git-cleanup.py'
```

Then use it anywhere:
```bash
gclean --analyze
gclean --cleanup 60
```
