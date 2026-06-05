#!/usr/bin/env python3
"""
Git Smart Cleanup - A tool to analyze and clean up local Git branches
"""

import subprocess
import sys
import argparse
from datetime import datetime, timedelta
from typing import List, Dict, Tuple

class Colors:
    """ANSI color codes for terminal output"""
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def run_git_command(cmd: List[str]) -> str:
    """Execute a git command and return output"""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"{Colors.RED}Error running git command: {e}{Colors.RESET}")
        return ""

def get_current_branch() -> str:
    """Get the current branch name"""
    return run_git_command(['git', 'rev-parse', '--abbrev-ref', 'HEAD'])

def get_all_branches() -> List[str]:
    """Get all local branches"""
    output = run_git_command(['git', 'branch'])
    branches = [line.strip().lstrip('* ') for line in output.split('\n') if line.strip()]
    return branches

def get_merged_branches() -> List[str]:
    """Get branches that have been merged into current branch"""
    output = run_git_command(['git', 'branch', '--merged'])
    current = get_current_branch()
    branches = [
        line.strip().lstrip('* ') 
        for line in output.split('\n') 
        if line.strip() and line.strip().lstrip('* ') != current
    ]
    return branches

def get_branch_last_commit_date(branch: str) -> datetime:
    """Get the date of the last commit on a branch"""
    timestamp = run_git_command([
        'git', 'log', '-1', '--format=%ct', branch
    ])
    if timestamp:
        return datetime.fromtimestamp(int(timestamp))
    return datetime.now()

def get_branch_info(branch: str) -> Dict:
    """Get detailed information about a branch"""
    last_commit_date = get_branch_last_commit_date(branch)
    last_commit_msg = run_git_command([
        'git', 'log', '-1', '--format=%s', branch
    ])
    author = run_git_command([
        'git', 'log', '-1', '--format=%an', branch
    ])
    
    days_old = (datetime.now() - last_commit_date).days
    
    return {
        'name': branch,
        'last_commit_date': last_commit_date,
        'last_commit_msg': last_commit_msg,
        'author': author,
        'days_old': days_old
    }

def format_branch_info(info: Dict, is_merged: bool = False) -> str:
    """Format branch information for display"""
    status_color = Colors.GREEN if is_merged else Colors.YELLOW
    age_color = Colors.RED if info['days_old'] > 90 else Colors.YELLOW if info['days_old'] > 30 else Colors.GREEN
    
    status = "MERGED" if is_merged else "ACTIVE"
    
    return (
        f"{status_color}{Colors.BOLD}{info['name']}{Colors.RESET} "
        f"({status_color}{status}{Colors.RESET})\n"
        f"  {Colors.CYAN}Last commit:{Colors.RESET} {age_color}{info['days_old']} days ago{Colors.RESET} "
        f"({info['last_commit_date'].strftime('%Y-%m-%d')})\n"
        f"  {Colors.CYAN}Author:{Colors.RESET} {info['author']}\n"
        f"  {Colors.CYAN}Message:{Colors.RESET} {info['last_commit_msg'][:60]}...\n"
    )

def delete_branch(branch: str, force: bool = False) -> bool:
    """Delete a branch"""
    flag = '-D' if force else '-d'
    try:
        subprocess.run(
            ['git', 'branch', flag, branch],
            capture_output=True,
            text=True,
            check=True
        )
        return True
    except subprocess.CalledProcessError:
        return False

def analyze_branches(days_threshold: int = 0, show_merged_only: bool = False):
    """Analyze all branches and display information"""
    current_branch = get_current_branch()
    all_branches = get_all_branches()
    merged_branches = get_merged_branches()
    
    print(f"\n{Colors.BOLD}{Colors.CYAN}=== Git Smart Cleanup ==={Colors.RESET}")
    print(f"{Colors.CYAN}Current branch:{Colors.RESET} {Colors.GREEN}{Colors.BOLD}{current_branch}{Colors.RESET}\n")
    
    stale_branches = []
    
    for branch in all_branches:
        if branch == current_branch:
            continue
        
        is_merged = branch in merged_branches
        
        if show_merged_only and not is_merged:
            continue
        
        info = get_branch_info(branch)
        
        if days_threshold and info['days_old'] >= days_threshold:
            stale_branches.append((branch, info, is_merged))
        elif not days_threshold:
            print(format_branch_info(info, is_merged))
    
    if days_threshold:
        if stale_branches:
            print(f"{Colors.BOLD}{Colors.RED}Stale branches (older than {days_threshold} days):{Colors.RESET}\n")
            for branch, info, is_merged in stale_branches:
                print(format_branch_info(info, is_merged))
        else:
            print(f"{Colors.GREEN}No stale branches found older than {days_threshold} days.{Colors.RESET}")
    
    return stale_branches

def interactive_cleanup(days_threshold: int):
    """Interactive mode to clean up branches"""
    stale_branches = analyze_branches(days_threshold=days_threshold)
    
    if not stale_branches:
        return
    
    print(f"\n{Colors.YELLOW}Do you want to delete these branches? (y/n): {Colors.RESET}", end='')
    response = input().strip().lower()
    
    if response == 'y':
        for branch, info, is_merged in stale_branches:
            force = not is_merged
            if delete_branch(branch, force=force):
                print(f"{Colors.GREEN}✓ Deleted: {branch}{Colors.RESET}")
            else:
                print(f"{Colors.RED}✗ Failed to delete: {branch}{Colors.RESET}")

def main():
    parser = argparse.ArgumentParser(
        description='Git Smart Cleanup - Analyze and clean up local Git branches',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  git-cleanup.py --analyze              # Show all branches with details
  git-cleanup.py --stale 30             # Show branches older than 30 days
  git-cleanup.py --merged               # Show only merged branches
  git-cleanup.py --cleanup 90           # Interactively delete branches older than 90 days
  git-cleanup.py --delete feature-123   # Delete a specific branch
        """
    )
    
    parser.add_argument(
        '--analyze', '-a',
        action='store_true',
        help='Analyze all branches'
    )
    
    parser.add_argument(
        '--stale', '-s',
        type=int,
        metavar='DAYS',
        help='Show branches older than specified days'
    )
    
    parser.add_argument(
        '--merged', '-m',
        action='store_true',
        help='Show only merged branches'
    )
    
    parser.add_argument(
        '--cleanup', '-c',
        type=int,
        metavar='DAYS',
        help='Interactively cleanup branches older than specified days'
    )
    
    parser.add_argument(
        '--delete', '-d',
        type=str,
        metavar='BRANCH',
        help='Delete a specific branch'
    )
    
    parser.add_argument(
        '--force', '-f',
        action='store_true',
        help='Force delete (use with --delete)'
    )
    
    args = parser.parse_args()
    
    # Check if we're in a git repository
    try:
        subprocess.run(
            ['git', 'rev-parse', '--git-dir'],
            capture_output=True,
            check=True
        )
    except subprocess.CalledProcessError:
        print(f"{Colors.RED}Error: Not a git repository{Colors.RESET}")
        sys.exit(1)
    
    if args.analyze:
        analyze_branches()
    elif args.stale:
        analyze_branches(days_threshold=args.stale)
    elif args.merged:
        analyze_branches(show_merged_only=True)
    elif args.cleanup:
        interactive_cleanup(args.cleanup)
    elif args.delete:
        if delete_branch(args.delete, force=args.force):
            print(f"{Colors.GREEN}✓ Deleted: {args.delete}{Colors.RESET}")
        else:
            print(f"{Colors.RED}✗ Failed to delete: {args.delete}{Colors.RESET}")
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
