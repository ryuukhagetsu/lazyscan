"""
Subfinder module for subdomain enumeration
"""

from pathlib import Path
from .utils import run_command, log_info, log_success, log_error, file_exists_and_not_empty


def run_subfinder(domain, output_dir):
    """
    Run subfinder to enumerate subdomains
    
    Args:
        domain (str): Target domain
        output_dir (Path): Output directory
    
    Returns:
        Path: Path to subdomains file or None if failed
    """
    log_info(f"Running subfinder for domain: {domain}")
    
    # Output file path
    subs_file = output_dir / f"subs_{domain}.txt"
    
    # Subfinder command
    command = f"subfinder -d {domain} -all -silent -o {subs_file}"
    
    # Run subfinder
    result = run_command(command)
    
    if result and result.returncode == 0:
        if file_exists_and_not_empty(subs_file):
            # Count subdomains found
            with open(subs_file, 'r') as f:
                subdomain_count = len([line for line in f if line.strip()])
            
            log_success(f"Found {subdomain_count} subdomains for {domain}")
            return subs_file
        else:
            log_error(f"No subdomains found for {domain}")
            return None
    else:
        log_error(f"Subfinder failed for {domain}")
        if result and result.stderr:
            log_error(f"Error: {result.stderr}")
        return None


def get_subdomains_list(subs_file):
    """
    Read subdomains from file and return as list
    
    Args:
        subs_file (Path): Path to subdomains file
    
    Returns:
        list: List of subdomains
    """
    if not subs_file or not subs_file.exists():
        return []
    
    try:
        with open(subs_file, 'r') as f:
            subdomains = [line.strip() for line in f if line.strip()]
        return subdomains
    except Exception as e:
        log_error(f"Error reading subdomains file: {e}")
        return []