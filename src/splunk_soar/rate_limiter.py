"""
Rate limiting utilities for SOAR API client.
"""

import time
import threading


class RateLimiter:
    """
    Thread-safe rate limiter using token bucket algorithm.
    """
    
    def __init__(self, calls_per_second: float = 10.0):
        """
        Initialize rate limiter.
        
        Args:
            calls_per_second (float): Maximum number of API calls per second.
        """
        self.calls_per_second = calls_per_second
        self.min_interval = 1.0 / calls_per_second if calls_per_second > 0 else 0
        self.last_call = 0
        self.lock = threading.Lock()
    
    def wait(self):
        """
        Wait if necessary to respect rate limit.
        """
        if self.calls_per_second <= 0:
            return  # No rate limiting
        
        with self.lock:
            current_time = time.time()
            elapsed = current_time - self.last_call
            
            if elapsed < self.min_interval:
                sleep_time = self.min_interval - elapsed
                time.sleep(sleep_time)
            
            self.last_call = time.time()
