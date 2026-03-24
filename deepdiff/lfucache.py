"""
LFU cache Written by Shane Wang
https://medium.com/@epicshane/a-python-implementation-of-lfu-least-frequently-used-cache-with-o-1-time-complexity-e16b34a3c49b
https://github.com/luxigner/lfu_cache
Modified by Sep Dehpour
"""
from collections import defaultdict
from threading import Lock
from statistics import mean
from deepdiff.helper import not_found, dict_, SetOrdered

class CacheNode:

    def __init__(self, key, report_type, value, freq_node, pre, nxt):
        self.key = key
        if report_type:
            self.content = defaultdict(SetOrdered)
            self.content[report_type].add(value)
        else:
            self.content = value
        self.freq_node = freq_node
        self.pre = pre
        self.nxt = nxt

    def free_myself(self):
        pass

class FreqNode:

    def __init__(self, freq, pre, nxt):
        self.freq = freq
        self.pre = pre
        self.nxt = nxt
        self.cache_head = None
        self.cache_tail = None

    def count_caches(self):
        pass

    def remove(self):
        pass

    def pop_head_cache(self):
        pass

    def append_cache_to_tail(self, cache_node):
        pass

    def insert_after_me(self, freq_node):
        pass

    def insert_before_me(self, freq_node):
        pass

class LFUCache:

    def __init__(self, capacity):
        self.cache = dict_()
        if capacity <= 0:
            raise ValueError('Capacity of LFUCache needs to be positive.')
        self.capacity = capacity
        self.freq_link_head = None
        self.lock = Lock()

    def get(self, key):
        pass

    def set(self, key, report_type=None, value=None):
        pass

    def __contains__(self, key):
        return key in self.cache

    def move_forward(self, cache_node, freq_node):
        pass

    def dump_cache(self):
        pass

    def create_cache_node(self, key, report_type, value):
        pass

    def get_sorted_cache_keys(self):
        pass

    def get_average_frequency(self):
        pass

class DummyLFU:

    def __init__(self, *args, **kwargs):
        pass
    set = __init__
    get = __init__

    def __contains__(self, key):
        return False