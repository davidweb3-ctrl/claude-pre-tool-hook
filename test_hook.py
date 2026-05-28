#!/usr/bin/env python3
"""Tests for pre_tool_use_hook"""

import json
import sys
from io import StringIO
from pre_tool_use_hook import check_command, log_blocked

def test_rm_rf_root():
    """Test blocking rm -rf /"""
    result, reason = check_command({"command": "rm -rf /"})
    assert result == True
    assert "Recursive force delete" in reason
    print("✅ Test passed: rm -rf / blocked")

def test_rm_rf_home():
    """Test blocking rm -rf ~"""
    result, reason = check_command({"command": "rm -rf ~"})
    assert result == True
    print("✅ Test passed: rm -rf ~ blocked")

def test_drop_table():
    """Test blocking DROP TABLE"""
    result, reason = check_command({"command": "DROP TABLE users"})
    assert result == True
    print("✅ Test passed: DROP TABLE blocked")

def test_git_push_force():
    """Test blocking git push --force"""
    result, reason = check_command({"command": "git push --force origin main"})
    assert result == True
    print("✅ Test passed: git push --force blocked")

def test_safe_command():
    """Test allowing safe commands"""
    result, reason = check_command({"command": "ls -la"})
    assert result == False
    print("✅ Test passed: safe command allowed")

def test_delete_without_where():
    """Test blocking DELETE without WHERE"""
    result, reason = check_command({"command": "DELETE FROM users"})
    assert result == True
    print("✅ Test passed: DELETE without WHERE blocked")

def run_all_tests():
    """Run all tests"""
    print("Running pre-tool-use hook tests...\n")
    test_rm_rf_root()
    test_rm_rf_home()
    test_drop_table()
    test_git_push_force()
    test_safe_command()
    test_delete_without_where()
    print("\n✅ All tests passed!")

if __name__ == '__main__':
    run_all_tests()
