"""Module 5 (M5): MCP Client Connector for Peer Agent Collaboration.

Consumes the Browser Automation Agent's 'extract_page_data' tool
to render and scrape JavaScript-heavy web pages when standard HTTP parsers fail.
Complies with RiSE Capstone Deliverable 5 (Cross-Agent Interoperability).
"""
import os
import json
import logging
from typing import Optional, Dict, Any
import httpx

from src.config import BROWSER_AGENT_MCP_URL, BROWSER_AGENT_ENABLED

logger = logging.getLogger("vault9.mcp_client")


class BrowserAutomationMCPClient:
    """
    Client connector that interfaces with an external Browser Automation Agent's
    FastMCP / MCP server to extract DOM text from dynamic JavaScript websites.
    """

    def __init__(self, endpoint_url: str = BROWSER_AGENT_MCP_URL, timeout: float = 8.0):
        self.endpoint_url = endpoint_url.rstrip("/")
        self.timeout = timeout
        self.enabled = BROWSER_AGENT_ENABLED

    def extract_page_data(self, url: str) -> Optional[Dict[str, str]]:
        """
        Calls the peer Browser Automation agent's 'extract_page_data' tool.
        Returns extracted article content dict {"url": url, "content": text} or None.
        Guaranteed to never raise an unhandled exception to protect pipeline resilience.
        """
        if not self.enabled:
            return None

        # Format 1: Standard MCP JSON-RPC 2.0 tool invocation
        json_rpc_payload = {
            "jsonrpc": "2.0",
            "id": "vault9-req-1",
            "method": "tools/call",
            "params": {
                "name": "extract_page_data",
                "arguments": {
                    "url": url,
                    "wait_for_js": True
                }
            }
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                # Attempt JSON-RPC tool invocation
                response = client.post(
                    f"{self.endpoint_url}/tools/call",
                    json=json_rpc_payload,
                    headers={"Content-Type": "application/json"}
                )

                if response.status_code == 200:
                    data = response.json()
                    # Parse standard MCP result structure: content list of text objects
                    result = data.get("result", {})
                    content_list = result.get("content", [])
                    extracted_text = ""
                    for item in content_list:
                        if isinstance(item, dict) and item.get("type") == "text":
                            extracted_text += item.get("text", "")
                    
                    if not extracted_text and isinstance(result, str):
                        extracted_text = result

                    if extracted_text and len(extracted_text.strip()) >= 50:
                        logger.info(f"[MCP Client] Successfully extracted {len(extracted_text)} chars from {url} via Browser Agent.")
                        return {
                            "url": url,
                            "content": extracted_text.strip(),
                            "source_agent": "BrowserAutomationAgent"
                        }

        except httpx.ConnectError:
            # Expected if peer agent server is not actively running on port 8001
            logger.debug(f"[MCP Client] Peer Browser Agent at {self.endpoint_url} is offline. Continuing with primary pipeline.")
        except httpx.TimeoutException:
            logger.warning(f"[MCP Client] Timeout connecting to Browser Agent for {url}.")
        except Exception as e:
            logger.warning(f"[MCP Client] Error calling Browser Agent: {e}")

        return None
