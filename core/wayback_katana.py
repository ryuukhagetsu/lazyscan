"""
Wayback URLs and Katana crawler module
"""

from pathlib import Path
from .utils import run_command, log_info, log_success, log_error, file_exists_and_not_empty


def run_wayback_urls(input_file, output_dir, target):
    """
    Run waybackurls to get historical URLs
    
    Args:
        input_file (Path): Input file containing alive hosts
        output_dir (Path): Output directory
        target (str): Target name for filename
    
    Returns:
        Path: Path to wayback URLs file or None if failed
    """
    if not input_file or not input_file.exists():
        log_error("Input file for waybackurls not found")
        return None
    
    log_info("Running waybackurls to get historical URLs")
    
    # Output file path
    wayback_file = output_dir / f"wayback_{target}.txt"
    
    # Waybackurls command
    command = f"cat {input_file} | waybackurls > {wayback_file}"
    
    # Run waybackurls
    result = run_command(command)
    
    if result and result.returncode == 0:
        if file_exists_and_not_empty(wayback_file):
            with open(wayback_file, 'r') as f:
                url_count = len([line for line in f if line.strip()])
            
            log_success(f"Found {url_count} URLs from Wayback Machine")
            return wayback_file
        else:
            log_info("No URLs found from Wayback Machine")
            # Create empty file to maintain consistency
            wayback_file.touch()
            return wayback_file
    else:
        log_error("Waybackurls failed")
        if result and result.stderr:
            log_error(f"Error: {result.stderr}")
        return None


def run_katana_crawler(input_file, output_dir, target):
    """
    Run Katana to crawl and discover URLs
    
    Args:
        input_file (Path): Input file containing alive hosts
        output_dir (Path): Output directory
        target (str): Target name for filename
    
    Returns:
        Path: Path to Katana URLs file or None if failed
    """
    if not input_file or not input_file.exists():
        log_error("Input file for Katana not found")
        return None
    
    log_info("Running Katana crawler to discover URLs")
    
    # Output file path
    katana_file = output_dir / f"katana_{target}.txt"
    
    # Katana command
    command = f"katana -list {input_file} -silent -o {katana_file}"
    
    # Run Katana
    result = run_command(command)
    
    if result and result.returncode == 0:
        if file_exists_and_not_empty(katana_file):
            with open(katana_file, 'r') as f:
                url_count = len([line for line in f if line.strip()])
            
            log_success(f"Found {url_count} URLs from Katana crawler")
            return katana_file
        else:
            log_info("No URLs found from Katana crawler")
            # Create empty file to maintain consistency
            katana_file.touch()
            return katana_file
    else:
        log_error("Katana crawler failed")
        if result and result.stderr:
            log_error(f"Error: {result.stderr}")
        return None


def combine_urls(wayback_file, katana_file, output_dir, target):
    """
    Combine URLs from Wayback and Katana, remove duplicates
    
    Args:
        wayback_file (Path): Path to wayback URLs file
        katana_file (Path): Path to Katana URLs file
        output_dir (Path): Output directory
        target (str): Target name for filename
    
    Returns:
        Path: Path to combined URLs file
    """
    log_info("Combining and deduplicating URLs")
    
    all_urls = set()
    
    # Read wayback URLs
    if wayback_file and wayback_file.exists():
        try:
            with open(wayback_file, 'r') as f:
                wayback_urls = [line.strip() for line in f if line.strip()]
                all_urls.update(wayback_urls)
                log_info(f"Added {len(wayback_urls)} URLs from Wayback Machine")
        except Exception as e:
            log_error(f"Error reading wayback file: {e}")
    
    # Read Katana URLs
    if katana_file and katana_file.exists():
        try:
            with open(katana_file, 'r') as f:
                katana_urls = [line.strip() for line in f if line.strip()]
                all_urls.update(katana_urls)
                log_info(f"Added {len(katana_urls)} URLs from Katana")
        except Exception as e:
            log_error(f"Error reading katana file: {e}")
    
    # Write combined URLs
    combined_file = output_dir / f"all_urls_{target}.txt"
    
    try:
        with open(combined_file, 'w') as f:
            for url in sorted(all_urls):
                f.write(f"{url}\n")
        
        log_success(f"Combined {len(all_urls)} unique URLs")
        return combined_file
    
    except Exception as e:
        log_error(f"Error writing combined URLs: {e}")
        return None


def run_wayback_katana(input_file, output_dir, target):
    """
    Run both Wayback and Katana, then combine results
    
    Args:
        input_file (Path): Input file containing alive hosts
        output_dir (Path): Output directory
        target (str): Target name for filename
    
    Returns:
        Path: Path to combined URLs file
    """
    log_info("Starting URL discovery with Wayback and Katana")
    
    # Run waybackurls
    wayback_file = run_wayback_urls(input_file, output_dir, target)
    
    # Run Katana
    katana_file = run_katana_crawler(input_file, output_dir, target)
    
    # Combine results
    combined_file = combine_urls(wayback_file, katana_file, output_dir, target)
    
    return combined_file


def get_urls_list(urls_file):
    """
    Read URLs from file and return as list
    
    Args:
        urls_file (Path): Path to URLs file
    
    Returns:
        list: List of URLs
    """
    if not urls_file or not urls_file.exists():
        return []
    
    try:
        with open(urls_file, 'r') as f:
            urls = [line.strip() for line in f if line.strip()]
        return urls
    except Exception as e:
        log_error(f"Error reading URLs file: {e}")
        return []