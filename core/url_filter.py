"""
URL filtering module to separate JS and parameterized URLs
"""

import re
from urllib.parse import urlparse, parse_qs
from pathlib import Path
from .utils import log_info, log_success, log_error
from .httpx_probe import probe_urls_list


def has_parameters(url):
    """
    Check if URL has parameters
    
    Args:
        url (str): URL to check
    
    Returns:
        bool: True if URL has parameters
    """
    try:
        parsed_url = urlparse(url)
        return bool(parsed_url.query or '?' in url)
    except:
        return False


def is_js_url(url):
    """
    Check if URL is a JavaScript file
    
    Args:
        url (str): URL to check
    
    Returns:
        bool: True if URL is a JS file
    """
    try:
        parsed_url = urlparse(url)
        path = parsed_url.path.lower()
        return path.endswith('.js') or '/js/' in path or 'javascript' in path
    except:
        return False


def filter_urls_by_type(urls_list):
    """
    Filter URLs into different categories
    
    Args:
        urls_list (list): List of URLs to filter
    
    Returns:
        tuple: (js_urls, param_urls, other_urls)
    """
    js_urls = []
    param_urls = []
    other_urls = []
    
    for url in urls_list:
        url = url.strip()
        if not url:
            continue
        
        # Check if it's a JS URL
        if is_js_url(url):
            js_urls.append(url)
        # Check if it has parameters
        elif has_parameters(url):
            param_urls.append(url)
        else:
            other_urls.append(url)
    
    return js_urls, param_urls, other_urls


def write_filtered_urls(urls_list, output_file):
    """
    Write filtered URLs to file
    
    Args:
        urls_list (list): List of URLs
        output_file (Path): Output file path
    
    Returns:
        Path: Output file path if successful, None otherwise
    """
    if not urls_list:
        log_info(f"No URLs to write to {output_file.name}")
        return None
    
    try:
        with open(output_file, 'w') as f:
            for url in urls_list:
                f.write(f"{url}\n")
        
        log_success(f"Wrote {len(urls_list)} URLs to {output_file.name}")
        return output_file
    
    except Exception as e:
        log_error(f"Error writing URLs to {output_file.name}: {e}")
        return None


def filter_urls(all_urls_file, output_dir, target):
    """
    Filter URLs from combined file into JS and parameterized URLs
    
    Args:
        all_urls_file (Path): Path to combined URLs file
        output_dir (Path): Output directory
        target (str): Target name for filename
    
    Returns:
        tuple: (js_file_path, params_file_path)
    """
    if not all_urls_file or not all_urls_file.exists():
        log_error("Combined URLs file not found")
        return None, None
    
    log_info("Filtering URLs by type (JS and parameterized)")
    
    # Read all URLs
    try:
        with open(all_urls_file, 'r') as f:
            all_urls = [line.strip() for line in f if line.strip()]
    except Exception as e:
        log_error(f"Error reading URLs file: {e}")
        return None, None
    
    log_info(f"Processing {len(all_urls)} total URLs")
    
    # Filter URLs by type
    js_urls, param_urls, other_urls = filter_urls_by_type(all_urls)
    
    log_info(f"Found {len(js_urls)} JavaScript URLs")
    log_info(f"Found {len(param_urls)} parameterized URLs")
    log_info(f"Found {len(other_urls)} other URLs")
    
    # Write JS URLs
    js_file = output_dir / f"js_{target}.txt"
    js_result = write_filtered_urls(js_urls, js_file)
    
    # Write parameterized URLs
    params_file = output_dir / f"params_{target}.txt"
    params_result = write_filtered_urls(param_urls, params_file)
    
    # Probe JS URLs to keep only alive ones
    if js_result and js_urls:
        log_info("Probing JavaScript URLs to filter alive ones")
        alive_js_file = probe_urls_list(js_urls, output_dir, f"js_{target}")
        if alive_js_file:
            # Replace the original JS file with alive ones
            try:
                alive_js_file.rename(js_file)
                log_success(f"Updated {js_file.name} with alive JS URLs only")
            except Exception as e:
                log_error(f"Error updating JS file: {e}")
    
    # Probe parameterized URLs to keep only alive ones
    if params_result and param_urls:
        log_info("Probing parameterized URLs to filter alive ones")
        alive_params_file = probe_urls_list(param_urls, output_dir, f"params_{target}")
        if alive_params_file:
            # Replace the original params file with alive ones
            try:
                alive_params_file.rename(params_file)
                log_success(f"Updated {params_file.name} with alive parameterized URLs only")
            except Exception as e:
                log_error(f"Error updating params file: {e}")
    
    return js_result, params_result


def clean_url(url):
    """
    Clean and normalize URL
    
    Args:
        url (str): URL to clean
    
    Returns:
        str: Cleaned URL
    """
    try:
        # Remove common unwanted characters and whitespace
        url = url.strip()
        
        # Remove fragments
        if '#' in url:
            url = url.split('#')[0]
        
        # Basic URL validation
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            return None
        
        return url
    except:
        return None


def deduplicate_urls(urls_list):
    """
    Remove duplicate URLs from list
    
    Args:
        urls_list (list): List of URLs
    
    Returns:
        list: Deduplicated list of URLs
    """
    seen = set()
    unique_urls = []
    
    for url in urls_list:
        cleaned_url = clean_url(url)
        if cleaned_url and cleaned_url not in seen:
            seen.add(cleaned_url)
            unique_urls.append(cleaned_url)
    
    return unique_urls


def filter_by_extensions(urls_list, extensions):
    """
    Filter URLs by file extensions
    
    Args:
        urls_list (list): List of URLs
        extensions (list): List of extensions to filter (e.g., ['.js', '.css'])
    
    Returns:
        list: Filtered URLs
    """
    filtered_urls = []
    
    for url in urls_list:
        try:
            parsed_url = urlparse(url)
            path = parsed_url.path.lower()
            
            if any(path.endswith(ext) for ext in extensions):
                filtered_urls.append(url)
        except:
            continue
    
    return filtered_urls


def filter_by_keywords(urls_list, keywords, include=True):
    """
    Filter URLs by keywords in URL path
    
    Args:
        urls_list (list): List of URLs
        keywords (list): List of keywords to filter
        include (bool): True to include URLs with keywords, False to exclude
    
    Returns:
        list: Filtered URLs
    """
    filtered_urls = []
    
    for url in urls_list:
        try:
            url_lower = url.lower()
            has_keyword = any(keyword.lower() in url_lower for keyword in keywords)
            
            if (include and has_keyword) or (not include and not has_keyword):
                filtered_urls.append(url)
        except:
            continue
    
    return filtered_urls