"""Unit Test for Deliverable 5: MCP Client Connector & Browser Automation Fallback."""
from unittest.mock import patch, MagicMock
from src.mcp_server.client import BrowserAutomationMCPClient
from src.tools.fetch import PageFetcher


def test_mcp_client_offline_graceful():
    print("=" * 65)
    print("🧪 TESTING DELIVERABLE 5: MCP CLIENT CONNECTOR")
    print("=" * 65)

    # 1. Test offline resilience (no unhandled exception when peer is not running)
    print("1. Testing MCP Client offline resilience (peer server offline)...")
    client = BrowserAutomationMCPClient(endpoint_url="http://127.0.0.1:9999/sse", timeout=1.0)
    result = client.extract_page_data("https://spa-example.com/dynamic")
    assert result is None, "Should gracefully return None when peer is offline"
    print("   ✅ MCP Client handled offline peer server gracefully with zero crashes!")


def test_mcp_client_success_response():
    print("\n2. Testing MCP Client JSON-RPC response parsing (simulated peer tool)...")
    
    mock_mcp_response = {
        "jsonrpc": "2.0",
        "id": "vault9-req-1",
        "result": {
            "content": [
                {
                    "type": "text",
                    "text": "Rendered DOM Article Content: Deep research into quantum surface codes demonstrating threshold scaling across 100 logical qubits."
                }
            ]
        }
    }

    client = BrowserAutomationMCPClient(endpoint_url="http://localhost:8001")
    
    with patch("httpx.Client.post") as mock_post:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_mcp_response
        mock_post.return_value = mock_response

        extracted = client.extract_page_data("https://quantum-spa.io/surface-codes")
        assert extracted is not None, "Expected valid extracted content"
        assert "quantum surface codes" in extracted["content"]
        assert extracted["source_agent"] == "BrowserAutomationAgent"
        print(f"   ✅ Successfully invoked and parsed 'extract_page_data' tool from peer agent!")
        print(f"   Sample Extracted: '{extracted['content'][:75]}...'")


def test_page_fetcher_fallback_integration():
    print("\n3. Testing PageFetcher fallback integration...")

    mock_client = MagicMock()
    mock_client.extract_page_data.return_value = {
        "url": "https://react-spa.dev/article",
        "content": "Full article rendered by headless browser: Model Context Protocol enables cross-agent tool sharing.",
        "source_agent": "BrowserAutomationAgent"
    }

    # Simulate Trafilatura returning None (e.g. JS-only blank HTML shell)
    with patch("trafilatura.fetch_url", return_value="<html><div id='root'></div></html>"):
        with patch("trafilatura.extract", return_value=None):
            result = PageFetcher.fetch_url("https://react-spa.dev/article", mcp_client=mock_client)
            
            assert result is not None, "Fallback should return extracted data"
            assert result["extraction_method"] == "mcp_browser_automation"
            assert "Model Context Protocol" in result["content"]
            assert mock_client.extract_page_data.called
            print("   ✅ PageFetcher triggered Browser Automation MCP fallback when static fetch returned empty!")


def test_page_fetcher_static_fast_path():
    print("\n4. Testing PageFetcher fast path (static page succeeds)...")

    mock_client = MagicMock()
    static_content = "This is a detailed static article about distributed systems and raft consensus protocols." * 5

    with patch("trafilatura.fetch_url", return_value="<html><body><p>" + static_content + "</p></body></html>"):
        with patch("trafilatura.extract", return_value=static_content):
            result = PageFetcher.fetch_url("https://static-blog.org/raft", mcp_client=mock_client)
            
            assert result is not None
            assert result["extraction_method"] == "trafilatura_static"
            # Fallback should NOT be invoked if static fetch succeeds
            assert not mock_client.extract_page_data.called
            print("   ✅ PageFetcher used fast static path and avoided unnecessary MCP calls.")

    print("\n" + "=" * 65)
    print("🎉 ALL DELIVERABLE 5 MCP COLLABORATION TESTS PASSED!")
    print("=" * 65)


if __name__ == "__main__":
    test_mcp_client_offline_graceful()
    test_mcp_client_success_response()
    test_page_fetcher_fallback_integration()
    test_page_fetcher_static_fast_path()
