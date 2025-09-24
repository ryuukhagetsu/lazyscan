"""
Nuclei vulnerability scanner module
"""

from pathlib import Path
from .utils import run_command, log_info, log_success, log_error, file_exists_and_not_empty


def run_nuclei_js_scan(js_file, output_dir, target):
    """
    Run Nuclei scan on JavaScript files
    
    Args:
        js_file (Path): Path to JS URLs file
        output_dir (Path): Output directory
        target (str): Target name for filename
    
    Returns:
        Path: Path to Nuclei JS results file or None if failed
    """
    if not js_file or not js_file.exists() or not file_exists_and_not_empty(js_file):
        log_info("No JavaScript URLs to scan")
        return None
    
    log_info("Running Nuclei scan on JavaScript files")
    
    # Output file path
    nuclei_js_file = output_dir / f"nuclei_js_{target}.txt"
    
    # Nuclei command for JS files
    command = f"nuclei -l {js_file} -t ~/.local/nuclei-templates/javascript/ -o {nuclei_js_file}"
    
    # Run Nuclei
    result = run_command(command)
    
    if result and result.returncode == 0:
        if file_exists_and_not_empty(nuclei_js_file):
            # Count findings
            with open(nuclei_js_file, 'r') as f:
                findings_count = len([line for line in f if line.strip()])
            
            log_success(f"Nuclei JS scan completed - {findings_count} findings")
            return nuclei_js_file
        else:
            log_info("Nuclei JS scan completed - no vulnerabilities found")
            # Create empty file to indicate scan was completed
            nuclei_js_file.touch()
            return nuclei_js_file
    else:
        log_error("Nuclei JS scan failed")
        if result and result.stderr:
            log_error(f"Error: {result.stderr}")
        return None


def run_nuclei_params_scan(params_file, output_dir, target):
    """
    Run Nuclei DAST scan on parameterized URLs
    
    Args:
        params_file (Path): Path to parameterized URLs file
        output_dir (Path): Output directory
        target (str): Target name for filename
    
    Returns:
        Path: Path to Nuclei params results file or None if failed
    """
    if not params_file or not params_file.exists() or not file_exists_and_not_empty(params_file):
        log_info("No parameterized URLs to scan")
        return None
    
    log_info("Running Nuclei DAST scan on parameterized URLs")
    
    # Output file path
    nuclei_params_file = output_dir / f"nuclei_params_{target}.txt"
    
    # Nuclei command for parameterized URLs with DAST
    command = f"nuclei -l {params_file} --dast -o {nuclei_params_file}"
    
    # Run Nuclei
    result = run_command(command)
    
    if result and result.returncode == 0:
        if file_exists_and_not_empty(nuclei_params_file):
            # Count findings
            with open(nuclei_params_file, 'r') as f:
                findings_count = len([line for line in f if line.strip()])
            
            log_success(f"Nuclei DAST scan completed - {findings_count} findings")
            return nuclei_params_file
        else:
            log_info("Nuclei DAST scan completed - no vulnerabilities found")
            # Create empty file to indicate scan was completed
            nuclei_params_file.touch()
            return nuclei_params_file
    else:
        log_error("Nuclei DAST scan failed")
        if result and result.stderr:
            log_error(f"Error: {result.stderr}")
        return None


def run_nuclei_general_scan(targets_file, output_dir, target):
    """
    Run general Nuclei scan on alive hosts
    
    Args:
        targets_file (Path): Path to alive hosts file
        output_dir (Path): Output directory
        target (str): Target name for filename
    
    Returns:
        Path: Path to Nuclei general results file or None if failed
    """
    if not targets_file or not targets_file.exists() or not file_exists_and_not_empty(targets_file):
        log_info("No targets for general Nuclei scan")
        return None
    
    log_info("Running general Nuclei scan")
    
    # Output file path
    nuclei_general_file = output_dir / f"nuclei_general_{target}.txt"
    
    # Nuclei command for general scan
    command = f"nuclei -l {targets_file} -severity critical,high,medium -o {nuclei_general_file}"
    
    # Run Nuclei
    result = run_command(command)
    
    if result and result.returncode == 0:
        if file_exists_and_not_empty(nuclei_general_file):
            # Count findings
            with open(nuclei_general_file, 'r') as f:
                findings_count = len([line for line in f if line.strip()])
            
            log_success(f"General Nuclei scan completed - {findings_count} findings")
            return nuclei_general_file
        else:
            log_info("General Nuclei scan completed - no vulnerabilities found")
            # Create empty file to indicate scan was completed
            nuclei_general_file.touch()
            return nuclei_general_file
    else:
        log_error("General Nuclei scan failed")
        if result and result.stderr:
            log_error(f"Error: {result.stderr}")
        return None


