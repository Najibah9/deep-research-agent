"""Module 4 (M4) API Verification Test for Vault 9."""
from unittest.mock import patch
from fastapi.testclient import TestClient
from src.api.main import app, tasks_db

client = TestClient(app)


def test_serve_html_ui():
    print("1. Testing GET / (Vault 9 Black Glass Frontend)...")
    response = client.get("/")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    assert "VAULT" in response.text and "9" in response.text
    print("   ✅ GET / successfully serves the Vault 9 Black Glass UI!")


def test_serve_cat_logo():
    print("\n2. Testing GET /cat.png (Pixel Cat Mascot)...")
    response = client.get("/cat.png")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    assert response.headers["content-type"] == "image/png"
    print("   ✅ GET /cat.png successfully serves the pixel cat image!")


def test_health_endpoint():
    print("\n3. Testing GET /health...")
    response = client.get("/health")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "vault-9-agent"
    print(f"   ✅ GET /health passed: {data}")


def test_submit_and_get_report():
    print("\n4. Testing POST /research and GET /report/{id}...")
    
    with patch("src.api.main.run_agent_in_background") as mock_worker:
        payload = {"topic": "Autonomous Agentic AI Architectures"}
        response = client.post("/research", json=payload)
        assert response.status_code == 202, f"Expected 202, got {response.status_code}"
        data = response.json()
        task_id = data["task_id"]
        assert data["status"] == "queued"
        print(f"   ✅ POST /research passed. Assigned Task ID: {task_id}")

        # Simulate task completion in database
        tasks_db[task_id].update({
            "status": "completed",
            "sub_questions": ["Architecture overview", "Evaluation"],
            "final_report": "# Vault 9 Intelligence Briefing\n\nGrounded content with citation [^1].",
            "sources": [{"url": "https://example.com", "title": "Example"}],
            "elapsed_seconds": 12.5
        })

        # Test GET /report/{task_id}
        rep_resp = client.get(f"/report/{task_id}")
        assert rep_resp.status_code == 200
        rep_data = rep_resp.json()
        assert rep_data["status"] == "completed"
        assert len(rep_data["sources"]) == 1
        assert "Vault 9" in rep_data["final_report"]
        print(f"   ✅ GET /report/{task_id} passed: Retrieved completed briefing.")


def test_invalid_task_404():
    print("\n5. Testing GET /report/invalid-uuid (Negative test)...")
    response = client.get("/report/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404, f"Expected 404, got {response.status_code}"
    print("   ✅ 404 Not Found returned correctly for unknown task.")


def main():
    print("=" * 60)
    print("🧪 TESTING VAULT 9: FASTAPI & BLACK GLASS UI ENDPOINTS")
    print("=" * 60)
    test_serve_html_ui()
    test_serve_cat_logo()
    test_health_endpoint()
    test_submit_and_get_report()
    test_invalid_task_404()
    print("\n" + "=" * 60)
    print("🎉 ALL VAULT 9 ENDPOINTS & LOGO TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    main()
