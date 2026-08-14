from aplicaciones.nodo import Node

class LinkedList:
    """Estructura de Lista Enlazada Simple para el inventario de paquetes."""
    def __init__(self):
        self.head = None
        self._size = 0

    def append(self, data):
        new_node = Node(data)
        if not self.head:
            self.head = new_node
        else:
            curr = self.head
            while curr.next:
                curr = curr.next
            curr.next = new_node
        self._size += 1

    def find_by_id(self, item_id):
        curr = self.head
        while curr:
            if curr.data.get("id") == item_id:
                return curr.data
            curr = curr.next
        return None

    def remove_by_id(self, item_id):
        curr = self.head
        prev = None
        while curr:
            if curr.data.get("id") == item_id:
                if prev is None:
                    self.head = curr.next
                else:
                    prev.next = curr.next
                self._size -= 1
                return curr.data
            prev = curr
            curr = curr.next
        return None

    def to_list(self):
        items = []
        curr = self.head
        while curr:
            items.append(curr.data)
            curr = curr.next
        return items

    def is_empty(self):
        return self.head is None

    def __len__(self):
        return self._size