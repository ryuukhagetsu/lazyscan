#!/usr/bin/env python3
"""
LazyScan - Automated Recon & Vulnerability Scanner
Author: ryuukhagetsu
"""

import argparse
import sys
import time
from pathlib import Path

from core.banner import display_banner
from core.subfinder import run_subfinder
from core.httpx_probe import run_httpx_probe
from core.wayback_katana import run_wayback_katana
from core.url_filter import filter_urls
from core.nuclei_scan import run_nuclei_scan
from core.telegram_notify import initialize_telegram_notifier
from core.utils import create_output_dir, log_info, log_success, log_error


def scan_single_target(target, notifier=None):
    """Scan single target without subfinder"""
    start_time = time.time()
    
    if notifier:
        notifier.notify_scan_start(target, "single")
    
    log_info(f"Starting scan for single target: {target}")
    
    try:
        # Create output directory
        output_dir = create_output_dir(target)
        
        # Write target to file for httpx probe
        target_file = output_dir / f"target_{target}.txt"
        with open(target_file, 'w') as f:
            f.write(f"{target}\n")
        
        # Run HTTPX probe
        alive_hosts_file = run_httpx_probe(target_file, output_dir)
        if not alive_hosts_file:
            error_msg = f"No alive hosts found for {target}"
            log_error(error_msg)
            if notifier:
                notifier.notify_error(error_msg, target)
            return
        
        # Notify HTTPX completion
        alive_count = len(open(alive_hosts_file).readlines()) if alive_hosts_file.exists() else 0
        if notifier:
            notifier.notify_process_complete("httpx", target, alive_count, "Hosts are alive and responding")
        
        # Run Wayback + Katana
        all_urls_file = run_wayback_katana(alive_hosts_file, output_dir, target)
        
        # Notify URL discovery completion
        if all_urls_file and all_urls_file.exists():
            total_urls = len(open(all_urls_file).readlines())
            if notifier:
                notifier.notify_process_complete("URL Discovery", target, total_urls, "URLs collected from Wayback + Katana")
        
        # Filter URLs
        js_file, params_file = filter_urls(all_urls_file, output_dir, target)
        
        # Notify URL filtering completion
        js_count = len(open(js_file).readlines()) if js_file and js_file.exists() else 0
        params_count = len(open(params_file).readlines()) if params_file and params_file.exists() else 0
        
        if notifier:
            notifier.notify_process_complete("url_filter", target, js_count + params_count, 
                                           f"JS files: {js_count}, Parameterized URLs: {params_count}")
        
        # Run Nuclei scans (dengan general scan) - perbaikan di sini
        total_findings = run_nuclei_scan(js_file, params_file, output_dir, target, alive_hosts_file, notifier)
        
        # Calculate duration
        duration = time.time() - start_time
        duration_str = f"{int(duration//60)}m {int(duration%60)}s"
        
        # Notify scan completion
        if notifier:
            notifier.notify_scan_complete(target, total_findings, duration_str)
        
        log_success(f"Scan completed for {target}. Results saved in {output_dir}")
        
    except Exception as e:
        error_msg = f"Error during scan: {str(e)}"
        log_error(error_msg)
        if notifier:
            notifier.notify_error(error_msg, target)
        raise


