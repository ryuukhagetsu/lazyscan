"""
Telegram notification module for LazyScan
"""

import requests
import json
import time
from pathlib import Path
from .utils import log_info, log_success, log_error, log_warning


class TelegramNotifier:
    def __init__(self, bot_token=None, chat_id=None):
        """
        Initialize Telegram notifier
        
        Args:
            bot_token (str): Telegram bot token
            chat_id (str): Telegram chat ID
        """
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}" if bot_token else None
        self.enabled = bool(bot_token and chat_id)
        
        if self.enabled:
            log_success("Telegram notifications enabled")
        else:
            log_warning("Telegram notifications disabled - missing bot token or chat ID")
    
    def send_message(self, message, parse_mode="HTML"):
        """
        Send message to Telegram
        
        Args:
            message (str): Message to send
            parse_mode (str): Parse mode (HTML or Markdown)
        
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.enabled:
            return False
        
        try:
            url = f"{self.base_url}/sendMessage"
            data = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": parse_mode,
                "disable_web_page_preview": True
            }
            
            response = requests.post(url, data=data, timeout=10)
            
            if response.status_code == 200:
                return True
            else:
                log_error(f"Telegram API error: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            log_error(f"Failed to send Telegram message: {e}")
            return False
        except Exception as e:
            log_error(f"Unexpected error sending Telegram message: {e}")
            return False
    
    def send_file(self, file_path, caption=""):
        """
        Send file to Telegram
        
        Args:
            file_path (Path): Path to file
            caption (str): File caption
        
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.enabled or not file_path.exists():
            return False
        
        try:
            url = f"{self.base_url}/sendDocument"
            
            with open(file_path, 'rb') as file:
                files = {'document': file}
                data = {
                    'chat_id': self.chat_id,
                    'caption': caption
                }
                
                response = requests.post(url, files=files, data=data, timeout=30)
                
                if response.status_code == 200:
                    return True
                else:
                    log_error(f"Telegram file upload error: {response.status_code}")
                    return False
                    
        except Exception as e:
            log_error(f"Failed to send file to Telegram: {e}")
            return False
    
    def notify_scan_start(self, target, scan_type="single"):
        """
        Notify scan start
        
        Args:
            target (str): Target domain
            scan_type (str): Type of scan (single/mass)
        """
        message = f"""
🎯 <b>LazyScan Started</b>

<b>Target:</b> <code>{target}</code>
<b>Scan Type:</b> {scan_type.title()}
<b>Time:</b> {time.strftime('%Y-%m-%d %H:%M:%S')}

<i>Starting reconnaissance...</i>
        """
        self.send_message(message.strip())
    
    def notify_process_complete(self, process_name, target, count=0, details=""):
        """
        Notify process completion
        
        Args:
            process_name (str): Name of the process
            target (str): Target domain
            count (int): Count of results
            details (str): Additional details
        """
        emoji_map = {
            "subfinder": "🔍",
            "httpx": "✅", 
            "wayback": "🌐",
            "katana": "🕷️",
            "url_filter": "🔧",
            "nuclei_js": "🟨",
            "nuclei_params": "🟥",
            "general_scan": "🔍"
        }
        
        emoji = emoji_map.get(process_name.lower(), "⚡")
        
        message = f"""
{emoji} <b>{process_name.title()} Completed</b>

<b>Target:</b> <code>{target}</code>
<b>Results:</b> {count}
<b>Time:</b> {time.strftime('%H:%M:%S')}
        """
        
        if details:
            message += f"\n<b>Details:</b> {details}"
        
        self.send_message(message.strip())
    
    def notify_vulnerability_found(self, vuln_data, target):
        """
        Notify vulnerability finding
        
        Args:
            vuln_data (str): Vulnerability data
            target (str): Target domain
        """
        # Parse basic vulnerability info
        lines = vuln_data.strip().split('\n')
        if not lines:
            return
        
        first_line = lines[0]
        severity = "unknown"
        template_id = "unknown"
        
        # Try to extract severity and template ID from Nuclei output
        if '[' in first_line and ']' in first_line:
            parts = first_line.split('[')
            if len(parts) > 1:
                for part in parts[1:]:
                    if ']' in part:
                        bracket_content = part.split(']')[0].lower()
                        if bracket_content in ['critical', 'high', 'medium', 'low', 'info']:
                            severity = bracket_content
                        elif ':' not in bracket_content and len(bracket_content) > 2:
                            template_id = bracket_content
        
        # Severity emoji mapping
        severity_emoji = {
            'critical': '🚨',
            'high': '🔴', 
            'medium': '🟠',
            'low': '🟡',
            'info': '🔵',
            'unknown': '⚠️'
        }
        
        emoji = severity_emoji.get(severity.lower(), '⚠️')
        
        message = f"""
{emoji} <b>Vulnerability Found!</b>

<b>Target:</b> <code>{target}</code>
<b>Severity:</b> <code>{severity.upper()}</code>
<b>Template:</b> <code>{template_id}</code>
<b>Time:</b> {time.strftime('%H:%M:%S')}

<b>Details:</b>
<pre>{vuln_data[:1000]}</pre>
        """
        
        if len(vuln_data) > 1000:
            message += "\n<i>... (truncated)</i>"
        
        self.send_message(message.strip())
    
    def notify_scan_complete(self, target, total_findings, duration=""):
        """
        Notify scan completion
        
        Args:
            target (str): Target domain
            total_findings (int): Total vulnerabilities found
            duration (str): Scan duration
        """
        emoji = "🎉" if total_findings > 0 else "✅"
        
        message = f"""
{emoji} <b>LazyScan Completed!</b>

<b>Target:</b> <code>{target}</code>
<b>Total Findings:</b> {total_findings}
<b>Completed:</b> {time.strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        if duration:
            message += f"\n<b>Duration:</b> {duration}"
        
        if total_findings > 0:
            message += f"\n\n🎯 <i>Check output files for detailed results!</i>"
        else:
            message += f"\n\n✨ <i>No vulnerabilities found - target looks secure!</i>"
        
        self.send_message(message.strip())
    
    def notify_error(self, error_msg, target=""):
        """
        Notify error occurred
        
        Args:
            error_msg (str): Error message
            target (str): Target domain
        """
        message = f"""
