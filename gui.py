import sys
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (
    QApplication,
    QGraphicsPolygonItem,
    QGraphicsScene,
    QGraphicsView,
    QLabel
)
import shaped_cusp2 as sc
import snappy, regina
from sage.all import real, imag
boom_boom = ["#4d86a5","#cf0bf1","#12e2f1","#3e517a","#98da1f","#fc9f5b","#d60b2d","#c3c4e9","#9cc76d","#2dffdf"]
palette = boom_boom
WIDTH = 1200
HEIGHT = 800

def resizeCusp(cusp):
    """
    Given a ShapedCusp object, find the translation and scale needed to make it fit
    nicely on a canvas of WIDTH x HEIGHT
    """
    tris = cusp.triangles
    max_imag, min_imag, max_real, min_real = 0,0,0,0
    for tri in tris:
        for v in tri.vertices:
            vi, vr = imag(v), real(v)
            if vi < min_imag:
                min_imag = vi 
            if vi > max_imag:
                max_imag = vi 
            if vr < min_real:
                min_real = vr 
            if vr > max_real:
                max_real = vr 
    padding = 30 #pixels
    midpoint = ((max_real + min_real)/2, (max_imag + min_imag)/2)
    scalar = (min(WIDTH, HEIGHT)-padding) / max(max_real - min_real, max_imag - min_imag)
    return midpoint, scalar


class CuspTriangle(QGraphicsPolygonItem):

    def __init__(self, triangle, points, default_color, hover_color, tet_label):
        # triangle is a Triangle object from cusp_shape2.py
        # Convert a list of (x, y) tuples into a QPolygonF
        polygon = QPolygonF([QPointF(x, y) for x, y in points])
        super().__init__(polygon)

        self.triangle = triangle
        self.default_brush = QBrush(QColor(default_color))
        self.hover_brush = QBrush(QColor(hover_color))
        self.tet_label = tet_label

        self.setBrush(self.default_brush)
        self.setPen(QPen(Qt.black, 2))
        self.setAcceptHoverEvents(True)

    def hoverEnterEvent(self, event):
        self.setBrush(self.hover_brush)
        self.tet_label.setPlainText(f'Tetrahedron: {self.triangle.tet}')
        super().hoverEnterEvent(event)


    def hoverLeaveEvent(self, event):
        self.setBrush(self.default_brush)
        super().hoverLeaveEvent(event)


class MainWindow(QGraphicsView):

    def __init__(self, iso_sig, boundary_component):
        super().__init__()
        self.setWindowTitle(f'{iso_sig} Cusp Triangulation')
        self.resize(WIDTH, HEIGHT)

        M = snappy.Manifold(iso_sig)
        T = regina.Triangulation3(M)
        shapes = M.tetrahedra_shapes(part='rect')
        cusp = sc.ShapedCusp(T, boundary_component, shapes)
        (midx, midy), scalar = resizeCusp(cusp)

        # Enable anti-aliasing for smooth diagonal triangle edges
        self.setRenderHint(QPainter.Antialiasing)

        # Create the scene and lock its coordinate space to match the window
        self.scene = QGraphicsScene(0, 0, WIDTH, HEIGHT)
        self.setScene(self.scene)

        # label for showing triangle data
        tet_label = self.scene.addText("Tetrahedron: ")
        tet_label.setPos(25, 20)

        # Instantiate and add each triangle to the scene
        for tri in cusp.triangles:
            vs = [((real(v) - midx) * scalar + WIDTH/2, (imag(v) - midy) * scalar + HEIGHT/2) for v in tri.vertices]
            ht = CuspTriangle(tri, vs, palette[tri.tet], 'blue', tet_label)
            self.scene.addItem(ht)
        

def draw(iso_sig, boundary_component=0):
    if not QApplication.instance():
        app = QApplication(sys.argv)
    else:
        app = QApplication.instance()
    window = MainWindow(iso_sig, boundary_component)
    window.show()
    sys.exit(app.exec())  





