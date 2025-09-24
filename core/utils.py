"""
Utility functions for LazyScan
"""

import subprocess
import os
from pathlib import Path
from colorama import Fore, Style


def run_command(command, cwd=None, capture_output=True):
    """
    Execute a shell command and return the result
    
    Args:
        command (str or list): Command to execute
        cwd (str): Working directory
        capture_output (bool): Whether to capture output
    
    Returns:
        subprocess.CompletedProcess: Result of the command
    """
    try:
        if isinstance(command, str):
            result = subprocess.run(
                command,
                shell=True,
                capture_output=capture_output,
                text=True,
                cwd=cwd
            )
        else:
            result = subprocess.run(
                command,
                capture_output=capture_output,
                text=True,
                cwd=cwd
            )
        return result
    except Exception as e:
        log_error(f"Command execution failed: {e}")
        return None


def create_output_dir(target):
    """
    Create output directory for target
    
    Args:
        target (str): Target domain name
    
    Returns:
        Path: Path to output directory
    """
    output_dir = Path("output") / target
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def read_file_lines(filepath):
    """
    Read lines from file and return as list
    
    Args:
        filepath (Path or str): Path to file
    
    Returns:
        list: List of lines from file
    """
    try:
        with open(filepath, 'r') as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        log_error(f"File not found: {filepath}")
        return []
    except Exception as e:
        log_error(f"Error reading file {filepath}: {e}")
        return []


def write_file_lines(filepath, lines):
    """
    Write lines to file
    
    Args:
        filepath (Path or str): Path to file
        lines (list): List of lines to write
    """
    try:
        with open(filepath, 'w') as f:
            for line in lines:
                f.write(f"{line}\n")
    except Exception as e:
        log_error(f"Error writing file {filepath}: {e}")


def append_file_lines(filepath, lines):
    """
    Append lines to file
    
    Args:
        filepath (Path or str): Path to file
        lines (list): List of lines to append
    """
    try:
        with open(filepath, 'a') as f:
            for line in lines:
                f.write(f"{line}\n")
    except Exception as e:
        log_error(f"Error appending to file {filepath}: {e}")


def file_exists_and_not_empty(filepath):
    """
    Check if file exists and is not empty
    
    Args:
        filepath (Path or str): Path to file
    
    Returns:
        bool: True if file exists and is not empty
    """
    try:
        return Path(filepath).exists() and Path(filepath).stat().st_size > 0
    except:
        return False


def log_info(message):
    """Log info message with color"""
    print(f"{Fore.BLUE}[INFO]{Style.RESET_ALL} {message}")


def log_success(message):
    """Log success message with color"""
    print(f"{Fore.GREEN}[SUCCESS]{Style.RESET_ALL} {message}")


def log_warning(message):
    """Log warning message with color"""
    print(f"{Fore.YELLOW}[WARNING]{Style.RESET_ALL} {message}")


def log_error(message):
    """Log error message with color"""
    print(f"{Fore.RED}[ERROR]{Style.RESET_ALL} {message}")


def check_tool_installed(tool_name):
    """
    Check if a tool is installed and available in PATH
    
    Args:
        tool_name (str): Name of the tool to check
    
    Returns:
        bool: True if tool is installed
    """
    try:
        result = subprocess.run(
            ["which", tool_name],
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except:
        return False


def validate_required_tools():
    """
    Validate that all required tools are installed
    
    Returns:
        bool: True if all tools are installed
    """
    required_tools = ["subfinder", "httpx", "waybackurls", "katana", "nuclei"]
    missing_tools = []
    
    for tool in required_tools:
        if not check_tool_installed(tool):
            missing_tools.append(tool)
    
    if missing_tools:
        log_error(f"Missing required tools: {', '.join(missing_tools)}")
        log_info("Please install the missing tools before running LazyScan")
        return False
    
    log_success("All required tools are installed")
    return True