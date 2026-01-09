import time
from typing import List, Callable, Optional
from queue import Queue
from threading import Thread
from .generator import MarketDataGenerator


class DataStream:
    
    def __init__(self, generator: MarketDataGenerator):
        self.generator = generator
        self.data_queue = Queue()
        self.is_streaming = False
        self.stream_thread: Optional[Thread] = None
        
    def start_stream(self, symbols: List[str], interval: float = 1.0, callback: Optional[Callable] = None):
        if self.is_streaming:
            return
        
        self.is_streaming = True
        
        def stream_worker():
            while self.is_streaming:
                for symbol in symbols:
                    if not self.is_streaming:
                        break
                    
                    tick = self.generator.generate_next_tick(symbol)
                    self.data_queue.put(tick)
                    
                    if callback:
                        callback(tick)
                
                time.sleep(interval)
        
        self.stream_thread = Thread(target=stream_worker, daemon=True)
        self.stream_thread.start()
    
    def stop_stream(self):
        self.is_streaming = False
        if self.stream_thread:
            self.stream_thread.join(timeout=2)
    
    def get_tick(self, timeout: Optional[float] = None) -> dict:
        return self.data_queue.get(timeout=timeout)
    
    def has_data(self) -> bool:
        return not self.data_queue.empty()
