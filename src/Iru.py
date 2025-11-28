from typing import Optional

class Node:
    def __init__(self, key: tuple[int, int], value: int):
        self.data = (key, value)
        self.next: Optional[Node] = None
        self.prev: Optional[Node] = None


class DoublyLinkedList:
    def __init__(self):
        self.head: Optional[Node] = None
        self.tail: Optional[Node] = None

    def push(self, key: tuple[int, int], value: int):
        new_node = Node(key, value)
        new_node.next = self.head
        if self.head:
            self.head.prev = new_node
        else:
            self.tail = new_node
        self.head = new_node
        return new_node

    def remove(self, node: Node):
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        node.prev = None
        node.next = None

    def move_to_front(self, node: Node):
        if node != self.head:
            self.remove(node)
            node.next = self.head
            if self.head:
                self.head.prev = node
            self.head = node

    def remove_last(self):
        if self.tail:
            last = self.tail
            self.remove(last)
            return last
        return None


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.size = 0
        self._cache: dict[tuple[int, int], Node] = {}
        self._list = DoublyLinkedList()
        self._stat = {
            'capacity': capacity,
            'max_size': 0,
            'get_hits': 0, 
            'get_misses': 0, 
            'put_hits': 0, 
            'put_misses': 0,
            'clear_indexes': 0,
        }

    def get(self, key: tuple[int, int]) -> int:
        if key in self._cache:
            node = self._cache[key]
            self._list.move_to_front(node)
            self._stat['get_hits'] += 1
            return node.data[1]
        self._stat['get_misses'] += 1
        return -1

    def put(self, key: tuple[int, int], value: int):
        if key in self._cache:
            node = self._cache[key]
            node.data = (key, value)
            self._list.move_to_front(node)
            self._stat['put_hits'] += 1
        else:
            if len(self._cache) >= self.capacity:
                last = self._list.remove_last()
                if last:
                    del self._cache[last.data[0]]
                    self.size -= 1
            new_node = self._list.push(key, value)
            self._cache[key] = new_node
            self.size += 1
            self._stat['put_misses'] += 1
            if self.size > self._stat['max_size']:
                self._stat['max_size'] = self.size

    def clear_cache_by_index(self, index: int):
        keys_to_remove = [key for key in self._cache if index >= key[0] and index <= key[1]]
        self._stat['clear_indexes'] += len(keys_to_remove)
        for key in keys_to_remove:
            node = self._cache.pop(key)
            self._list.remove(node)
            self.size -= 1

    def stat(self):
        return self._stat


def test():
    lru = LRUCache(2)
    lru.put((1,100), 100)
    lru.put((2,50), 50)
    assert lru.get((1,100)) == 100
    lru.put((3,30), 30)
    assert lru.get((2,50)) == -1
    lru.put((4,10), 40)
    assert lru.get((1,100)) == -1
    assert lru.get((3,30)) == 30
    assert lru.get((4,10)) == 40
    print("All tests passed.")
    print("Stats:", lru.stat())


def test_2():
    lru = LRUCache(10)
    lru.put((0,10), 10)
    lru.put((11,20), 20)
    lru.put((21,30), 30)
    lru.clear_cache_by_index(5)
    assert lru.get((0,10)) == -1
    assert lru.get((11,20)) == 20
    lru.clear_cache_by_index(15)
    assert lru.get((11,20)) == -1
    assert lru.get((21,30)) == 30
    print("All tests passed.")
    print("Stats:", lru.stat())


if __name__ == "__main__":
    test()
    test_2()