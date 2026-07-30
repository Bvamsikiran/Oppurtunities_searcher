import os
import logging
import asyncio
import threading
from typing import Callable, Any
try:
    from google.genai.errors import APIError
except ImportError:
    class APIError(Exception):
        pass

logger = logging.getLogger("KeyManager")

class AllKeysExhaustedError(Exception):
    pass

class KeyManager:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(KeyManager, cls).__new__(cls)
                cls._instance._init()
            return cls._instance

    def _init(self):
        self.keys = []
        self.current_index = 0
        self.async_lock = asyncio.Lock()
        self.logged_initial_use = False
        
        # Load keys
        # If GEMINI_API_KEY exists, it's first (backward compatibility)
        default_key = os.environ.get("GEMINI_API_KEY")
        if default_key and default_key.strip():
            self.keys.append(default_key.strip())
            
        # Check GEMINI_API_KEY_1, GEMINI_API_KEY_2, etc.
        for i in range(1, 20):
            key = os.environ.get(f"GEMINI_API_KEY_{i}")
            if key and key.strip():
                if key.strip() not in self.keys:
                    self.keys.append(key.strip())
            
        if not self.keys:
            logger.warning("No GEMINI_API_KEY environment variables found.")

    def _log_key_usage(self):
        if not self.logged_initial_use and self.keys:
            logger.info(f"Using Gemini key #{self.current_index + 1}")
            self.logged_initial_use = True

    async def execute_with_failover_async(self, request_fn: Callable[[str], Any]) -> Any:
        while True:
            current_key = None
            async with self.async_lock:
                if self.current_index >= len(self.keys):
                    raise AllKeysExhaustedError("All Gemini API keys have exhausted their quota.")
                current_key = self.keys[self.current_index]
                self._log_key_usage()
                
            try:
                # Execute the request with the current key
                return await request_fn(current_key)
            except Exception as e:
                error_str = str(e)
                if isinstance(e, APIError) or "429" in error_str or "RESOURCE_EXHAUSTED" in error_str or "QuotaExceeded" in error_str or "RateLimitExceeded" in error_str:
                    async with self.async_lock:
                        # Only increment if another thread hasn't already done it for this key
                        if self.current_index < len(self.keys) and self.keys[self.current_index] == current_key:
                            self.current_index += 1
                            if self.current_index < len(self.keys):
                                logger.info(f"Switching to Gemini key #{self.current_index + 1}")
                            else:
                                raise AllKeysExhaustedError("All Gemini API keys have exhausted their quota.")
                else:
                    # If it's another error, raise it
                    raise e
                    
    def execute_with_failover_sync(self, request_fn: Callable[[str], Any]) -> Any:
        while True:
            current_key = None
            with self._lock:
                if self.current_index >= len(self.keys):
                    raise AllKeysExhaustedError("All Gemini API keys have exhausted their quota.")
                current_key = self.keys[self.current_index]
                self._log_key_usage()
                
            try:
                # Execute the request with the current key
                return request_fn(current_key)
            except Exception as e:
                error_str = str(e)
                if isinstance(e, APIError) or "429" in error_str or "RESOURCE_EXHAUSTED" in error_str or "QuotaExceeded" in error_str or "RateLimitExceeded" in error_str:
                    with self._lock:
                        # Only increment if another thread hasn't already done it for this key
                        if self.current_index < len(self.keys) and self.keys[self.current_index] == current_key:
                            self.current_index += 1
                            if self.current_index < len(self.keys):
                                logger.info(f"Switching to Gemini key #{self.current_index + 1}")
                            else:
                                raise AllKeysExhaustedError("All Gemini API keys have exhausted their quota.")
                else:
                    # If it's another error, raise it
                    raise e

# Singleton instance
key_manager = KeyManager()
