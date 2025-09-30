#!/usr/bin/env python3
"""
Test runner script for Voice Analysis Tool tests.

This script provides an easy way to run tests with different configurations
and options.
"""

import sys
import subprocess
import argparse
from pathlib import Path

def main():
    """Run tests with specified options."""
    parser = argparse.ArgumentParser(description="Run Voice Analysis Tool tests")
    parser.add_argument(
        "--gui", 
        action="store_true", 
        help="Run only GUI tests"
    )
    parser.add_argument(
        "--audio", 
        action="store_true", 
        help="Run only audio tests"
    )
    parser.add_argument(
        "--slow", 
        action="store_true", 
        help="Include slow tests"
    )
    parser.add_argument(
        "--coverage", 
        action="store_true", 
        help="Run with coverage reporting"
    )
    parser.add_argument(
        "--verbose", "-v", 
        action="store_true", 
        help="Verbose output"
    )
    parser.add_argument(
        "--file", "-f", 
        help="Run specific test file"
    )
    parser.add_argument(
        "--function", "-k", 
        help="Run tests matching pattern"
    )
    
    args = parser.parse_args()
    
    # Build pytest command
    cmd = ["python", "-m", "pytest"]
    
    # Add markers
    markers = []
    if args.gui:
        markers.append("gui")
    if args.audio:
        markers.append("audio")
    if not args.slow:
        markers.append("not slow")
    
    if markers:
        cmd.extend(["-m", " and ".join(markers)])
    
    # Add coverage
    if args.coverage:
        cmd.extend(["--cov=.", "--cov-report=html", "--cov-report=term-missing"])
    
    # Add verbosity
    if args.verbose:
        cmd.append("-v")
    else:
        cmd.append("-q")
    
    # Add specific file or function
    if args.file:
        cmd.append(args.file)
    elif args.function:
        cmd.extend(["-k", args.function])
    else:
        cmd.append(".")
    
    # Add common options
    cmd.extend([
        "--maxfail=1",
        "--disable-warnings",
        "--tb=short"
    ])
    
    print(f"Running: {' '.join(cmd)}")
    print("-" * 50)
    
    # Run tests
    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode
    except KeyboardInterrupt:
        print("\nTests interrupted by user")
        return 1
    except Exception as e:
        print(f"Error running tests: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
