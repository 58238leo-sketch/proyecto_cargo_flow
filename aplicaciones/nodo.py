class Node:
    """Nodo genérico para estructuras enlazadas (Listas, Pilas y Colas)."""
    def __init__(self, data):
        self.data = data
        self.next = None