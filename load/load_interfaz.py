import os
import math
from PyQt5 import uic
from PyQt5.QtWidgets import (
    QMainWindow, QMessageBox, QTableWidgetItem, 
    QGraphicsScene, QGraphicsLineItem
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPen, QBrush, QColor, QFont, QPixmap

from aplicaciones.lista_enlazada import LinkedList
from aplicaciones.cola import LinkedQueue
from aplicaciones.graph import Graph


class LoadInterfaz(QMainWindow):
    def __init__(self):
        super().__init__()
        # Cargar archivo de interfaz (.ui)
        uic.loadUi("ui/interfaz_logistica.ui", self)

        # -----------------------------------------------------------------
        # CARGA DEL LOGO (assets/logo.png)
        # -----------------------------------------------------------------
        # Construye la ruta de manera relativa a la ubicación del script
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ruta_logo = os.path.join(base_dir, "assets", "logo.jpeg")
        
        pixmap = QPixmap(ruta_logo)
        if not pixmap.isNull():
            self.lblLogo.setPixmap(pixmap)
            self.lblLogo.setStyleSheet("border: none;")  # Remueve el marco punteado
        else:
            print(f"Aviso: No se encontró la imagen del logo en {ruta_logo}")

        # -----------------------------------------------------------------
        # INSTANCIAS DE LAS ESTRUCTURAS DE DATOS
        # -----------------------------------------------------------------
        self.inventario = LinkedList()
        self.cola_despacho = LinkedQueue()
        self.grafo = Graph()

        # Configurar lienzo interactivo para el Grafo
        self.scene = QGraphicsScene()
        self.graphicsView.setScene(self.scene)

        # Vincular botones y eventos
        self._setup_connections()

        # Datos de prueba para iniciar la aplicación
        self._cargar_datos_iniciales()
        self._actualizar_todo()

    def _setup_connections(self):
        """Conecta los eventos de la interfaz gráfica con las funciones del sistema."""
        # Menú de Navegación Principal
        self.btnIrInventario.clicked.connect(lambda: self.tabWidget.setCurrentIndex(1))
        self.btnIrDespacho.clicked.connect(lambda: self.tabWidget.setCurrentIndex(2))
        self.btnIrRutas.clicked.connect(lambda: self.tabWidget.setCurrentIndex(3))

        # Módulo de Inventario
        self.btnGuardarPaquete.clicked.connect(self.guardar_paquete)
        self.btnBuscarPaquete.clicked.connect(self.buscar_paquete)
        self.btnEliminarPaquete.clicked.connect(self.eliminar_paquete)
        self.btnTransferirACola.clicked.connect(self.transferir_a_cola)

        # Módulo de Despacho
        self.btnDespachar.clicked.connect(self.despachar_paquete)
        self.btnVerFrente.clicked.connect(self.ver_frente)

        # Módulo de Red de Rutas
        self.btnAgregarCiudad.clicked.connect(self.agregar_ciudad)
        self.btnEliminarCiudad.clicked.connect(self.eliminar_ciudad)
        self.btnConectar.clicked.connect(self.conectar_ciudades)
        self.btnEliminarRuta.clicked.connect(self.eliminar_carretera)
        self.btnLimpiarGrafo.clicked.connect(self.limpiar_red)

    def _cargar_datos_iniciales(self):
        """Carga datos iniciales de prueba para facilitar la evaluación."""
        # Ciudades semilla
        for c in ["LEÓN", "QUERÉTARO", "CDMX", "GUADALAJARA"]:
            self.grafo.add_vertex(c)
        self.grafo.add_edge("LEÓN", "QUERÉTARO")
        self.grafo.add_edge("QUERÉTARO", "CDMX")
        self.grafo.add_edge("LEÓN", "GUADALAJARA")

        # Paquetes semilla en inventario
        self.inventario.append({"id": "PKG-101", "destinatario": "Juan Pérez", "peso": "5.5", "destino": "LEÓN"})
        self.inventario.append({"id": "PKG-102", "destinatario": "María Gómez", "peso": "2.0", "destino": "QUERÉTARO"})

    def _actualizar_todo(self):
        """Sincroniza todos los componentes visuales con el estado actual del backend."""
        self._actualizar_combos()
        self._actualizar_tabla_inventario()
        self._actualizar_tabla_cola()
        self._actualizar_representaciones_grafo()
        self._redibujar_mapa()
        
        # Barra de Estado Global
        self.lblGlobalStatus.setText(
            f"Estado Global: Paquetes en Bodega: {len(self.inventario)} | "
            f"En Cola: {len(self.cola_despacho)} | Ciudades en Red: {len(self.grafo.vertices)}"
        )

    def _actualizar_combos(self):
        """Actualiza los desplegables desplegando las ciudades registradas."""
        ciudades = self.grafo.vertices
        for combo in [self.cmbCiudadDestino, self.cmbEliminarCiudad, self.cmbOrigen, self.cmbDestino]:
            combo.clear()
            combo.addItems(ciudades)

    # =========================================================================
    # MÓDULO 1: INVENTARIO (LISTA ENLAZADA)
    # =========================================================================
    def guardar_paquete(self):
        pid = self.txtIDPaquete.text().strip().upper()
        dest = self.txtDestinatario.text().strip()
        peso = self.txtPeso.text().strip()
        ciudad = self.cmbCiudadDestino.currentText()

        if not pid or not dest or not peso:
            QMessageBox.warning(self, "Campos Vacíos", "Por favor complete todos los datos del paquete.")
            return

        if self.inventario.find_by_id(pid):
            QMessageBox.warning(self, "ID Duplicado", f"El ID '{pid}' ya existe en el inventario.")
            return

        self.inventario.append({"id": pid, "destinatario": dest, "peso": peso, "destino": ciudad})
        self.txtIDPaquete.clear()
        self.txtDestinatario.clear()
        self.txtPeso.clear()
        self._actualizar_todo()
        QMessageBox.information(self, "Éxito", f"Paquete {pid} registrado correctamente.")

    def buscar_paquete(self):
        pid = self.txtIDPaquete.text().strip().upper()
        if not pid:
            QMessageBox.warning(self, "Campo Vacío", "Ingrese un ID de paquete a buscar.")
            return

        paquete = self.inventario.find_by_id(pid)
        if paquete:
            QMessageBox.information(
                self, "Paquete Encontrado", 
                f"ID: {paquete['id']}\n"
                f"Destinatario: {paquete['destinatario']}\n"
                f"Peso: {paquete['peso']} kg\n"
                f"Destino: {paquete['destino']}"
            )
        else:
            QMessageBox.warning(self, "No Encontrado", f"No se encontró el paquete con ID '{pid}'.")

    def eliminar_paquete(self):
        pid = self.txtIDPaquete.text().strip().upper()
        if not pid:
            QMessageBox.warning(self, "Campo Vacío", "Ingrese el ID del paquete a eliminar.")
            return

        removed = self.inventario.remove_by_id(pid)
        if removed:
            self._actualizar_todo()
            QMessageBox.information(self, "Eliminado", f"Paquete {pid} removido de la bodega.")
        else:
            QMessageBox.warning(self, "Error", f"No existe el paquete {pid} en el inventario.")

    def transferir_a_cola(self):
        row = self.tblInventario.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Selección Requerida", "Seleccione una fila en la tabla de inventario.")
            return

        pid = self.tblInventario.item(row, 0).text()
        paquete = self.inventario.remove_by_id(pid)
        if paquete:
            self.cola_despacho.enqueue(paquete)
            self._actualizar_todo()
            QMessageBox.information(self, "Transferido", f"Paquete {pid} movido a la manga de embarque.")

    def _actualizar_tabla_inventario(self):
        items = self.inventario.to_list()
        self.tblInventario.setRowCount(len(items))
        for row, p in enumerate(items):
            self.tblInventario.setItem(row, 0, QTableWidgetItem(p["id"]))
            self.tblInventario.setItem(row, 1, QTableWidgetItem(p["destinatario"]))
            self.tblInventario.setItem(row, 2, QTableWidgetItem(str(p["peso"])))
            self.tblInventario.setItem(row, 3, QTableWidgetItem(p["destino"]))

    # =========================================================================
    # MÓDULO 2: DESPACHO (COLA FIFO)
    # =========================================================================
    def despachar_paquete(self):
        if self.cola_despacho.is_empty():
            QMessageBox.warning(self, "Manga Vacía", "No hay paquetes pendientes por despachar.")
            return

        despachado = self.cola_despacho.dequeue()
        self._actualizar_todo()
        QMessageBox.information(
            self, "🚚 Paquete Despachado", 
            f"El paquete {despachado['id']} ha sido despachado a la unidad con destino a {despachado['destino']}."
        )

    def ver_frente(self):
        frente = self.cola_despacho.peek()
        if frente:
            self.lblFrontInfo.setText(
                f"Próximo a salir -> ID: {frente['id']} | Destinatario: {frente['destinatario']} | "
                f"Destino: {frente['destino']} | Peso: {frente['peso']} kg"
            )
        else:
            self.lblFrontInfo.setText("La cola está vacía.")

    def _actualizar_tabla_cola(self):
        items = self.cola_despacho.to_list()
        self.tblCola.setRowCount(len(items))
        for row, p in enumerate(items):
            self.tblCola.setItem(row, 0, QTableWidgetItem(f"#{row + 1}"))
            self.tblCola.setItem(row, 1, QTableWidgetItem(p["id"]))
            self.tblCola.setItem(row, 2, QTableWidgetItem(p["destinatario"]))
            self.tblCola.setItem(row, 3, QTableWidgetItem(str(p["peso"])))
            self.tblCola.setItem(row, 4, QTableWidgetItem(p["destino"]))
        self.ver_frente()

    # =========================================================================
    # MÓDULO 3: RED DE RUTAS (GRAFO NO DIRIGIDO)
    # =========================================================================
    def agregar_ciudad(self):
        ciudad = self.txtNuevaCiudad.text().strip().upper()
        if not ciudad:
            QMessageBox.warning(self, "Campo Vacío", "Ingrese el nombre de la ciudad.")
            return

        if self.grafo.add_vertex(ciudad):
            self.txtNuevaCiudad.clear()
            self._actualizar_todo()
        else:
            QMessageBox.warning(self, "Error", "La ciudad ya se encuentra en la red.")

    def eliminar_ciudad(self):
        ciudad = self.cmbEliminarCiudad.currentText()
        if not ciudad:
            return

        if self.grafo.remove_vertex(ciudad):
            self._actualizar_todo()

    def conectar_ciudades(self):
        u = self.cmbOrigen.currentText()
        v = self.cmbDestino.currentText()

        if not u or not v:
            return

        if u == v:
            QMessageBox.warning(self, "Conexión Inválida", "No puede conectar una ciudad consigo misma.")
            return

        if self.grafo.add_edge(u, v):
            self._actualizar_todo()
        else:
            QMessageBox.warning(self, "Aviso", f"La carretera entre {u} y {v} ya existe.")

    def eliminar_carretera(self):
        u = self.cmbOrigen.currentText()
        v = self.cmbDestino.currentText()

        if not u or not v:
            return

        if self.grafo.remove_edge(u, v):
            self._actualizar_todo()

    def limpiar_red(self):
        self.grafo.clear()
        self._actualizar_todo()

    def _actualizar_representaciones_grafo(self):
        verts = self.grafo.vertices
        n = len(verts)

        # 1. Matriz de Adyacencia
        self.tblMatriz.setRowCount(n)
        self.tblMatriz.setColumnCount(n)
        self.tblMatriz.setHorizontalHeaderLabels(verts)
        self.tblMatriz.setVerticalHeaderLabels(verts)

        for i in range(n):
            for j in range(n):
                val = str(self.grafo.adj_matrix[i][j])
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignCenter)
                self.tblMatriz.setItem(i, j, item)

        # 2. Lista de Adyacencia
        text = ""
        for v, vecinos in self.grafo.get_adjacency_list().items():
            text += f"📍 {v} --> {', '.join(vecinos) if vecinos else 'Sin conexiones'}\n"
        self.txtListaAdyacencia.setText(text)

        # 3. Lista de Arcos
        arcos = self.grafo.get_edges()
        self.tblArcos.setRowCount(len(arcos))
        for row, (u, v) in enumerate(arcos):
            self.tblArcos.setItem(row, 0, QTableWidgetItem(u))
            self.tblArcos.setItem(row, 1, QTableWidgetItem(v))

    def _redibujar_mapa(self):
        """Dibuja dinámicamente los nodos y carreteras en la QGraphicsView."""
        self.scene.clear()
        verts = self.grafo.vertices
        n = len(verts)
        if n == 0:
            return

        # Radio del círculo de distribución y coordenadas del centro
        radius = 160
        center_x, center_y = 250, 220
        node_positions = {}

        # 1. Calcular posiciones en círculo
        for i, v in enumerate(verts):
            angle = 2 * math.pi * i / n
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            node_positions[v] = (x, y)

        # 2. Dibujar Aristas (Líneas de carreteras)
        pen_edge = QPen(QColor("#7f8c8d"), 3)
        for u, v in self.grafo.get_edges():
            x1, y1 = node_positions[u]
            x2, y2 = node_positions[v]
            self.scene.addLine(x1, y1, x2, y2, pen_edge)

        # 3. Dibujar Vértices (Nodos más grandes y Etiquetas por encima)
        node_size = 50  # Tamaño del diámetro del nodo
        r = node_size / 2

        pen_node = QPen(QColor("#1f618d"), 2)
        brush_node = QBrush(QColor("#3498db"))

        for v, (x, y) in node_positions.items():
            # Dibujar el círculo azul centrado en (x, y)
            self.scene.addEllipse(x - r, y - r, node_size, node_size, pen_node, brush_node)

            # Dibujar el texto del nombre de la ciudad
            text_item = self.scene.addText(v)
            text_item.setFont(QFont("Arial", 10, QFont.Bold))
            text_item.setDefaultTextColor(QColor("#2c3e50"))

            # Centrar el texto justo arriba del nodo
            text_rect = text_item.boundingRect()
            text_item.setPos(x - (text_rect.width() / 2), y - r - text_rect.height() - 2)