def run_nuclei_custom_templates(targets_file, template_path, output_dir, target, scan_name):
    """
    Run Nuclei scan with custom templates
    
    Args:
        targets_file (Path): Path to targets file
        template_path (str): Path to custom templates
        output_dir (Path): Output directory
        target (str): Target name for filename
        scan_name (str): Name for this scan type
    
    Returns:
        Path: Path to Nuclei results file or None if failed
    """
    if not targets_file or not targets_file.exists() or not file_exists_and_not_empty(targets_file):
        log_info(f"No targets for {scan_name} scan")
        return None
    
    log_info(f"Running Nuclei {scan_name} scan")
    
    # Output file path
    nuclei_file = output_dir / f"nuclei_{scan_name}_{target}.txt"
    
    # Nuclei command with custom templates
    command = f"nuclei -l {targets_file} -t {template_path} -o {nuclei_file}"
    
    # Run Nuclei
    result = run_command(command)
    
    if result and result.returncode == 0:
        if file_exists_and_not_empty(nuclei_file):
            # Count findings
            with open(nuclei_file, 'r') as f:
                findings_count = len([line for line in f if line.strip()])
            
            log_success(f"Nuclei {scan_name} scan completed - {findings_count} findings")
            return nuclei_file
        else:
            log_info(f"Nuclei {scan_name} scan completed - no vulnerabilities found")
            # Create empty file to indicate scan was completed
            nuclei_file.touch()
            return nuclei_file
    else:
        log_error(f"Nuclei {scan_name} scan failed")
        if result and result.stderr:
            log_error(f"Error: {result.stderr}")
        return None


def run_nuclei_scan(js_file, params_file, output_dir, target, alive_hosts_file=None, notifier=None):
    """
    Run all Nuclei scans (JS, DAST, and General)
    
    Args:
        js_file (Path): Path to JS URLs file
        params_file (Path): Path to parameterized URLs file
        output_dir (Path): Output directory
        target (str): Target name for filename
        alive_hosts_file (Path): Path to alive hosts file for general scan
        notifier (TelegramNotifier): Telegram notifier instance
    
    Returns:
        int: Total number of findings
    """
    log_info("Starting Nuclei vulnerability scans")
    
    total_findings = 0
    general_results = None
    js_results = None
    params_results = None
    
    # 1. Run General scan on alive hosts (scan biasa)
    if alive_hosts_file:
        general_results = run_nuclei_general_scan(alive_hosts_file, output_dir, target)
        if general_results:
            general_findings = parse_nuclei_results(general_results)
            total_findings += len(general_findings)
            
            # Notify general scan completion
            if notifier:
                notifier.notify_process_complete("nuclei_general", target, len(general_findings), "General vulnerabilities")
            
            # Send individual findings to Telegram
            if notifier and general_findings:
                for finding in general_findings:
                    notifier.notify_vulnerability_found(finding, target)
    
    # 2. Run JS scan
    if js_file and js_file.exists() and file_exists_and_not_empty(js_file):
        js_results = run_nuclei_js_scan(js_file, output_dir, target)
        if js_results:
            js_findings = parse_nuclei_results(js_results)
            total_findings += len(js_findings)
            
            # Notify JS scan completion
            if notifier:
                notifier.notify_process_complete("nuclei_js", target, len(js_findings), "JavaScript vulnerabilities")
            
            # Send individual findings to Telegram
            if notifier and js_findings:
                for finding in js_findings:
                    notifier.notify_vulnerability_found(finding, target)
    
    # 3. Run DAST scan on parameterized URLs
    if params_file and params_file.exists() and file_exists_and_not_empty(params_file):
        params_results = run_nuclei_params_scan(params_file, output_dir, target)
        if params_results:
            params_findings = parse_nuclei_results(params_results)
            total_findings += len(params_findings)
            
            # Notify params scan completion
            if notifier:
                notifier.notify_process_complete("nuclei_params", target, len(params_findings), "Parameter-based vulnerabilities")
            
            # Send individual findings to Telegram
            if notifier and params_findings:
                for finding in params_findings:
                    notifier.notify_vulnerability_found(finding, target)
    
    # Generate comprehensive summary report
    summary_file = generate_comprehensive_summary_report(
        general_results,
        js_results, 
        params_results,
        output_dir, 
        target
    )
    
    # Send summary file to Telegram
    if notifier and summary_file and total_findings > 0:
        notifier.send_findings_summary(summary_file, target)
    
    # Summary log
    scan_types = []
    if alive_hosts_file:
        scan_types.append("General")
    if js_file and js_file.exists() and file_exists_and_not_empty(js_file):
        scan_types.append("JavaScript")
    if params_file and params_file.exists() and file_exists_and_not_empty(params_file):
        scan_types.append("DAST")
    
    if scan_types:
        log_success(f"Nuclei scans completed: {', '.join(scan_types)}")
        log_success(f"Total vulnerabilities found: {total_findings}")
    else:
        log_info("No targets available for Nuclei scans")
    
    return total_findings
    
    if params_file and params_file.exists() and file_exists_and_not_empty(params_file):
        total_scans += 1
        if params_results:
            completed_scans += 1
    
    if total_scans > 0:
        log_success(f"Nuclei scans completed: {completed_scans}/{total_scans} successful")
    else:
        log_info("No targets available for Nuclei scans")
    
    return js_results, params_results