❌ <b>Error Occurred</b>

<b>Target:</b> <code>{target}</code>
<b>Error:</b> <code>{error_msg}</code>
<b>Time:</b> {time.strftime('%H:%M:%S')}
        """
        
        self.send_message(message.strip())
    
    def send_findings_summary(self, findings_file, target):
        """
        Send findings summary file
        
        Args:
            findings_file (Path): Path to findings file
            target (str): Target domain
        """
        if not findings_file or not findings_file.exists():
            return False
        
        caption = f"📋 Vulnerability Summary - {target}\n🕒 {time.strftime('%Y-%m-%d %H:%M:%S')}"
        
        return self.send_file(findings_file, caption)


def load_telegram_config():
    """
    Load Telegram configuration from file or environment
    
    Returns:
        tuple: (bot_token, chat_id)
    """
    import os
    
    # Try to load from environment variables first
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    chat_id = os.getenv('TELEGRAM_CHAT_ID')
    
    # Try to load from config file
    config_file = Path('telegram_config.json')
    if config_file.exists():
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
                bot_token = bot_token or config.get('bot_token')
                chat_id = chat_id or config.get('chat_id')
        except Exception as e:
            log_warning(f"Failed to load Telegram config file: {e}")
    
    return bot_token, chat_id


def create_telegram_config_template():
    """
    Create telegram config template file
    """
    config_template = {
        "bot_token": "YOUR_BOT_TOKEN_HERE",
        "chat_id": "YOUR_CHAT_ID_HERE"
    }
    
    config_file = Path('telegram_config.json')
    
    try:
        with open(config_file, 'w') as f:
            json.dump(config_template, f, indent=4)
        
        log_info(f"Created Telegram config template: {config_file}")
        log_info("Please edit the file with your bot token and chat ID")
        
    except Exception as e:
        log_error(f"Failed to create config template: {e}")


def initialize_telegram_notifier():
    """
    Initialize Telegram notifier with config
    
    Returns:
        TelegramNotifier: Configured notifier instance
    """
    bot_token, chat_id = load_telegram_config()
    
    if not bot_token or not chat_id:
        log_info("Telegram notifications disabled")
        log_info("To enable: set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID environment variables")
        log_info("Or create telegram_config.json file")
        
        # Create config template if it doesn't exist
        if not Path('telegram_config.json').exists():
            create_telegram_config_template()
    
    return TelegramNotifier(bot_token, chat_id)