def scan_mass_targets(targets_file, notifier=None):
    """Scan multiple targets from file with subfinder"""
    log_info(f"Starting mass scan from file: {targets_file}")
    
    if not Path(targets_file).exists():
        error_msg = f"Targets file not found: {targets_file}"
        log_error(error_msg)
        if notifier:
            notifier.notify_error(error_msg)
        return
    
    # Read targets from file
    with open(targets_file, 'r') as f:
        targets = [line.strip() for line in f if line.strip()]
    
    log_info(f"Found {len(targets)} targets to scan")
    
    for i, target in enumerate(targets, 1):
        start_time = time.time()
        
        if notifier:
            notifier.notify_scan_start(target, f"mass ({i}/{len(targets)})")
        
        log_info(f"Processing target {i}/{len(targets)}: {target}")
        
        try:
            # Create output directory
            output_dir = create_output_dir(target)
            
            # Run Subfinder
            subdomains_file = run_subfinder(target, output_dir)
            if not subdomains_file or not subdomains_file.exists():
                error_msg = f"No subdomains found for {target}"
                log_error(error_msg)
                if notifier:
                    notifier.notify_error(error_msg, target)
                continue
            
            # Notify subfinder completion
            subdomain_count = len(open(subdomains_file).readlines()) if subdomains_file.exists() else 0
            if notifier:
                notifier.notify_process_complete("subfinder", target, subdomain_count, "Subdomains discovered")
            
            # Run HTTPX probe
            alive_hosts_file = run_httpx_probe(subdomains_file, output_dir)
            if not alive_hosts_file:
                error_msg = f"No alive hosts found for {target}"
                log_error(error_msg)
                if notifier:
                    notifier.notify_error(error_msg, target)
                continue
            
            # Notify HTTPX completion
            alive_count = len(open(alive_hosts_file).readlines()) if alive_hosts_file.exists() else 0
            if notifier:
                notifier.notify_process_complete("httpx", target, alive_count, "Live hosts detected")
            
            # Run Wayback + Katana
            all_urls_file = run_wayback_katana(alive_hosts_file, output_dir, target)
            
            # Notify URL discovery completion
            if all_urls_file and all_urls_file.exists():
                total_urls = len(open(all_urls_file).readlines())
                if notifier:
                    notifier.notify_process_complete("URL Discovery", target, total_urls, "URLs from Wayback + Katana")
            
            # Filter URLs
            js_file, params_file = filter_urls(all_urls_file, output_dir, target)
            
            # Notify URL filtering completion
            js_count = len(open(js_file).readlines()) if js_file and js_file.exists() else 0
            params_count = len(open(params_file).readlines()) if params_file and params_file.exists() else 0
            
            if notifier:
                notifier.notify_process_complete("url_filter", target, js_count + params_count, 
                                               f"JS: {js_count}, Params: {params_count}")
            
            # Run Nuclei scans (dengan general scan) - perbaikan di sini
            total_findings = run_nuclei_scan(js_file, params_file, output_dir, target, alive_hosts_file, notifier)
            
            # Calculate duration
            duration = time.time() - start_time
            duration_str = f"{int(duration//60)}m {int(duration%60)}s"
            
            # Notify scan completion
            if notifier:
                notifier.notify_scan_complete(target, total_findings, duration_str)
            
            log_success(f"Completed scan for {target} ({i}/{len(targets)})")
            
        except Exception as e:
            error_msg = f"Error scanning {target}: {str(e)}"
            log_error(error_msg)
            if notifier:
                notifier.notify_error(error_msg, target)
            continue
    
    log_success("Mass scan completed!")


def main():
    display_banner()
    
    parser = argparse.ArgumentParser(
        description="LazyScan - Automated Recon & Vulnerability Scanner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --single example.com
  python main.py --mass targets.txt
  python main.py --single example.com --no-telegram
        """
    )
    
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        '--single',
        metavar='target.com',
        help='Scan single target without subfinder'
    )
    group.add_argument(
        '--mass',
        metavar='targets.txt',
        help='Scan multiple targets from file with subfinder'
    )
    
    parser.add_argument(
        '--no-telegram',
        action='store_true',
        help='Disable Telegram notifications'
    )
    
    args = parser.parse_args()
    
    # Initialize Telegram notifier
    notifier = None
    if not args.no_telegram:
        notifier = initialize_telegram_notifier()
        if notifier and notifier.enabled:
            log_success("Telegram notifications enabled")
        else:
            log_info("Continuing without Telegram notifications")
    else:
        log_info("Telegram notifications disabled by user")
    
    try:
        if args.single:
            scan_single_target(args.single, notifier)
        elif args.mass:
            scan_mass_targets(args.mass, notifier)
    except KeyboardInterrupt:
        error_msg = "Scan interrupted by user"
        log_error(f"\n{error_msg}")
        if notifier:
            notifier.notify_error(error_msg)
        sys.exit(1)
    except Exception as e:
        error_msg = f"An error occurred: {str(e)}"
        log_error(error_msg)
        if notifier:
            notifier.notify_error(error_msg)
        sys.exit(1)


if __name__ == "__main__":
    main()