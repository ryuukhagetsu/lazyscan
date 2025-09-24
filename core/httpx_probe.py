"""
HTTPX probe module for checking alive hosts
"""

from pathlib import Path
from .utils import run_command, log_info, log_success, log_error, file_exists_and_not_empty


def run_httpx_probe(input_file, output_dir):
    """
    Run httpx to probe for alive hosts
    
    Args:
        input_file (Path): Input file containing domains/subdomains
        output_dir (Path): Output directory
    
    Returns:
        Path: Path to probe results file or None if failed
    """
    if not input_file or not input_file.exists():
        log_error("Input file for httpx probe not found")
        return None
    
    log_info(f"Running httpx probe on {input_file.name}")
    
    # Output file path
    probe_file = output_dir / f"probe_{input_file.stem}.txt"
    
    # HTTPX command
    command = f"cat {input_file} | httpx -silent -o {probe_file}"
    
    # Run httpx
    result = run_command(command)
    
    if result and result.returncode == 0:
        if file_exists_and_not_empty(probe_file):
            # Count alive hosts
            with open(probe_file, 'r') as f:
                alive_count = len([line for line in f if line.strip()])
            
            log_success(f"Found {alive_count} alive hosts")
            return probe_file
        else:
            log_error("No alive hosts found")
            return None
    else:
        log_error("HTTPX probe failed")
        if result and result.stderr:
            log_error(f"Error: {result.stderr}")
        return None


def probe_urls_list(urls_list, output_dir, filename_prefix):
    """
    Probe a list of URLs and return alive ones
    
    Args:
        urls_list (list): List of URLs to probe
        output_dir (Path): Output directory
        filename_prefix (str): Prefix for output filename
    
    Returns:
        Path: Path to alive URLs file or None if failed
    """
    if not urls_list:
        log_error("No URLs to probe")
        return None
    
    log_info(f"Probing {len(urls_list)} URLs")
    
    # Create temporary input file
    temp_input = output_dir / f"temp_{filename_prefix}.txt"
    alive_file = output_dir / f"alive_{filename_prefix}.txt"
    
    try:
        # Write URLs to temporary file
        with open(temp_input, 'w') as f:
            for url in urls_list:
                f.write(f"{url}\n")
        
        # Run httpx probe
        command = f"cat {temp_input} | httpx -silent -o {alive_file}"
        result = run_command(command)
        
        # Clean up temporary file
        temp_input.unlink(missing_ok=True)
        
        if result and result.returncode == 0:
            if file_exists_and_not_empty(alive_file):
                with open(alive_file, 'r') as f:
                    alive_count = len([line for line in f if line.strip()])
                
                log_success(f"Found {alive_count} alive URLs")
                return alive_file
            else:
                log_error("No alive URLs found")
                return None
        else:
            log_error("URL probing failed")
            return None
    
    except Exception as e:
        log_error(f"Error during URL probing: {e}")
        # Clean up temporary file
        temp_input.unlink(missing_ok=True)
        return None


def get_alive_hosts(probe_file):
    """
    Read alive hosts from probe file
    
    Args:
        probe_file (Path): Path to probe results file
    
    Returns:
        list: List of alive hosts
    """
    if not probe_file or not probe_file.exists():
        return []
    
    try:
        with open(probe_file, 'r') as f:
            hosts = [line.strip() for line in f if line.strip()]
        return hosts
    except Exception as e:
        log_error(f"Error reading probe file: {e}")
        return []