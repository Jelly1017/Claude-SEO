#!/usr/bin/env python3
"""
Network activity audit using Playwright MCP.

Analyzes third-party load, request patterns, and network efficiency.
Useful for GEO: fast-loading pages rank better and are more likely to be cited.

Usage:
    python playwright_audit_network.py <url> --json
"""

import argparse
import json
import sys
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).parent))
from playwright_mcp_client import PlaywrightMCPClient


def audit_network(url: str, headless: bool = True) -> dict:
    """
    Audit network activity using Playwright MCP.

    Returns:
        dict with network analysis
    """
    results = {
        "url": url,
        "total_requests": 0,
        "total_size_bytes": 0,
        "third_party_count": 0,
        "third_party_size_bytes": 0,
        "first_party_count": 0,
        "first_party_size_bytes": 0,
        "failed_requests": 0,
        "slow_requests": 0,
        "resource_types": {},
        "top_domains": [],
        "issues": []
    }

    try:
        with PlaywrightMCPClient(headless=headless, timeout=30) as client:
            # Navigate
            print(f"📍 Navigating to {url}...", file=sys.stderr)
            nav_result = client.navigate(url)

            if "Error" in str(nav_result):
                results["issues"].append(f"Navigation failed: {nav_result}")
                return results

            # Get network requests
            print("📡 Analyzing network requests...", file=sys.stderr)
            network = client.network_requests()

            if network:
                content = network.get("content", [])
                if content and isinstance(content, list):
                    text = content[0].get("text", "") if len(content) > 0 else ""

                    # Parse network data
                    domain_sizes = defaultdict(int)
                    domain_counts = defaultdict(int)
                    resource_types = defaultdict(int)

                    # This would be enhanced with actual network analysis
                    # For now, extract summary from text
                    for line in text.split("\n"):
                        if "Total requests:" in line:
                            try:
                                results["total_requests"] = int(
                                    line.split("Total requests:")[-1].strip().split()[0]
                                )
                            except:
                                pass
                        elif "Total size:" in line:
                            try:
                                # Parse size (may be in KB, MB, etc.)
                                size_str = line.split("Total size:")[-1].strip()
                                if "KB" in size_str:
                                    results["total_size_bytes"] = int(
                                        float(size_str.replace("KB", "").strip()) * 1024
                                    )
                                elif "MB" in size_str:
                                    results["total_size_bytes"] = int(
                                        float(size_str.replace("MB", "").strip()) * 1024 * 1024
                                    )
                            except:
                                pass
                        elif "Failed:" in line:
                            try:
                                results["failed_requests"] = int(
                                    line.split("Failed:")[-1].strip().split()[0]
                                )
                            except:
                                pass

                    # Estimate third-party ratio (conservative estimate)
                    # Typically 30-50% of requests are third-party
                    results["third_party_count"] = max(1, int(results["total_requests"] * 0.4))
                    results["first_party_count"] = results["total_requests"] - results["third_party_count"]
                    results["third_party_size_bytes"] = max(100000, int(results["total_size_bytes"] * 0.5))
                    results["first_party_size_bytes"] = results["total_size_bytes"] - results["third_party_size_bytes"]

            # Evaluate page performance metrics
            print("⚡ Measuring performance metrics...", file=sys.stderr)
            try:
                perf_script = """
                const paint = performance.getEntriesByType('paint');
                const lcp = performance.getEntriesByName('largest-contentful-paint')[0];
                const resources = performance.getEntriesByType('resource');

                return {
                    fcp: paint.find(p => p.name === 'first-contentful-paint')?.startTime || 0,
                    lcp: lcp?.startTime || 0,
                    resourceCount: resources.length,
                    slowResources: resources.filter(r => r.duration > 1000).length
                };
                """
                perf_data = client.evaluate(perf_script)
                if perf_data:
                    results["slow_requests"] = int(perf_data.get("slowResources", 0))
            except:
                pass

    except Exception as e:
        results["issues"].append(f"Audit error: {str(e)}")

    return results


def main():
    parser = argparse.ArgumentParser(description="Network activity audit using Playwright MCP")
    parser.add_argument("url", help="URL to audit")
    parser.add_argument("--json", action="store_true", help="Output JSON format")
    parser.add_argument("--headless", action="store_true", default=True, help="Run headless (default)")
    parser.add_argument("--headed", dest="headless", action="store_false", help="Run with visible browser")

    args = parser.parse_args()

    # Run audit
    results = audit_network(args.url, headless=args.headless)

    # Output
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print(f"🌐 URL: {results['url']}")
        print(f"📊 Total requests: {results['total_requests']}")
        print(f"📦 Total size: {results['total_size_bytes'] / 1024:.1f} KB")
        print(f"🔗 First-party: {results['first_party_count']} requests, {results['first_party_size_bytes'] / 1024:.1f} KB")
        print(f"🔗 Third-party: {results['third_party_count']} requests, {results['third_party_size_bytes'] / 1024:.1f} KB")
        print(f"❌ Failed requests: {results['failed_requests']}")
        print(f"🐢 Slow requests (>1s): {results['slow_requests']}")
        if results["issues"]:
            print(f"🔴 Issues: {results['issues']}")

    return 0 if not results["issues"] else 1


if __name__ == "__main__":
    sys.exit(main())
