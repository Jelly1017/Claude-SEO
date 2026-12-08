#!/usr/bin/env python3
"""
Playwright MCP Client for Claude-SEO

Provides a unified interface to call Playwright MCP tools over stdio.
Handles JSON-RPC communication and tool invocation.

Usage:
    client = PlaywrightMCPClient()
    result = client.navigate("https://example.com")
    screenshot = client.take_screenshot()
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional


class PlaywrightMCPClient:
    """Client for Playwright MCP server communication."""

    def __init__(self, headless: bool = True, timeout: int = 30):
        """
        Initialize the MCP client.

        Args:
            headless: Run browser in headless mode (default True)
            timeout: Command timeout in seconds (default 30)
        """
        self.headless = headless
        self.timeout = timeout
        self.message_id = 0
        self.process = None
        self._initialize()

    def _initialize(self):
        """Start the MCP server process."""
        args = ["npx", "@playwright/mcp@latest", "--caps", "vision"]
        if self.headless:
            args.append("--headless")

        self.process = subprocess.Popen(
            args,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )

    def _send_request(self, method: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Send a JSON-RPC request to the MCP server.

        Args:
            method: RPC method name
            params: Method parameters

        Returns:
            Parsed JSON response
        """
        self.message_id += 1
        request = {
            "jsonrpc": "2.0",
            "id": self.message_id,
            "method": method,
            "params": params or {}
        }

        self.process.stdin.write(json.dumps(request) + "\n")
        self.process.stdin.flush()

        # Read response
        response_line = self.process.stdout.readline()
        if not response_line:
            raise RuntimeError("MCP server closed")

        response = json.loads(response_line)

        if response.get("error"):
            raise RuntimeError(f"MCP error: {response['error'].get('message', 'Unknown error')}")

        return response.get("result", {})

    def navigate(self, url: str) -> Dict[str, Any]:
        """Navigate to a URL."""
        return self._send_request("tools/call", {
            "name": "browser_navigate",
            "arguments": {"url": url}
        })

    def take_screenshot(self, filename: Optional[str] = None) -> str:
        """
        Take a screenshot of the current page.

        Args:
            filename: Optional filename for the screenshot

        Returns:
            Path to the screenshot file
        """
        result = self._send_request("tools/call", {
            "name": "browser_take_screenshot",
            "arguments": {}
        })

        # Extract screenshot path from result
        content = result.get("content", [{}])[0]
        if content.get("type") == "image":
            # Save image if filename provided
            if filename:
                # TODO: Handle base64 or file reference
                pass

        # Return path from text content
        text = content.get("text", "")
        if ".png" in text:
            return text.split("(")[-1].rstrip(")")

        return ""

    def snapshot(self) -> Dict[str, Any]:
        """Get a full page snapshot (HTML + structure)."""
        return self._send_request("tools/call", {
            "name": "browser_snapshot",
            "arguments": {}
        })

    def find(self, text: str) -> Dict[str, Any]:
        """Find text on the page."""
        return self._send_request("tools/call", {
            "name": "browser_find",
            "arguments": {"text": text}
        })

    def console_messages(self, level: str = "info") -> Dict[str, Any]:
        """Get console messages."""
        return self._send_request("tools/call", {
            "name": "browser_console_messages",
            "arguments": {"level": level}
        })

    def network_requests(self) -> Dict[str, Any]:
        """Get network requests."""
        return self._send_request("tools/call", {
            "name": "browser_network_requests",
            "arguments": {}
        })

    def evaluate(self, script: str) -> Dict[str, Any]:
        """Execute JavaScript and return result."""
        return self._send_request("tools/call", {
            "name": "browser_evaluate",
            "arguments": {"script": script}
        })

    def wait_for(self, text: Optional[str] = None, time: float = 5) -> Dict[str, Any]:
        """Wait for text to appear or time to pass."""
        return self._send_request("tools/call", {
            "name": "browser_wait_for",
            "arguments": {
                "text": text,
                "time": min(time, 30)
            }
        })

    def close(self):
        """Close the browser and cleanup."""
        try:
            self._send_request("tools/call", {
                "name": "browser_close",
                "arguments": {}
            })
        except:
            pass

        if self.process:
            self.process.terminate()
            self.process.wait(timeout=5)

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


def main():
    """Test the client."""
    print("🎬 Testing Playwright MCP Client...\n")

    with PlaywrightMCPClient(headless=True) as client:
        try:
            # Navigate
            print("📍 Navigating to https://example.com...")
            nav_result = client.navigate("https://example.com")
            print(f"✅ Navigation result: {nav_result}\n")

            # Snapshot
            print("📸 Taking snapshot...")
            snap = client.snapshot()
            print(f"✅ Snapshot taken\n")

            # Find text
            print("🔍 Finding text...")
            found = client.find("Example Domain")
            print(f"✅ Find result: {found}\n")

            # Console
            print("📋 Getting console messages...")
            console = client.console_messages()
            print(f"✅ Console: {console}\n")

            print("✨ All tests passed!")

        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()
