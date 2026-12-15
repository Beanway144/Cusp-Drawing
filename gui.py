import sys
from PySide6.QtCore import QPointF, QLineF, Qt, QObject, Signal, Slot
from PySide6.QtGui import QBrush, QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (
    QApplication,
    QGraphicsPolygonItem,
    QGraphicsLineItem,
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

# If edge mode is on, then edges are highlighted. Goal: retriangulate in edge mode
# Press space to toggle edge mode on and off.
edge_mode = False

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
        self.edge_mode = edge_mode

        self.setBrush(self.default_brush)
        self.setPen(QPen(Qt.black, 2))
        self.setAcceptHoverEvents(True)

    def hoverEnterEvent(self, event):
        if not edge_mode:
            self.setBrush(self.hover_brush)
            self.tet_label.setPlainText(f'Tetrahedron: {self.triangle.tet} (vertex {self.triangle.vertex_in_tet})')
            super().hoverEnterEvent(event)


    def hoverLeaveEvent(self, event):
        self.setBrush(self.default_brush)
        if not edge_mode:
            self.tet_label.setPlainText(f'Tetrahedron: ')
        super().hoverLeaveEvent(event)


class CuspEdge(QGraphicsLineItem):
    def __init__(self, points, index, tet_label):
        # index is the index of the edge in link.edges()
        [(x1, y1), (x2, y2)] = points
        line = QLineF(x1, y1, x2, y2)
        super().__init__(line)
        self.idle_pen = QPen(QColor("black"))
        self.idle_pen.setWidth(1)
        self.default_pen = QPen(QColor("black"))
        self.default_pen.setWidth(3)
        self.hover_pen = QPen(QColor("#38b2ff"))
        self.hover_pen.setWidth(5)
        self.index = index
        self.tet_label = tet_label
        
        self.setPen(self.idle_pen)
        self.setAcceptHoverEvents(True)
        

    def turnOffEdges(self):
        self.setPen(self.idle_pen)
    def turnOnEdges(self):
        self.setPen(self.default_pen)

    def hoverEnterEvent(self, event):
        if edge_mode:
            self.setPen(self.hover_pen)
            self.tet_label.setPlainText(f'Edge: {self.index}')
            super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self.setPen(self.idle_pen)
        if edge_mode:
            self.setPen(self.default_pen)
            self.tet_label.setPlainText(f'Edge: ')
        super().hoverLeaveEvent(event)
    
    def mousePressEvent(self, event):
        if edge_mode:
            scene = self.scene()
            if scene:
                views = scene.views()
                if views:
                    view = views[0]
                    view.retriangulate23(self.index)


class MainWindow(QGraphicsView):

    def __init__(self, T, boundary_component):
        super().__init__()
        self.setWindowTitle(f'{T.isoSig()} Cusp Triangulation')
        self.resize(WIDTH, HEIGHT)
        self.three_dimensional_triangulation = T
        self.boundary_component = boundary_component

        # Triangulation setup
        M = snappy.Manifold(T)
        v = T.vertex(0)
        link = v.buildLink()
        shapes = M.tetrahedra_shapes(part='rect')
        cusp = sc.ShapedCusp(T, boundary_component, shapes)

        # Window setup
        (midx, midy), scalar = resizeCusp(cusp)
        self.setRenderHint(QPainter.Antialiasing)
        self.scene = QGraphicsScene(0, 0, WIDTH, HEIGHT)
        self.setScene(self.scene)

        #### LABELS and TEXT ######
        # label for showing triangle data
        self.tet_label = self.scene.addText("Tetrahedron: ")
        self.tet_label.setPos(25, 20)
        self.tet_label.setDefaultTextColor("#686868")

        self.edge_label = self.scene.addText("Mode: triangles")
        self.edge_label.setPos(25, 40)
        self.edge_label.setDefaultTextColor("#686868")
        self.triangles = []
        self.edges = []
        ###########################

        #### TRIANGLES AND EDGES ####
        # Initialize and add each triangle to the scene
        for tri in cusp.triangles:
            vs = [((real(v) - midx) * scalar + WIDTH/2, (imag(v) - midy) * scalar + HEIGHT/2) for v in tri.vertices]
            ct = CuspTriangle(tri, vs, palette[tri.tet], '#38b2ff', self.tet_label)
            self.scene.addItem(ct)
            self.triangles.append(ct)
        # Initialize and add each edge to the scene
        for edge in link.edges():
            emb = edge.embedding(0)
            tri_index = emb.triangle().index()
            perm = emb.vertices()
            # Get the Triangle object from the regina triangle
            tri_object = cusp.getTriangleWithIndex(tri_index)
            a,b = tri_object.vertices[perm[0]], tri_object.vertices[perm[1]]
            vs = [((real(v) - midx) * scalar + WIDTH/2, (imag(v) - midy) * scalar + HEIGHT/2) for v in [a,b]]
            ce = CuspEdge(vs, edge.index(), self.tet_label) # Make the Cusp Edge object
            self.scene.addItem(ce)
            self.edges.append(ce)
        #############################

    def keyPressEvent(self, event: QKeyEvent):
            if event.key() == Qt.Key.Key_Escape:
                self.close()
            if event.key() == Qt.Key.Key_Space: # toggle edge mode
                global edge_mode
                edge_mode = not edge_mode
                if edge_mode:
                    self.edge_label.setPlainText(f'Mode: edges')
                    for e in self.edges:
                        e.turnOnEdges()
                else:
                    self.edge_label.setPlainText(f'Mode: triangles')
                    for e in self.edges:
                        e.turnOffEdges()

    def retriangulate23(self, index):
        """
        Given an index of an edge in T, retriangulates the current cusp drawing to perform
        a 2-3 move through the face corresponding to the input edge.
        """
        print(index)
        # self.setStyleSheet('background-color: #FF00FF')

        # Triangulation setup
        T = self.three_dimensional_triangulation
        v = T.vertex(0)
        link = v.buildLink()
        cusp_embedding = v.buildLinkInclusion()

        #### NEXT STEP: given index, find face in T corresponding to that edge
        edge = link.edge(index)
        edge_emb = edge.embedding(0)
        tri = edge_emb.triangle().index() # the index of some triangle incident to this edge
        tv1, tv2 = edge_emb.vertices()[0], edge_emb.vertices()[1] # the vertices of the triangle corresponding to this edge
        tet = cusp_embedding.tetImage(tri)
        l = [cusp_embedding.facePerm(tri)[x] for x in [tv1, tv2, 3]] # vertices of face we want
        face_num = [n for n in [0,1,2,3] if n not in l][0] # dumbest syntax i've ever written
        face = T.tetrahedron(tet).triangle(face_num)

        # Old triangulation is modified
        T.pachner(face)
        v = T.vertex(0)
        link = v.buildLink()
        cusp_embedding = v.buildLinkInclusion()
        M = snappy.Manifold(T)
        shapes = M.tetrahedra_shapes(part='rect')
        cusp = sc.ShapedCusp(T, self.boundary_component, shapes)
        (midx, midy), scalar = resizeCusp(cusp)

        self.three_dimensional_triangulation = T
        self.setWindowTitle(f'{T.isoSig()} Cusp Triangulation')

        ### Remove old objects ###
        for obj in self.triangles + self.edges:
            self.scene.removeItem(obj)
        self.triangles = []
        self.edges = []
        ##########################

        #### TRIANGLES AND EDGES ####
        # Initialize and add each triangle to the scene
        for tri in cusp.triangles:
            vs = [((real(v) - midx) * scalar + WIDTH/2, (imag(v) - midy) * scalar + HEIGHT/2) for v in tri.vertices]
            ct = CuspTriangle(tri, vs, palette[tri.tet], '#38b2ff', self.tet_label)
            self.scene.addItem(ct)
            self.triangles.append(ct)
        # Initialize and add each edge to the scene
        for edge in link.edges():
            emb = edge.embedding(0)
            tri_index = emb.triangle().index()
            perm = emb.vertices()
            # Get the Triangle object from the regina triangle
            tri_object = cusp.getTriangleWithIndex(tri_index)
            a,b = tri_object.vertices[perm[0]], tri_object.vertices[perm[1]]
            vs = [((real(v) - midx) * scalar + WIDTH/2, (imag(v) - midy) * scalar + HEIGHT/2) for v in [a,b]]
            ce = CuspEdge(vs, edge.index(), self.tet_label) # Make the Cusp Edge object
            self.scene.addItem(ce)
            self.edges.append(ce)

def draw(iso_sig, boundary_component=0):
    if not QApplication.instance():
        app = QApplication(sys.argv)
    else:
        app = QApplication.instance()
    T = regina.Triangulation3(iso_sig)
    T.orient()
    window = MainWindow(T, boundary_component)
    window.setStyleSheet("background-color: #EEEEEE;")
    window.show()
    sys.exit(app.exec())  





