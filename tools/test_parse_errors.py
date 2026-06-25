#!/usr/bin/env python3
"""Test script for parse error reporting."""
import json
import tempfile
import sys
sys.path.insert(0, "tools")

from log_aggregator import ParseErrorReporter, _sanitize_error_message, _parse_json_line

def test_sanitize():
    """Test error message sanitization."""
    msg = "password=secret123 at /home/john/file.py line 42"
    sanitized = _sanitize_error_message(msg)
    assert "secret123" not in sanitized
    assert "/home/john/" not in sanitized
    assert "[REDACTED]" in sanitized
    assert "[USER]" in sanitized
    print("✓ Sanitize test passed")

def test_json_parse_with_error():
    """Test JSON parsing with error reporting."""
    reporter = ParseErrorReporter()
    
    # Valid JSON
    result = _parse_json_line('{"key": "value"}', "test.log", 1, reporter)
    assert result == {"key": "value"}
    assert len(reporter.errors) == 0
    
    # Invalid JSON
    result = _parse_json_line("not json", "test.log", 2, reporter)
    assert result is None
    assert len(reporter.errors) == 1
    assert reporter.errors[0].file_path == "test.log"
    assert reporter.errors[0].line_number == 2
    print("✓ JSON parse test passed")

def test_report_generation():
    """Test report file generation."""
    reporter = ParseErrorReporter()
    reporter.record("file1.log", 10, "json", ValueError("test error"))
    reporter.record("file1.log", 20, "json", ValueError("another error"))
    reporter.record("file2.log", 5, "plaintext", ValueError("format error"))
    
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        path = f.name
    
    report = reporter.write_report(path)
    assert report["total_errors"] == 3
    assert report["errors_by_file"]["file1.log"] == 2
    assert report["errors_by_file"]["file2.log"] == 1
    
    # Verify file contents
    with open(path) as f:
        loaded = json.load(f)
    assert loaded["total_errors"] == 3
    print("✓ Report generation test passed")

if __name__ == "__main__":
    test_sanitize()
    test_json_parse_with_error()
    test_report_generation()
    print("\nAll tests passed!")