def parse_nuclei_results(results_file):
    """
    Parse Nuclei results and extract vulnerability information
    
    Args:
        results_file (Path): Path to Nuclei results file
    
    Returns:
        list: List of parsed vulnerability findings
    """
    if not results_file or not results_file.exists():
        return []
    
    findings = []
    
    try:
        with open(results_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line:
                    findings.append(line)
        
        return findings
    
    except Exception as e:
        log_error(f"Error parsing Nuclei results: {e}")
        return []


def generate_comprehensive_summary_report(general_results, js_results, params_results, output_dir, target):
    """
    Generate a comprehensive summary report of all Nuclei findings
    
    Args:
        general_results (Path): Path to general scan results
        js_results (Path): Path to JS scan results
        params_results (Path): Path to params scan results
        output_dir (Path): Output directory
        target (str): Target name
    
    Returns:
        Path: Path to summary report file
    """
    import time
    from .utils import log_info, log_success, log_error
    
    log_info("Generating comprehensive Nuclei summary report")
    
    summary_file = output_dir / f"nuclei_summary_{target}.txt"
    
    try:
        with open(summary_file, 'w') as f:
            f.write(f"LazyScan - Nuclei Vulnerability Summary Report\n")
            f.write(f"Target: {target}\n")
            f.write(f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            
            total_findings = 0
            
            # General scan results
            if general_results and general_results.exists():
                general_findings = parse_nuclei_results(general_results)
                total_findings += len(general_findings)
                f.write(f"🔍 General Vulnerability Scan: {len(general_findings)} findings\n")
                f.write("-" * 40 + "\n")
                if general_findings:
                    for finding in general_findings:
                        f.write(f"{finding}\n")
                else:
                    f.write("No vulnerabilities found in general scan.\n")
                f.write("\n")
            
            # JS scan results
            if js_results and js_results.exists():
                js_findings = parse_nuclei_results(js_results)
                total_findings += len(js_findings)
                f.write(f"🟨 JavaScript Files Scan: {len(js_findings)} findings\n")
                f.write("-" * 40 + "\n")
                if js_findings:
                    for finding in js_findings:
                        f.write(f"{finding}\n")
                else:
                    f.write("No vulnerabilities found in JavaScript files.\n")
                f.write("\n")
            
            # Params scan results
            if params_results and params_results.exists():
                params_findings = parse_nuclei_results(params_results)
                total_findings += len(params_findings)
                f.write(f"🟥 Parameterized URLs (DAST) Scan: {len(params_findings)} findings\n")
                f.write("-" * 40 + "\n")
                if params_findings:
                    for finding in params_findings:
                        f.write(f"{finding}\n")
                else:
                    f.write("No vulnerabilities found in parameterized URLs.\n")
                f.write("\n")
            
            # Summary
            f.write("=" * 60 + "\n")
            f.write(f"TOTAL VULNERABILITIES FOUND: {total_findings}\n")
            f.write("=" * 60 + "\n")
            
            if total_findings > 0:
                f.write("\n🎯 Recommendation:\n")
                f.write("- Review and validate each finding\n")
                f.write("- Prioritize critical and high severity issues\n")
                f.write("- Test fixes in staging environment\n")
                f.write("- Re-scan after remediation\n")
            else:
                f.write("\n✅ Great! No vulnerabilities found in this scan.\n")
                f.write("- Target appears to be secure\n")
                f.write("- Consider periodic rescanning\n")
        
        log_success(f"Comprehensive summary report generated: {summary_file}")
        return summary_file
    
    except Exception as e:
        log_error(f"Error generating comprehensive summary report: {e}")
        return None