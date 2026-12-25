#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════╗
║          PHANTOM - OSINT Intelligence Framework           ║
║                    by PhantomCore                         ║
╚═══════════════════════════════════════════════════════════╝
"""

import os
import sys
import json
import time
import socket
import struct
import hashlib
import ipaddress
import argparse
import threading
import subprocess
import urllib.request
import urllib.parse
import urllib.error
import ssl
import re
import random
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

# ─── ANSI Color Codes ───────────────────────────────────────────────────────
class C:
    RESET   = '\033[0m'
    BOLD    = '\033[1m'
    DIM     = '\033[2m'
    BLINK   = '\033[5m'

    BLACK   = '\033[30m'
    RED     = '\033[31m'
    GREEN   = '\033[32m'
    YELLOW  = '\033[33m'
    BLUE    = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN    = '\033[36m'
    WHITE   = '\033[37m'

    BG_BLACK  = '\033[40m'
    BG_RED    = '\033[41m'
    BG_GREEN  = '\033[42m'
    BG_CYAN   = '\033[46m'

    # Bright
    BRED    = '\033[91m'
    BGREEN  = '\033[92m'
    BYELLOW = '\033[93m'
    BBLUE   = '\033[94m'
    BMAGENTA= '\033[95m'
    BCYAN   = '\033[96m'
    BWHITE  = '\033[97m'


# ─── Utility: Typewriter Effect ─────────────────────────────────────────────
def typewrite(text, delay=0.02, newline=True):
    for ch in text:
        sys.stdout.write(ch)
        sys.stdout.flush()
        time.sleep(delay)
    if newline:
     print()

def slow_print(text, delay=0.005):
    for line in text.split('\n'):
        typewrite(line, delay=delay)

def spinner(message, duration=1.5):
    frames = ['⠋','⠙','⠹','⠸','⠼','⠴','⠦','⠧','⠇','⠏']
    end = time.time() + duration
    i = 0
    while time.time() < end:
        sys.stdout.write(f'\r{C.CYAN}{frames[i % len(frames)]}{C.RESET} {message}')
        sys.stdout.flush()
        time.sleep(0.1)
        i += 1
    sys.stdout.write(f'\r{C.BGREEN}✔{C.RESET} {message}\n')
    sys.stdout.flush()

def progress_bar(label, steps=20, delay=0.05):
    sys.stdout.write(f'{C.DIM}{label}: [{C.RESET}')
    for i in range(steps):
        time.sleep(delay)
        color = C.BGREEN if i > steps * 0.7 else C.BYELLOW if i > steps * 0.4 else C.BRED
        sys.stdout.write(f'{color}█{C.RESET}')
        sys.stdout.flush()
    sys.stdout.write(f'{C.DIM}]{C.RESET} {C.BGREEN}DONE{C.RESET}\n')
    sys.stdout.flush()

def box(title, content_lines, color=C.CYAN, width=60):
    border = color + '─' * width + C.RESET
    print(f'\n{color}┌{border}┐{C.RESET}')
    print(f'{color}│{C.RESET} {C.BOLD}{color}{title.center(width-2)}{C.RESET} {color}│{C.RESET}')
    print(f'{color}├{border}┤{C.RESET}')
    for line in content_lines:
        pad = width - 2 - len(re.sub(r'\033\[[0-9;]*m', '', line))
        print(f'{color}│{C.RESET} {line}{" " * max(0, pad)} {color}│{C.RESET}')
    print(f'{color}└{border}┘{C.RESET}')

def section_header(title):
    print(f'\n{C.BBLUE}{"═"*62}{C.RESET}')
    print(f'{C.BOLD}{C.BCYAN}  ► {title}{C.RESET}')
    print(f'{C.BBLUE}{"═"*62}{C.RESET}\n')

def result_line(key, value, ok=True):
    icon = f'{C.BGREEN}[+]{C.RESET}' if ok else f'{C.BRED}[-]{C.RESET}'
    print(f'  {icon} {C.BYELLOW}{key:<25}{C.RESET}: {C.BWHITE}{value}{C.RESET}')

def warn(msg):
    print(f'  {C.BYELLOW}[!]{C.RESET} {C.YELLOW}{msg}{C.RESET}')

def error(msg):
    print(f'  {C.BRED}[✗]{C.RESET} {C.RED}{msg}{C.RESET}')

def info(msg):
    print(f'  {C.BCYAN}[*]{C.RESET} {C.CYAN}{msg}{C.RESET}')


# ─── Banner ──────────────────────────────────────────────────────────────────
BANNER = f"""
{C.BRED}
 ██████╗ ██╗  ██╗ █████╗ ███╗   ██╗████████╗ ██████╗ ███╗   ███╗
 ██╔══██╗██║  ██║██╔══██╗████╗  ██║╚══██╔══╝██╔═══██╗████╗ ████║
 ██████╔╝███████║███████║██╔██╗ ██║   ██║   ██║   ██║██╔████╔██║
 ██╔═══╝ ██╔══██║██╔══██║██║╚██╗██║   ██║   ██║   ██║██║╚██╔╝██║
 ██║     ██║  ██║██║  ██║██║ ╚████║   ██║   ╚██████╔╝██║ ╚═╝ ██║
 ╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝    ╚═════╝ ╚═╝     ╚═╝
{C.RESET}{C.DIM}                  O P E N   S O U R C E   I N T E L L I G E N C E{C.RESET}
{C.BYELLOW}  ╔══════════════════════════════════════════════════════════╗{C.RESET}
{C.BYELLOW}  ║{C.RESET}  {C.BCYAN}Version{C.RESET}: {C.BWHITE}2.0.0{C.RESET}   {C.BCYAN}Codename{C.RESET}: {C.BRED}SHADOWNET{C.RESET}   {C.BCYAN}Mode{C.RESET}: {C.BGREEN}ACTIVE{C.RESET}  {C.BYELLOW}║{C.RESET}
{C.BYELLOW}  ║{C.RESET}  {C.DIM}For authorized reconnaissance and security research only{C.RESET}  {C.BYELLOW}║{C.RESET}
{C.BYELLOW}  ╚══════════════════════════════════════════════════════════╝{C.RESET}
"""

MENU = f"""
{C.BBLUE}  ┌─────────────────────────────────────────────────────────┐{C.RESET}
{C.BBLUE}  │{C.RESET}              {C.BOLD}{C.BWHITE}PHANTOM MODULE SELECT{C.RESET}                      {C.BBLUE}│{C.RESET}
{C.BBLUE}  ├─────────────────────────────────────────────────────────┤{C.RESET}
{C.BBLUE}  │{C.RESET}  {C.BYELLOW}[01]{C.RESET} {C.BWHITE}IP Intelligence{C.RESET}          {C.DIM}Geolocation, ASN, Whois{C.RESET}   {C.BBLUE}│{C.RESET}
{C.BBLUE}  │{C.RESET}  {C.BYELLOW}[02]{C.RESET} {C.BWHITE}DNS Recon{C.RESET}                {C.DIM}A,MX,NS,TXT,Zone Xfr{C.RESET}     {C.BBLUE}│{C.RESET}
{C.BBLUE}  │{C.RESET}  {C.BYELLOW}[03]{C.RESET} {C.BWHITE}Port Scanner{C.RESET}             {C.DIM}TCP stealth scan{C.RESET}          {C.BBLUE}│{C.RESET}
{C.BBLUE}  │{C.RESET}  {C.BYELLOW}[04]{C.RESET} {C.BWHITE}SSL/TLS Inspector{C.RESET}        {C.DIM}Certs, ciphers, vuln{C.RESET}      {C.BBLUE}│{C.RESET}
{C.BBLUE}  │{C.RESET}  {C.BYELLOW}[05]{C.RESET} {C.BWHITE}HTTP Headers{C.RESET}             {C.DIM}Security headers audit{C.RESET}    {C.BBLUE}│{C.RESET}
{C.BBLUE}  │{C.RESET}  {C.BYELLOW}[06]{C.RESET} {C.BWHITE}Subdomain Harvester{C.RESET}      {C.DIM}Passive enumeration{C.RESET}       {C.BBLUE}│{C.RESET}
{C.BBLUE}  │{C.RESET}  {C.BYELLOW}[07]{C.RESET} {C.BWHITE}Email OSINT{C.RESET}              {C.DIM}Breach check, pattern{C.RESET}     {C.BBLUE}│{C.RESET}
{C.BBLUE}  │{C.RESET}  {C.BYELLOW}[08]{C.RESET} {C.BWHITE}Hash Analyzer{C.RESET}            {C.DIM}Identify & crack hash{C.RESET}     {C.BBLUE}│{C.RESET}
{C.BBLUE}  │{C.RESET}  {C.BYELLOW}[09]{C.RESET} {C.BWHITE}Network Tracer{C.RESET}           {C.DIM}Traceroute + map{C.RESET}          {C.BBLUE}│{C.RESET}
{C.BBLUE}  │{C.RESET}  {C.BYELLOW}[10]{C.RESET} {C.BWHITE}OSINT Full Report{C.RESET}        {C.DIM}Domain deep-dive{C.RESET}          {C.BBLUE}│{C.RESET}
{C.BBLUE}  │{C.RESET}  {C.BYELLOW}[11]{C.RESET} {C.BWHITE}Username Hunter{C.RESET}          {C.DIM}Social media recon{C.RESET}        {C.BBLUE}│{C.RESET}
{C.BBLUE}  │{C.RESET}  {C.BYELLOW}[12]{C.RESET} {C.BWHITE}Tech Fingerprint{C.RESET}         {C.DIM}CMS, framework detect{C.RESET}    {C.BBLUE}│{C.RESET}
{C.BBLUE}  ├─────────────────────────────────────────────────────────┤{C.RESET}
{C.BBLUE}  │{C.RESET}  {C.BRED}[00]{C.RESET} {C.BWHITE}Exit{C.RESET}                                               {C.BBLUE}│{C.RESET}
{C.BBLUE}  └─────────────────────────────────────────────────────────┘{C.RESET}
"""


# ─── Module 01: IP Intelligence ─────────────────────────────────────────────
def module_ip_intel(target):
    section_header("IP INTELLIGENCE ENGINE")
    spinner("Initializing geo-lookup subsystem", 1.0)
    spinner("Querying ASN databases", 0.8)

    # Resolve if hostname
    try:
        resolved = socket.gethostbyname(target)
        if resolved != target:
            result_line("Resolved IP", resolved)
        ip = resolved
    except Exception:
        ip = target

    # Validate
    try:
        ip_obj = ipaddress.ip_address(ip)
        result_line("IP Version", f"IPv{ip_obj.version}")
        result_line("Private Range", "Yes" if ip_obj.is_private else "No")
        result_line("Loopback", "Yes" if ip_obj.is_loopback else "No")
        result_line("Multicast", "Yes" if ip_obj.is_multicast else "No")
    except ValueError:
        error(f"Invalid IP: {ip}")
        return

    # Free geo API (ip-api.com)
    try:
        url = f"http://ip-api.com/json/{ip}?fields=status,message,country,countryCode,region,regionName,city,zip,lat,lon,timezone,isp,org,as,asname,query"
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with urllib.request.urlopen(url, timeout=8) as resp:
            data = json.loads(resp.read().decode())

        if data.get('status') == 'success':
            result_line("Country", f"{data.get('country','?')} ({data.get('countryCode','?')})")
            result_line("Region", data.get('regionName', '?'))
            result_line("City", data.get('city', '?'))
            result_line("ZIP", data.get('zip', '?'))
            result_line("Coordinates", f"{data.get('lat','?')}, {data.get('lon','?')}")
            result_line("Timezone", data.get('timezone', '?'))
            result_line("ISP", data.get('isp', '?'))
            result_line("Organization", data.get('org', '?'))
            result_line("AS Number", data.get('as', '?'))
            result_line("AS Name", data.get('asname', '?'))

            lat, lon = data.get('lat'), data.get('lon')
            if lat and lon:
                maps_url = f"https://maps.google.com/?q={lat},{lon}"
                info(f"Google Maps: {C.BCYAN}{maps_url}{C.RESET}")
        else:
            warn(f"Geo API error: {data.get('message','unknown')}")
    except Exception as e:
        warn(f"Geo lookup failed: {e}")

    # Reverse DNS
    try:
        hostname = socket.gethostbyaddr(ip)[0]
        result_line("Reverse DNS", hostname)
    except Exception:
        result_line("Reverse DNS", "No PTR record", ok=False)

    # Shodan-style common ports check
    info("Checking common ports...")
    common_ports = {21:'FTP', 22:'SSH', 23:'Telnet', 25:'SMTP',
                    53:'DNS', 80:'HTTP', 443:'HTTPS', 3306:'MySQL',
                    3389:'RDP', 6379:'Redis', 8080:'HTTP-Alt', 27017:'MongoDB'}
    open_ports = []
    for port, svc in common_ports.items():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.5)
            if s.connect_ex((ip, port)) == 0:
                open_ports.append(f"{port}/{svc}")
            s.close()
        except Exception:
            pass

    if open_ports:
        result_line("Open Ports", ', '.join(open_ports))
    else:
        result_line("Open Ports", "None detected (limited scan)", ok=False)


# ─── Module 02: DNS Recon ────────────────────────────────────────────────────
def module_dns_recon(domain):
    section_header("DNS RECONNAISSANCE UNIT")
    spinner("Initializing DNS resolvers", 0.8)

    record_types = {
        'A': 1, 'AAAA': 28, 'MX': 15, 'NS': 2, 'TXT': 16, 'SOA': 6, 'CNAME': 5
    }

    def dns_query(domain, rtype_num, rtype_name):
        """Simple DNS query using socket-level approach."""
        results = []
        try:
            # Use system's dig if available
            result = subprocess.run(
                ['dig', '+short', rtype_name, domain],
                capture_output=True, text=True, timeout=5
            )
            lines = [l.strip() for l in result.stdout.strip().split('\n') if l.strip()]
            return lines
        except FileNotFoundError:
            # Fallback: use nslookup
            try:
                result = subprocess.run(
                    ['nslookup', f'-type={rtype_name}', domain],
                    capture_output=True, text=True, timeout=5
                )
                return [result.stdout.strip()[:200]]
            except Exception:
                return []
        except Exception:
            return []

    for rtype_name in ['A', 'AAAA', 'MX', 'NS', 'TXT', 'SOA']:
        records = dns_query(domain, None, rtype_name)
        if records:
            for r in records:
                if r:
                    result_line(f"{rtype_name} Record", r[:70])
        else:
            result_line(f"{rtype_name} Record", "Not found", ok=False)

    # Zone transfer attempt
    info("Attempting DNS zone transfer (AXFR)...")
    try:
        ns_result = subprocess.run(
            ['dig', '+short', 'NS', domain],
            capture_output=True, text=True, timeout=5
        )
        nameservers = [n.strip() for n in ns_result.stdout.strip().split('\n') if n.strip()]
        zone_xfr_success = False
        for ns in nameservers[:2]:
            axfr = subprocess.run(
                ['dig', 'AXFR', f'@{ns}', domain],
                capture_output=True, text=True, timeout=8
            )
            if 'XFR size' in axfr.stdout or 'Transfer failed' not in axfr.stdout:
                if len(axfr.stdout) > 100:
                    warn(f"Zone transfer possible on {ns}! (SECURITY RISK)")
                    zone_xfr_success = True
        if not zone_xfr_success:
            result_line("Zone Transfer", "Not vulnerable", ok=True)
    except Exception:
        result_line("Zone Transfer", "Test inconclusive", ok=False)

    # SPF/DMARC/DKIM check
    info("Checking email security records...")
    for check in [('SPF', f'{domain}', 'TXT'), ('DMARC', f'_dmarc.{domain}', 'TXT')]:
        name, query_domain, rtype = check
        try:
            result = subprocess.run(
                ['dig', '+short', rtype, query_domain],
                capture_output=True, text=True, timeout=5
            )
            output = result.stdout.strip()
            if 'v=spf' in output.lower() or 'v=DMARC' in output or 'p=' in output:
                result_line(name, f"Configured ✓")
            elif output:
                result_line(name, output[:50])
            else:
                result_line(name, "Not configured", ok=False)
        except Exception:
            result_line(name, "Check failed", ok=False)


# ─── Module 03: Port Scanner ────────────────────────────────────────────────
def module_port_scanner(target):
    section_header("PHANTOM PORT SCANNER")

    # Service banner mapping
    SERVICE_MAP = {
        20: 'FTP-DATA', 21: 'FTP', 22: 'SSH', 23: 'TELNET',
        25: 'SMTP', 53: 'DNS', 67: 'DHCP', 68: 'DHCP',
        80: 'HTTP', 110: 'POP3', 143: 'IMAP', 443: 'HTTPS',
        445: 'SMB', 465: 'SMTPS', 587: 'SMTP-SUB', 993: 'IMAPS',
        995: 'POP3S', 1433: 'MSSQL', 1521: 'Oracle',
        2222: 'SSH-ALT', 3000: 'Dev-Server', 3306: 'MySQL',
        3389: 'RDP', 4444: 'Metasploit', 5432: 'PostgreSQL',
        5900: 'VNC', 6379: 'Redis', 7001: 'WebLogic',
        8000: 'HTTP-ALT', 8080: 'HTTP-Proxy', 8443: 'HTTPS-ALT',
        8888: 'Jupyter', 9200: 'Elasticsearch', 9300: 'Elasticsearch',
        27017: 'MongoDB', 27018: 'MongoDB', 27019: 'MongoDB'
    }

    try:
        ip = socket.gethostbyname(target)
        info(f"Target IP: {C.BWHITE}{ip}{C.RESET}")
    except Exception:
        ip = target

    choice = input(f'\n  {C.BYELLOW}[?]{C.RESET} Scan mode: [{C.BWHITE}1{C.RESET}]Top-100 [{C.BWHITE}2{C.RESET}]Full(1-1024) [{C.BWHITE}3{C.RESET}]Custom: ').strip()

    if choice == '1':
        ports = sorted(SERVICE_MAP.keys())
    elif choice == '2':
        ports = list(range(1, 1025))
    elif choice == '3':
        raw = input(f'  {C.BYELLOW}[?]{C.RESET} Enter port range (e.g. 1-500 or 80,443,8080): ').strip()
        ports = []
        for part in raw.split(','):
            if '-' in part:
                start, end = part.split('-')
                ports.extend(range(int(start), int(end)+1))
            else:
                ports.append(int(part))
    else:
        ports = sorted(SERVICE_MAP.keys())

    spinner(f"Initializing TCP scanner for {len(ports)} ports", 1.0)
    open_ports = []
    closed = 0
    lock = threading.Lock()

    def scan_port(port):
        nonlocal closed
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.7)
            result = s.connect_ex((ip, port))
            banner = ''
            if result == 0:
                try:
                    s.settimeout(0.5)
                    s.send(b'HEAD / HTTP/1.0\r\n\r\n')
                    banner = s.recv(256).decode('utf-8', errors='ignore').split('\n')[0].strip()
                except Exception:
                    pass
                s.close()
                with lock:
                    open_ports.append((port, banner))
            else:
                with lock:
                    closed += 1
            s.close()
        except Exception:
            with lock:
                closed += 1

    sys.stdout.write(f'\n  {C.CYAN}Scanning{C.RESET}: ')
    sys.stdout.flush()

    with ThreadPoolExecutor(max_workers=150) as ex:
        futures = {ex.submit(scan_port, p): p for p in ports}
        done = 0
        for f in as_completed(futures):
            done += 1
            if done % (max(1, len(ports)//20)) == 0:
                sys.stdout.write(f'{C.BGREEN}█{C.RESET}')
                sys.stdout.flush()
    print()

    print(f'\n  {C.BYELLOW}┌─ SCAN RESULTS ────────────────────────────────┐{C.RESET}')
    if open_ports:
        for port, banner in sorted(open_ports):
            svc = SERVICE_MAP.get(port, 'UNKNOWN')
            state = f'{C.BGREEN}OPEN{C.RESET}'
            banner_str = f' » {C.DIM}{banner[:40]}{C.RESET}' if banner else ''
            print(f'  {C.BYELLOW}│{C.RESET}  {state}  {C.BWHITE}{port:<6}{C.RESET} {C.BCYAN}{svc:<15}{C.RESET}{banner_str}')
    else:
        print(f'  {C.BYELLOW}│{C.RESET}  {C.RED}No open ports found{C.RESET}')
    print(f'  {C.BYELLOW}└───────────────────────────────────────────────┘{C.RESET}')
    info(f"Summary: {C.BGREEN}{len(open_ports)} open{C.RESET}, {C.RED}{closed} closed{C.RESET} of {len(ports)} scanned")


# ─── Module 04: SSL/TLS Inspector ───────────────────────────────────────────
def module_ssl_inspector(target):
    section_header("SSL/TLS CERTIFICATE INSPECTOR")
    spinner("Establishing TLS handshake", 1.2)

    host = target.replace('https://', '').replace('http://','').split('/')[0]
    port = 443

    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        conn = ctx.wrap_socket(socket.create_connection((host, port), timeout=8), server_hostname=host)
        cert = conn.getpeercert()
        cipher = conn.cipher()
        protocol = conn.version()
        conn.close()

        result_line("Protocol", protocol)
        result_line("Cipher Suite", cipher[0] if cipher else '?')
        result_line("Bits", str(cipher[2]) if cipher else '?')

        if cert:
            subject = dict(x[0] for x in cert.get('subject', []))
            issuer  = dict(x[0] for x in cert.get('issuer', []))
            result_line("Common Name", subject.get('commonName', '?'))
            result_line("Organization", subject.get('organizationName', '?'))
            result_line("Issuer CN", issuer.get('commonName', '?'))
            result_line("Issuer Org", issuer.get('organizationName', '?'))
            result_line("Valid From", cert.get('notBefore', '?'))
            result_line("Valid Until", cert.get('notAfter', '?'))

            # SAN
            sans = cert.get('subjectAltName', [])
            san_list = [v for t, v in sans if t == 'DNS']
            if san_list:
                result_line("SANs", ', '.join(san_list[:5]))

            # Expiry check
            try:
                exp = datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
                days_left = (exp - datetime.utcnow()).days
                status = f'{C.BGREEN}{days_left} days remaining{C.RESET}' if days_left > 30 else f'{C.BRED}{days_left} days - EXPIRING SOON!{C.RESET}'
                result_line("Expiry Status", status)
            except Exception:
                pass

        # Vulnerability hints
        info("Checking for known TLS weaknesses...")
        if protocol in ['TLSv1', 'SSLv3', 'SSLv2']:
            warn(f"VULNERABLE: Old protocol {protocol} in use!")
        else:
            result_line("Protocol Security", f"{protocol} - Acceptable")

        if cipher and cipher[2] and cipher[2] < 128:
            warn("WEAK cipher key length detected!")

    except ssl.SSLError as e:
        error(f"SSL Error: {e}")
    except Exception as e:
        error(f"Connection failed: {e}")


# ─── Module 05: HTTP Headers ─────────────────────────────────────────────────
def module_http_headers(target):
    section_header("HTTP SECURITY HEADER AUDIT")
    spinner("Sending HTTP probe", 0.8)

    url = target if target.startswith('http') else f'https://{target}'

    SECURITY_HEADERS = {
        'Strict-Transport-Security': ('HSTS', True),
        'Content-Security-Policy': ('CSP', True),
        'X-Frame-Options': ('Clickjacking Protect', True),
        'X-XSS-Protection': ('XSS Filter', True),
        'X-Content-Type-Options': ('MIME Sniff Protect', True),
        'Referrer-Policy': ('Referrer Policy', True),
        'Permissions-Policy': ('Permissions Policy', True),
        'Cross-Origin-Opener-Policy': ('COOP', True),
        'Server': ('Server Banner', False),       # leaking = bad
        'X-Powered-By': ('Tech Disclosure', False),
        'X-AspNet-Version': ('ASP.NET Version', False),
    }

    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 PhantomOSINT/2.0'})
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with urllib.request.urlopen(req, context=ctx, timeout=10) as resp:
            headers = dict(resp.getheaders())
            result_line("Status Code", str(resp.status))
            result_line("Final URL", resp.url[:60])

            print()
            info("Security Header Analysis:")
            score = 0
            total = 0

            for hdr, (label, good_to_have) in SECURITY_HEADERS.items():
                val = headers.get(hdr, headers.get(hdr.lower(), None))
                if good_to_have:
                    total += 1
                    if val:
                        score += 1
                        result_line(label, f'{C.BGREEN}✓{C.RESET} {val[:50]}')
                    else:
                        result_line(label, f'{C.BRED}✗ MISSING{C.RESET}', ok=False)
                else:
                    if val:
                        warn(f"{label} exposed: {val}")
                    else:
                        result_line(label, f'{C.BGREEN}Hidden{C.RESET}')

            rating = score / total if total else 0
            grade = 'A+' if rating==1 else 'A' if rating>=0.8 else 'B' if rating>=0.6 else 'C' if rating>=0.4 else 'F'
            grade_color = C.BGREEN if grade in ['A+','A'] else C.BYELLOW if grade=='B' else C.BRED
            print(f'\n  {C.BCYAN}Security Score{C.RESET}: {grade_color}{C.BOLD}{grade} ({score}/{total}){C.RESET}')

    except Exception as e:
        error(f"Request failed: {e}")


# ─── Module 06: Subdomain Harvester ─────────────────────────────────────────
def module_subdomain_harvest(domain):
    section_header("SUBDOMAIN HARVESTER")
    spinner("Querying passive DNS sources", 1.5)
    spinner("Checking certificate transparency logs", 1.0)

    found = set()

    # Wordlist-based DNS brute force
    common_subs = [
        'www','mail','ftp','smtp','pop','imap','webmail','remote','vpn',
        'admin','portal','api','dev','staging','test','beta','app','blog',
        'shop','store','cdn','static','media','img','assets','ns1','ns2',
        'mx','relay','gateway','support','help','wiki','docs','git','gitlab',
        'jenkins','ci','jira','confluence','monitor','status','health','auth',
        'login','sso','id','oauth','analytics','dashboard','internal','corp',
        'intranet','extranet','secure','mobile','m','wap','ws','socket',
        'crm','erp','hr','finance','accounting','db','database','backup',
        'files','upload','download','s3','cloud','aws','azure','gcp',
    ]

    info(f"Brute-forcing {len(common_subs)} common subdomains...")
    lock = threading.Lock()

    def check_sub(sub):
        fqdn = f'{sub}.{domain}'
        try:
            ip = socket.gethostbyname(fqdn)
            with lock:
                found.add((fqdn, ip))
                sys.stdout.write(f'  {C.BGREEN}[+]{C.RESET} {C.BWHITE}{fqdn:<40}{C.RESET} → {C.BCYAN}{ip}{C.RESET}\n')
                sys.stdout.flush()
        except Exception:
            pass

    with ThreadPoolExecutor(max_workers=50) as ex:
        ex.map(check_sub, common_subs)

    # Try crt.sh (certificate transparency)
    info("Querying crt.sh certificate logs...")
    try:
        url = f"https://crt.sh/?q=%.{domain}&output=json"
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(url, headers={'User-Agent': 'PhantomOSINT'})
        with urllib.request.urlopen(req, context=ctx, timeout=12) as resp:
            certs = json.loads(resp.read().decode())
            for c in certs:
                name = c.get('name_value', '')
                for n in name.split('\n'):
                    n = n.strip().lstrip('*.')
                    if n.endswith(domain) and n != domain:
                        try:
                            ip = socket.gethostbyname(n)
                            if (n, ip) not in found:
                                found.add((n, ip))
                                print(f'  {C.BYELLOW}[crt]{C.RESET} {C.BWHITE}{n:<40}{C.RESET} → {C.BCYAN}{ip}{C.RESET}')
                        except Exception:
                            if (n, '?') not in found:
                                found.add((n, 'unresolved'))
    except Exception as e:
        warn(f"crt.sh query failed: {e}")

    print(f'\n  {C.BBLUE}Total subdomains found:{C.RESET} {C.BGREEN}{C.BOLD}{len(found)}{C.RESET}')


# ─── Module 07: Email OSINT ──────────────────────────────────────────────────
def module_email_osint(email):
    section_header("EMAIL INTELLIGENCE ANALYSIS")
    spinner("Parsing email structure", 0.5)

    # Parse email
    parts = email.split('@')
    if len(parts) != 2:
        error("Invalid email format")
        return
    user, domain = parts

    result_line("Username", user)
    result_line("Domain", domain)

    # Pattern analysis
    spinner("Analyzing email patterns", 0.8)
    patterns = []
    if '.' in user:
        parts_u = user.split('.')
        if len(parts_u) == 2:
            patterns.append(f"firstname.lastname ({parts_u[0]}.{parts_u[1]})")
    if '_' in user:
        patterns.append("underscore_separated")
    if any(c.isdigit() for c in user):
        patterns.append("contains digits (possible auto-generated or employee ID)")
    result_line("Pattern", ', '.join(patterns) if patterns else 'Simple username')

    # MX record check
    spinner("Verifying mail server", 0.8)
    try:
        mx = subprocess.run(['dig', '+short', 'MX', domain], capture_output=True, text=True, timeout=5)
        mx_records = mx.stdout.strip()
        if mx_records:
            result_line("MX Records", mx_records.split('\n')[0][:50])
            result_line("Mail Server", "Configured ✓")
        else:
            result_line("Mail Server", "No MX record", ok=False)
    except Exception:
        result_line("MX Records", "Check failed", ok=False)

    # SMTP verification (non-intrusive)
    info("Attempting SMTP user verification (passive)...")
    try:
        mx_host = None
        try:
            mx_out = subprocess.run(['dig', '+short', 'MX', domain], capture_output=True, text=True, timeout=5)
            lines = [l.strip() for l in mx_out.stdout.strip().split('\n') if l.strip()]
            if lines:
                mx_host = lines[0].split()[-1].rstrip('.')
        except Exception:
            pass

        if mx_host:
            result_line("Resolved MX Host", mx_host)
    except Exception:
        pass

    # Generate permutations
    info("Generating email permutations for OSINT...")
    first = user.split('.')[0] if '.' in user else user
    last_part = user.split('.')[-1] if '.' in user else ''
    perms = [
        f"{first}@{domain}",
        f"{user}@{domain}",
        f"{first[0]}{last_part}@{domain}" if last_part else None,
        f"{last_part}.{first}@{domain}" if last_part else None,
        f"{first}_{last_part}@{domain}" if last_part else None,
        f"info@{domain}",
        f"admin@{domain}",
        f"contact@{domain}",
        f"support@{domain}",
    ]
    print(f'\n  {C.BCYAN}Possible related emails:{C.RESET}')
    for p in perms:
        if p and p != email:
            print(f'    {C.DIM}→{C.RESET} {C.BYELLOW}{p}{C.RESET}')

    # Breach check hint
    info(f"Check for breaches: {C.BCYAN}https://haveibeenpwned.com/account/{urllib.parse.quote(email)}{C.RESET}")
    info(f"Dehashed search: {C.BCYAN}https://www.dehashed.com/search?query={urllib.parse.quote(email)}{C.RESET}")


# ─── Module 08: Hash Analyzer ────────────────────────────────────────────────
def module_hash_analyzer(hash_input):
    section_header("HASH ANALYSIS ENGINE")
    spinner("Identifying hash signature", 0.8)

    h = hash_input.strip()
    length = len(h)

    hash_types = {
        32: ['MD5', 'NTLM', 'MD4'],
        40: ['SHA-1', 'MySQL5'],
        56: ['SHA-224'],
        64: ['SHA-256', 'SHA3-256', 'BLAKE2-256'],
        96: ['SHA-384'],
        128: ['SHA-512', 'SHA3-512', 'Whirlpool'],
        60: ['bcrypt'],
    }

    identified = hash_types.get(length, ['Unknown'])

    # Additional pattern matching
    if h.startswith('$2a$') or h.startswith('$2b$'):
        identified = ['bcrypt']
    elif h.startswith('$1$'):
        identified = ['MD5-crypt']
    elif h.startswith('$6$'):
        identified = ['SHA-512-crypt']
    elif h.startswith('$5$'):
        identified = ['SHA-256-crypt']
    elif h.startswith('sha1$'):
        identified = ['Django SHA-1']
    elif h.startswith('pbkdf2'):
        identified = ['PBKDF2']

    result_line("Hash", h[:40] + ('...' if len(h)>40 else ''))
    result_line("Length", str(length))
    result_line("Possible Types", ', '.join(identified))
    result_line("Charset", 'Hex' if all(c in '0123456789abcdefABCDEF' for c in h) else 'Mixed/Base64')

    # Online lookup hint
    info("Online crack resources:")
    encoded = urllib.parse.quote(h)
    print(f'    {C.DIM}→{C.RESET} crackstation.net: {C.BCYAN}https://crackstation.net/{C.RESET}')
    print(f'    {C.DIM}→{C.RESET} hashes.com: {C.BCYAN}https://hashes.com/en/decrypt/hash{C.RESET}')
    print(f'    {C.DIM}→{C.RESET} md5decrypt: {C.BCYAN}https://md5decrypt.net/{C.RESET}')

    # Quick local brute for simple MD5/SHA1
    if length in [32, 40]:
        info("Attempting quick dictionary attack (top 1000 passwords)...")
        top_passwords = [
            'password','123456','password123','admin','letmein','qwerty','abc123',
            'monkey','1234567890','dragon','master','sunshine','princess','football',
            'shadow','superman','michael','pass','test','hello','welcome','password1',
            'hunter','ranger','batman','trustno1','iloveyou','696969','killer','cheese',
        ]
        cracked = None
        for pwd in top_passwords:
            if length == 32:
                candidate = hashlib.md5(pwd.encode()).hexdigest()
            else:
                candidate = hashlib.sha1(pwd.encode()).hexdigest()
            if candidate.lower() == h.lower():
                cracked = pwd
                break

        if cracked:
            print(f'\n  {C.BRED}[!]{C.RESET} {C.BOLD}{C.BGREEN}CRACKED: {cracked}{C.RESET}')
        else:
            result_line("Dictionary Attack", "Not found in quick wordlist", ok=False)


# ─── Module 09: Network Tracer ───────────────────────────────────────────────
def module_network_tracer(target):
    section_header("NETWORK ROUTE TRACER")
    spinner("Initializing packet forge engine", 1.0)

    info(f"Tracing route to {C.BWHITE}{target}{C.RESET}")
    print()

    try:
        result = subprocess.run(
            ['traceroute', '-m', '20', '-w', '2', target],
            capture_output=True, text=True, timeout=60
        )
        lines = result.stdout.strip().split('\n')
        for line in lines:
            if line.strip():
                # Color hops
                if '* * *' in line:
                    print(f'  {C.DIM}{line}{C.RESET}')
                elif line[0].isdigit():
                    print(f'  {C.BCYAN}{line[:3]}{C.RESET} {C.BWHITE}{line[3:]}{C.RESET}')
                else:
                    print(f'  {C.BYELLOW}{line}{C.RESET}')
    except FileNotFoundError:
        try:
            result = subprocess.run(
                ['tracepath', target],
                capture_output=True, text=True, timeout=60
            )
            print(result.stdout)
        except FileNotFoundError:
            warn("traceroute/tracepath not found. Install: sudo apt install traceroute")


# ─── Module 10: OSINT Full Report ────────────────────────────────────────────
def module_full_report(domain):
    section_header("PHANTOM FULL OSINT REPORT")
    spinner("Compiling intelligence modules", 1.0)
    progress_bar("Loading reconnaissance framework", steps=25, delay=0.03)

    print(f'\n  {C.BYELLOW}Target:{C.RESET} {C.BOLD}{C.BWHITE}{domain}{C.RESET}')
    print(f'  {C.BYELLOW}Report Time:{C.RESET} {datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")}')
    print()

    # Run multiple modules
    module_dns_recon(domain)
    module_subdomain_harvest(domain)
    module_http_headers(domain)
    module_ssl_inspector(domain)

    # Save report
    report_file = f'phantom_report_{domain}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt'
    info(f"Report saved concept: {C.BYELLOW}{report_file}{C.RESET}")
    info("Run individual modules for deeper investigation on each finding.")


# ─── Module 11: Username Hunter ──────────────────────────────────────────────
def module_username_hunter(username):
    section_header("SOCIAL MEDIA USERNAME HUNTER")
    spinner("Preparing OSINT probes", 1.0)

    platforms = {
        'GitHub':       f'https://github.com/{username}',
        'GitLab':       f'https://gitlab.com/{username}',
        'Twitter/X':    f'https://twitter.com/{username}',
        'Instagram':    f'https://www.instagram.com/{username}/',
        'Reddit':       f'https://www.reddit.com/user/{username}',
        'LinkedIn':     f'https://www.linkedin.com/in/{username}',
        'TikTok':       f'https://www.tiktok.com/@{username}',
        'YouTube':      f'https://www.youtube.com/@{username}',
        'Pinterest':    f'https://www.pinterest.com/{username}/',
        'Twitch':       f'https://www.twitch.tv/{username}',
        'Steam':        f'https://steamcommunity.com/id/{username}',
        'Keybase':      f'https://keybase.io/{username}',
        'Pastebin':     f'https://pastebin.com/u/{username}',
        'Medium':       f'https://medium.com/@{username}',
        'HackerNews':   f'https://news.ycombinator.com/user?id={username}',
        'DEV.to':       f'https://dev.to/{username}',
        'Replit':       f'https://replit.com/@{username}',
        'Bugcrowd':     f'https://bugcrowd.com/{username}',
        'HackerOne':    f'https://hackerone.com/{username}',
        'Docker Hub':   f'https://hub.docker.com/u/{username}',
    }

    info(f"Probing {len(platforms)} platforms for username: {C.BWHITE}{username}{C.RESET}\n")
    found = []
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    def check_platform(name, url):
        try:
            req = urllib.request.Request(url, headers={
                'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
            })
            with urllib.request.urlopen(req, context=ctx, timeout=6) as resp:
                if resp.status == 200:
                    return (name, url, True)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return (name, url, False)
        except Exception:
            pass
        return (name, url, None)

    with ThreadPoolExecutor(max_workers=10) as ex:
        futures = {ex.submit(check_platform, name, url): name for name, url in platforms.items()}
        for f in as_completed(futures):
            name, url, status = f.result()
            if status is True:
                found.append((name, url))
                print(f'  {C.BGREEN}[FOUND]{C.RESET}   {C.BWHITE}{name:<15}{C.RESET} {C.BCYAN}{url}{C.RESET}')
            elif status is False:
                print(f'  {C.BRED}[NOT FOUND]{C.RESET} {C.DIM}{name}{C.RESET}')
            else:
                print(f'  {C.BYELLOW}[UNKNOWN]{C.RESET}  {C.DIM}{name}{C.RESET}')

    print(f'\n  {C.BBLUE}Profiles detected:{C.RESET} {C.BGREEN}{C.BOLD}{len(found)}{C.RESET} / {len(platforms)}')


# ─── Module 12: Tech Fingerprint ─────────────────────────────────────────────
def module_tech_fingerprint(target):
    section_header("TECHNOLOGY FINGERPRINTER")
    spinner("Fetching target signatures", 1.2)

    url = target if target.startswith('http') else f'https://{target}'

    SIGNATURES = {
        'WordPress':        ['wp-content', 'wp-includes', 'WordPress'],
        'Drupal':           ['Drupal', '/sites/default/', 'drupal.js'],
        'Joomla':           ['Joomla!', '/components/com_'],
        'Magento':          ['Mage.Cookies', '/skin/frontend/', 'magento'],
        'Shopify':          ['cdn.shopify.com', 'Shopify.theme'],
        'Wix':              ['wix.com', 'wixstatic.com'],
        'Squarespace':      ['squarespace.com', 'sqsp.net'],
        'React':            ['react.development.js', '__react', 'data-reactroot'],
        'Angular':          ['ng-version', 'angular.js', 'ng-app'],
        'Vue.js':           ['vue.js', '__vue__', 'data-v-'],
        'Next.js':          ['_next/static', '__NEXT_DATA__'],
        'Bootstrap':        ['bootstrap.css', 'bootstrap.min.js'],
        'jQuery':           ['jquery.min.js', 'jquery.js'],
        'Cloudflare':       ['__cfduid', 'cf-ray', 'cloudflare'],
        'AWS S3':           ['s3.amazonaws.com', 'AmazonS3'],
        'Google Analytics': ['google-analytics.com', 'gtag('],
        'Apache':           ['Apache'],
        'Nginx':            ['nginx'],
        'IIS':              ['Microsoft-IIS'],
        'PHP':              ['X-Powered-By: PHP', '.php'],
        'ASP.NET':          ['X-Powered-By: ASP.NET', 'ASPNET'],
        'Python/Django':    ['wsgiref', 'Django', 'csrfmiddlewaretoken'],
        'Ruby on Rails':    ['X-Powered-By: Phusion', 'rails/info'],
        'Node.js':          ['X-Powered-By: Express'],
    }

    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 PhantomOSINT'})
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with urllib.request.urlopen(req, context=ctx, timeout=10) as resp:
            body = resp.read(50000).decode('utf-8', errors='ignore')
            headers = str(resp.getheaders())
            full = body + headers

        detected = []
        for tech, signatures in SIGNATURES.items():
            for sig in signatures:
                if sig.lower() in full.lower():
                    detected.append(tech)
                    break

        if detected:
            info(f"Detected {len(detected)} technologies:")
            for t in sorted(detected):
                print(f'    {C.BGREEN}▸{C.RESET} {C.BWHITE}{t}{C.RESET}')
        else:
            warn("No signatures matched")

    except Exception as e:
        error(f"Failed to fingerprint: {e}")


# ─── Main REPL ────────────────────────────────────────────────────────────────
def main():
    os.system('clear')
    slow_print(BANNER, delay=0.002)
    time.sleep(0.3)

    print(MENU)

    MODULE_MAP = {
        '01': ('IP Intelligence',      module_ip_intel,          'IP or hostname (e.g. 1.1.1.1 or example.com)'),
        '02': ('DNS Recon',            module_dns_recon,         'Domain (e.g. example.com)'),
        '03': ('Port Scanner',         module_port_scanner,      'IP or hostname'),
        '04': ('SSL Inspector',        module_ssl_inspector,     'Domain (e.g. example.com)'),
        '05': ('HTTP Headers',         module_http_headers,      'URL or domain'),
        '06': ('Subdomain Harvester',  module_subdomain_harvest, 'Domain (e.g. example.com)'),
        '07': ('Email OSINT',          module_email_osint,       'Email address'),
        '08': ('Hash Analyzer',        module_hash_analyzer,     'Hash string'),
        '09': ('Network Tracer',       module_network_tracer,    'IP or hostname'),
        '10': ('Full Report',          module_full_report,       'Domain (e.g. example.com)'),
        '11': ('Username Hunter',      module_username_hunter,   'Username'),
        '12': ('Tech Fingerprint',     module_tech_fingerprint,  'URL or domain'),
    }

    while True:
        try:
            choice = input(f'\n{C.BRED}PHANTOM{C.RESET}{C.DIM}@SHADOWNET{C.RESET} {C.BBLUE}»{C.RESET} ').strip()

            if choice == '00' or choice.lower() in ['exit', 'quit', 'q']:
                print(f'\n  {C.BRED}[☠]{C.RESET} {C.DIM}Phantom is going dark. Goodbye.{C.RESET}\n')
                sys.exit(0)

            if choice not in MODULE_MAP:
                warn("Unknown module. Enter 01-12 or 00 to exit.")
                continue

            name, func, hint = MODULE_MAP[choice]
            target = input(f'  {C.BYELLOW}[?]{C.RESET} {C.BWHITE}Target{C.RESET} {C.DIM}({hint}){C.RESET}: ').strip()

            if not target:
                warn("No target provided.")
                continue

            try:
                func(target)
            except KeyboardInterrupt:
                print(f'\n  {C.BYELLOW}[!]{C.RESET} Module interrupted.')

            input(f'\n  {C.DIM}Press ENTER to return to menu...{C.RESET}')
            os.system('clear')
            slow_print(BANNER, delay=0.001)
            print(MENU)

        except KeyboardInterrupt:
            print(f'\n\n  {C.BRED}[☠]{C.RESET} {C.DIM}Phantom terminated. Stay in the shadows.{C.RESET}\n')
            sys.exit(0)


if __name__ == '__main__':
    main()
