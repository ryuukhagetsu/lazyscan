"""
Banner module for LazyScan
"""

from colorama import Fore, Style, init

# Initialize colorama
init(autoreset=True)


def display_banner():
    """Display ASCII art banner"""
    banner = f"""{Fore.CYAN}
╦  ┌─┐┌─┐┬ ┬╔═╗┌─┐┌─┐┌┐┌
║  ├─┤┌─┘└┬┘╚═╗│  ├─┤│││
╩═╝┴ ┴└─┘ ┴ ╚═╝└─┘┴ ┴┘└┘

{Fore.YELLOW}LazyScan - Automated Recon & Scanner{Style.RESET_ALL}  
{Fore.GREEN}Author: ryuukhagetsu{Style.RESET_ALL}
{Fore.MAGENTA}{"="*50}{Style.RESET_ALL}
    """
    print(banner)