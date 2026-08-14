from aplicaciones.nodo import Node

class LinkedQueue:
    """Estructura de Cola Dinámica (FIFO) para el despacho de mercancía."""
    def __init__(self):
        self.front = None
        self.rear = None
        self._size = 0

    def enqueue(self, data):
        new_node = Node(data)
        if self.is_empty():
            self.front = new_node
            self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node
        self._size += 1

    def dequeue(self):
        if self.is_empty():
            raise IndexError("dequeue from empty queue")
        removed = self.front.data
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self._size -= 1
        return removed

    def peek(self):
        if self.is_empty():
            return None
        return self.front.data

    def is_empty(self):
        return self.front is None

    def to_list(self):
        items = []
        curr = self.front
        while curr:
            items.append(curr.data)
            curr = curr.next
        return items

    def __len__(self):
        return self._size