#!/usr/bin/env python3
"""Tests for Terraform resource name validation."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from tools.terraform_import import validate_resource_name, validate_resource_names


class TestValidateResourceName(unittest.TestCase):
    def test_valid_name(self):
        """Valid name should pass."""
        is_valid, error = validate_resource_name("my_instance")
        self.assertTrue(is_valid)
        self.assertEqual(error, "")
    
    def test_valid_with_underscores(self):
        """Name with underscores should pass."""
        is_valid, error = validate_resource_name("my_aws_instance_2")
        self.assertTrue(is_valid)
    
    def test_hyphenated_name(self):
        """Hyphenated name should fail."""
        is_valid, error = validate_resource_name("my-instance")
        self.assertFalse(is_valid)
        self.assertIn("hyphens", error.lower())
    
    def test_name_starting_with_number(self):
        """Name starting with number should fail."""
        is_valid, error = validate_resource_name("1instance")
        self.assertFalse(is_valid)
        self.assertIn("must start", error.lower())
    
    def test_empty_name(self):
        """Empty name should fail."""
        is_valid, error = validate_resource_name("")
        self.assertFalse(is_valid)
        self.assertIn("empty", error.lower())
    
    def test_name_with_spaces(self):
        """Name with spaces should fail."""
        is_valid, error = validate_resource_name("my instance")
        self.assertFalse(is_valid)
    
    def test_underscore_only(self):
        """Single underscore should pass."""
        is_valid, error = validate_resource_name("_")
        self.assertTrue(is_valid)


class TestValidateResourceNames(unittest.TestCase):
    def test_all_valid(self):
        """All valid names should return empty errors."""
        resources = [("aws_instance", "web_server"), ("aws_lb", "main_lb")]
        errors = validate_resource_names(resources)
        self.assertEqual(errors, [])
    
    def test_mixed_valid_invalid(self):
        """Should return errors for invalid names only."""
        resources = [
            ("aws_instance", "web_server"),
            ("aws_instance", "web-server"),
            ("aws_lb", "main_lb"),
        ]
        errors = validate_resource_names(resources)
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0][0], "aws_instance")
        self.assertEqual(errors[0][1], "web-server")


if __name__ == "__main__":
    unittest.main()
