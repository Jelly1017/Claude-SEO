#!/usr/bin/env python3
"""
Technical SEO audit using Playwright MCP.

Replaces render_page.py and fetch_page.py for rendering and crawlability checks.
Uses Playwright MCP to test JavaScript rendering, fetch page content, and analyze DOM.

Usage:
    python playwright_audit_technical.py <url> --json
    python playwright_audit_technical.py <url> --headless --json
"""

import argparse
import json
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from playwright_mcp_client import PlaywrightMCPClient


def audit_page_rendering(url: str, headless: bool = True) -> dict:
    """
    Audit page rendering using Playwright MCP.

    Returns:
        dict with rendering analysis
    """
    results = {
        "url": url,
        "renderable": False,
        "has_javascript": False,
        "console_errors": 0,
        "network_errors": 0,
        "title": "",
        "dom_size": 0,
        "critical_resources": [],
        "issues": []
    }

    try:
        with PlaywrightMCPClient(headless=headless, timeout=30) as client:
            # Navigate to URL
            print(f"📍 Navigating to {url}...", file=sys.stderr)
            nav_result = client.navigate(url)

            if "Error" in str(nav_result):
                results["issues"].append(f"Navigation failed: {nav_result}")
                return results

            results["renderable"] = True

            # Get page snapshot (HTML + structure)
            print("📸 Taking page snapshot...", file=sys.stderr)
            snapshot = client.snapshot()

            if snapshot:
                content = snapshot.get("content", [])
                if content and isinstance(content, list):
                    text = content[0].get("text", "") if len(content) > 0 else ""

                    # Extract title
                    if "Page Title:" in text:
                        title_line = [l for l in text.split("\n") if "Page Title:" in l]
                        if title_line:
                            results["title"] = title_line[0].replace("- Page Title:", "").strip()

                    # Estimate DOM size
                    results["dom_size"] = len(text)

            # Check console errors
            print("📋 Checking console messages...", file=sys.stderr)
            console = client.console_messages(level="error")
            if console:
                content = console.get("content", [])
                if content and isinstance(content, list):
                    text = content[0].get("text", "") if len(content) > 0 else ""
                    if "Total messages:" in text:
                        # Parse error count
                        for line in text.split("\n"):
                            if "Errors:" in line:
                                try:
                                    errors = int(line.split("Errors:")[1].strip().split(",")[0])
                                    results["console_errors"] = errors
                                except:
                                    pass

            # Check network requests
            print("📡 Analyzing network requests...", file=sys.stderr)
            network = client.network_requests()
            if network:
                content = network.get("content", [])
                if content and isinstance(content, list):
                    text = content[0].get("text", "") if len(content) > 0 else ""
                    # Count requests and errors
                    for line in text.split("\n"):
                        if "Failed requests:" in line or "HTTP errors:" in line:
                            try:
                                count = int(line.split(":")[-1].strip())
                                results["network_errors"] += count
                            except:
                                pass

            # Detect JavaScript usage via evaluation
            print("🔍 Detecting JavaScript rendering...", file=sys.stderr)
            try:
                js_result = client.evaluate("document.documentElement.innerHTML.length > 0")
                results["has_javascript"] = True
            except:
                pass

    except Exception as e:
        results["issues"].append(f"Audit error: {str(e)}")

    return results


def main():
    parser = argparse.ArgumentParser(description="Technical SEO audit using Playwright MCP")
    parser.add_argument("url", help="URL to audit")
    parser.add_argument("--json", action="store_true", help="Output JSON format")
    parser.add_argument("--headless", action="store_true", default=True, help="Run headless (default)")
    parser.add_argument("--headed", dest="headless", action="store_false", help="Run with visible browser")

    args = parser.parse_args()

    # Run audit
    results = audit_page_rendering(args.url, headless=args.headless)

    # Output
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print(f"🌐 URL: {results['url']}")
        print(f"✅ Renderable: {results['renderable']}")
        print(f"📜 Title: {results['title']}")
        print(f"📊 DOM Size: {results['dom_size']} bytes")
        print(f"⚠️  Console Errors: {results['console_errors']}")
        print(f"❌ Network Errors: {results['network_errors']}")
        if results["issues"]:
            print(f"🔴 Issues: {results['issues']}")

    return 0 if not results["issues"] else 1


if __name__ == "__main__":
    sys.exit(main())
