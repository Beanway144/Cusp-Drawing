import matplotlib 
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import numpy as np
import regina
import shaped_cusp as sc
import cmath


# reg_tri = regina.Triangulation3.fromIsoSig("eLAkbccddhhnqw")
# snap_tri = regina.SnapPeaTriangulation(reg_tri)
# t0 = reg_tri.tetrahedra()[0]0

scusp = sc.Shaped_Cusp()
scusp.add_tri()
scusp.add_tri()
scusp.add_tri()
scusp.add_tri()
scusp.setShape(0, cmath.exp(1j * cmath.pi / 3))
scusp.setShape(1, cmath.exp(1j * cmath.pi / 3))
scusp.setShape(2, cmath.exp(1j * cmath.pi / 3))
scusp.setShape(3, cmath.exp(1j * cmath.pi / 3))
scusp.glue_tris(0, 1, '12', '12')
scusp.glue_tris(0, 1, '01', '01')
scusp.glue_tris(0, 3, '02', '02')
scusp.glue_tris(1, 2, '02', '02')
scusp.glue_tris(2, 3, '01', '01') 
scusp.glue_tris(2, 3, '12', '12') 
scusp.draw(50)












