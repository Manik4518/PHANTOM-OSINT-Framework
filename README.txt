
╔══════════════════════════════════════════════════════════════╗
║           PHANTOM — OSINT Intelligence Framework             ║
║                   Version 2.0  |  SHADOWNET                 ║
╚══════════════════════════════════════════════════════════════╝

DESCRIPTION
───────────
Phantom is a terminal-based OSINT (Open Source Intelligence) framework
built for Kali Linux. It provides 12 intelligence modules covering
network reconnaissance, domain analysis, user tracking, and more.
All using pure Python3 with zero external pip dependencies.

REQUIREMENTS
────────────
  • Kali Linux (tested on 2023.x+)
  • Python 3.8+
  • dig / dnsutils   (sudo apt install dnsutils)
  • traceroute       (sudo apt install traceroute)
  • whois            (sudo apt install whois)

QUICK SETUP
───────────
  1.  cd phantom_osint/
  2.  chmod +x setup.sh
  3.  sudo bash setup.sh
  4.  phantom           ← runs from anywhere after setup

MANUAL RUN (no setup)
──────────────────────
  python3 phantom.py

MODULES
───────
  [01] IP Intelligence     → Geolocation, ASN, ISP, reverse DNS,
                             quick port check via ip-api.com

  [02] DNS Reconnaissance  → A, AAAA, MX, NS, TXT, SOA records
                             Zone transfer test, SPF/DMARC check

  [03] Port Scanner        → Multi-threaded TCP scanner
                             Top-100 / 1-1024 / Custom range
                             Service banner grabbing

  [04] SSL/TLS Inspector   → Certificate chain details, SANs,
                             cipher strength, expiry check,
                             protocol vulnerability hints

  [05] HTTP Header Audit   → Security header scoring (A-F grade)
                             CSP, HSTS, X-Frame, CORS, and more

  [06] Subdomain Harvester → Wordlist brute-force + crt.sh CT logs
                             Concurrent DNS resolution

  [07] Email OSINT         → Pattern analysis, MX verification,
                             permutation generation, breach links

  [08] Hash Analyzer       → 25+ hash type identification,
                             quick dictionary attack (MD5/SHA1),
                             crack resource links

  [09] Network Tracer      → Visual traceroute with hop coloring

  [10] Full OSINT Report   → Automated multi-module deep-dive
                             for a target domain

  [11] Username Hunter     → 20 platform social media checker
                             (GitHub, Twitter, Reddit, HackerOne...)

  [12] Tech Fingerprinter  → CMS, framework, CDN, analytics
                             detection (30+ signatures)

LEGAL DISCLAIMER
────────────────
  This tool is for authorized security testing and educational
  purposes only. Only use against systems you own or have explicit
  written permission to test. Unauthorized scanning is illegal
  in most jurisdictions. The authors accept no liability.

AUTHOR
──────
  PhantomCore Security Research
  For: Kali Linux / Debian-based systems
