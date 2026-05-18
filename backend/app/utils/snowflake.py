import time
import threading


class SnowflakeIDGenerator:
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, worker_id=1, datacenter_id=1):
        if hasattr(self, '_initialized') and self._initialized:
            return
        
        self.worker_id = worker_id
        self.datacenter_id = datacenter_id
        self.sequence = 0
        self.last_timestamp = -1
        
        self.twepoch = 1288834974657
        
        self.worker_id_bits = 5
        self.datacenter_id_bits = 5
        self.sequence_bits = 12
        
        self.max_worker_id = -1 ^ (-1 << self.worker_id_bits)
        self.max_datacenter_id = -1 ^ (-1 << self.datacenter_id_bits)
        self.max_sequence = -1 ^ (-1 << self.sequence_bits)
        
        self.worker_id_shift = self.sequence_bits
        self.datacenter_id_shift = self.sequence_bits + self.worker_id_bits
        self.timestamp_left_shift = self.sequence_bits + self.worker_id_bits + self.datacenter_id_bits
        
        if self.worker_id > self.max_worker_id or self.worker_id < 0:
            raise ValueError(f'worker_id must be between 0 and {self.max_worker_id}')
        
        if self.datacenter_id > self.max_datacenter_id or self.datacenter_id < 0:
            raise ValueError(f'datacenter_id must be between 0 and {self.max_datacenter_id}')
        
        self._initialized = True
        self._gen_lock = threading.Lock()
    
    def _current_millis(self):
        return int(time.time() * 1000)
    
    def _wait_next_millis(self, last_timestamp):
        timestamp = self._current_millis()
        while timestamp <= last_timestamp:
            timestamp = self._current_millis()
        return timestamp
    
    def generate_id(self):
        with self._gen_lock:
            timestamp = self._current_millis()
            
            if timestamp < self.last_timestamp:
                raise Exception(f'Clock moved backwards. Refusing to generate id for {self.last_timestamp - timestamp} milliseconds')
            
            if timestamp == self.last_timestamp:
                self.sequence = (self.sequence + 1) & self.max_sequence
                if self.sequence == 0:
                    timestamp = self._wait_next_millis(self.last_timestamp)
            else:
                self.sequence = 0
            
            self.last_timestamp = timestamp
            
            return ((timestamp - self.twepoch) << self.timestamp_left_shift) | \
                   (self.datacenter_id << self.datacenter_id_shift) | \
                   (self.worker_id << self.worker_id_shift) | \
                   self.sequence


_id_generator = None
_generator_lock = threading.Lock()


def get_id_generator():
    global _id_generator
    if _id_generator is None:
        with _generator_lock:
            if _id_generator is None:
                _id_generator = SnowflakeIDGenerator(worker_id=1, datacenter_id=1)
    return _id_generator


def generate_distributed_id():
    return get_id_generator().generate_id()


if __name__ == '__main__':
    gen = SnowflakeIDGenerator()
    
    ids = set()
    for i in range(10000):
        id_ = gen.generate_id()
        if id_ in ids:
            print(f'重复ID: {id_}')
            break
        ids.add(id_)
    
    print(f'生成了 {len(ids)} 个唯一ID')
    print(f'示例ID: {list(ids)[:5]}')
