class Graph:
    """Estructura de Grafo No Dirigido para la red de rutas."""
    def __init__(self):
        self.vertices = []
        self.adj_matrix = []

    def add_vertex(self, label):
        label = label.strip().upper()
        if not label or label in self.vertices:
            return False
        self.vertices.append(label)
        for row in self.adj_matrix:
            row.append(0)
        self.adj_matrix.append([0] * len(self.vertices))
        return True

    def remove_vertex(self, label):
        label = label.strip().upper()
        if label not in self.vertices:
            return False
        idx = self.vertices.index(label)
        self.vertices.pop(idx)
        self.adj_matrix.pop(idx)
        for row in self.adj_matrix:
            row.pop(idx)
        return True

    def add_edge(self, u, v):
        u, v = u.strip().upper(), v.strip().upper()
        if u in self.vertices and v in self.vertices and u != v:
            i, j = self.vertices.index(u), self.vertices.index(v)
            self.adj_matrix[i][j] = 1
            self.adj_matrix[j][i] = 1
            return True
        return False

    def remove_edge(self, u, v):
        u, v = u.strip().upper(), v.strip().upper()
        if u in self.vertices and v in self.vertices:
            i, j = self.vertices.index(u), self.vertices.index(v)
            self.adj_matrix[i][j] = 0
            self.adj_matrix[j][i] = 0
            return True
        return False

    def clear(self):
        self.vertices.clear()
        self.adj_matrix.clear()

    def get_edges(self):
        edges = []
        n = len(self.vertices)
        for i in range(n):
            for j in range(i + 1, n):
                if self.adj_matrix[i][j] == 1:
                    edges.append((self.vertices[i], self.vertices[j]))
        return edges

    def get_adjacency_list(self):
        adj_list = {}
        for i, v in enumerate(self.vertices):
            neighbors = [self.vertices[j] for j in range(len(self.vertices)) if self.adj_matrix[i][j] == 1]
            adj_list[v] = neighbors
        return adj_list