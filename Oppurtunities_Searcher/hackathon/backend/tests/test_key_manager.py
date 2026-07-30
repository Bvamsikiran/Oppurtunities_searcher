import os
import pytest
from unittest import mock
from app.services.ai.key_manager import KeyManager, AllKeysExhaustedError, APIError
import logging

# Ensure testing logs are captured
logging.basicConfig(level=logging.INFO)

@pytest.fixture
def mock_env(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    for i in range(1, 20):
        monkeypatch.delenv(f"GEMINI_API_KEY_{i}", raising=False)

def test_one_key(mock_env, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "key1")
    manager = KeyManager()
    manager._init()
    
    assert len(manager.keys) == 1
    assert manager.keys[0] == "key1"

def test_two_keys(mock_env, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY_1", "key1")
    monkeypatch.setenv("GEMINI_API_KEY_2", "key2")
    
    manager = KeyManager()
    manager._init()
    
    assert len(manager.keys) == 2
    assert manager.keys == ["key1", "key2"]

def test_failover_success(mock_env, monkeypatch, caplog):
    monkeypatch.setenv("GEMINI_API_KEY_1", "key1")
    monkeypatch.setenv("GEMINI_API_KEY_2", "key2")
    
    manager = KeyManager()
    manager._init()
    
    call_count = {"count": 0}
    
    def dummy_request(api_key):
        call_count["count"] += 1
        if api_key == "key1":
            raise APIError("429 RESOURCE_EXHAUSTED")
        return f"success with {api_key}"
        
    with caplog.at_level(logging.INFO):
        result = manager.execute_with_failover_sync(dummy_request)
        
    assert result == "success with key2"
    assert call_count["count"] == 2
    
    # Verify logs
    log_messages = [record.message for record in caplog.records]
    assert "Using Gemini key #1 exhausted." in log_messages
    assert "Switching to Gemini key #2" in log_messages
    
    # Check no key value appears in logs
    assert not any("key1" in msg for msg in log_messages)
    assert not any("key2" in msg for msg in log_messages)

def test_all_keys_exhausted(mock_env, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY_1", "key1")
    monkeypatch.setenv("GEMINI_API_KEY_2", "key2")
    
    manager = KeyManager()
    manager._init()
    
    def dummy_request(api_key):
        raise APIError("429 RESOURCE_EXHAUSTED")
        
    with pytest.raises(AllKeysExhaustedError) as exc_info:
        manager.execute_with_failover_sync(dummy_request)
        
    assert "All Gemini API keys have exhausted their quota." in str(exc_info.value)
