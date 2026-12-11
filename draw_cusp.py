import matplotlib 
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import numpy as np
import regina
import shaped_cusp as sc
import cmath

def is_base_edge(edge):
    return edge in ([0, 1], [1, 0], [2, 3], [3, 2])
#cPcbbbiht is normal fig 8 
#Normal sisiter figure 8 triangulation cPcbbbdxm
# dLQacccjgnb is a wierd one

#eLAkaccddngbqw works with swapped orientation choice
iso_sig = "gLLAQbeddfffhhjvenc"
boundaryComp = 0


reg_tri = regina.Triangulation3.fromIsoSig(iso_sig)
reg_tri.orient()
snap_tri = regina.SnapPeaTriangulation(reg_tri)
shapes = [
    snap_tri.shape(i)
    for i in range(snap_tri.size())
]
v = reg_tri.vertex(boundaryComp)
link = v.buildLink()
iso = v.buildLinkInclusion()
scusp = sc.Shaped_Cusp()
regEdge_to_scEdge = np.zeros((link.size(), 3), dtype=int)
scEdge_to_regEdge = np.zeros((link.size(), 3), dtype=int)
regVert_to_scVert = np.zeros((link.size(), 3), dtype=int)
scVert_to_regVert = np.zeros((link.size(), 3), dtype=int)
for i in range(link.size()):
    scusp.add_tri()
for i in range(link.size()):
    perm = iso.facePerm(i)
    if perm.sign() == 1:
        regEdge_to_scEdge[i, :] = [2,0,1]
        scEdge_to_regEdge[i, :] = [1,2,0]
        regVert_to_scVert[i, :] = [0,2,1]
        scVert_to_regVert[i, :] = [0,2,1]
    if perm.sign() == -1:
        regEdge_to_scEdge[i, :] = [2,1,0]
        scEdge_to_regEdge[i, :] = [2,1,0]
        regVert_to_scVert[i, :] = [0,1,2]
        scVert_to_regVert[i, :] = [0,1,2]
for tri in link.simplices():
    #print("Gluing Triangle " + str(tri.index()))
    for i in range(3):
        thisIndex = tri.index()
        thisEdge = sc.edge_num_to_text(i)
        adjacentIndex = tri.adjacentSimplex(scEdge_to_regEdge[thisIndex, i]).index()
        adjacentEdge = sc.edge_num_to_text(regEdge_to_scEdge[adjacentIndex,tri.adjacentFacet(scEdge_to_regEdge[thisIndex,i])])
        scusp.glue_tris(thisIndex, adjacentIndex, thisEdge, adjacentEdge)
        #print("(" +str(thisIndex) + ", " + str(thisEdge) + ") -> (" + str(adjacentIndex) + ", " + str(adjacentEdge) + ")")
for i in range(link.size()):
    toRegVert = scVert_to_regVert[i][:]
    toScVert = regVert_to_scVert[i][:]
    sourceTet = iso.tetImage(i)
    perm = iso.facePerm(i)
    sourceVert = perm[3] # the vertex number associated to this triangle
    aboveVert0 = -1
    for j in range(3):
        if is_base_edge([sourceVert, perm[j]]):
            aboveVert0 = toScVert[j]
    scusp.setShape(i,aboveVert0, shapes[sourceTet])

scusp.draw(1)



#print(link.detail())




















