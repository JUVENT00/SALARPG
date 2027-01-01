import numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def solda(V,tol=1e-5):
    """junta pontos no mesmo lugar: devolve indice do grupo de cada vertice"""
    k=np.round(V/tol).astype(np.int64);_,inv=np.unique(k,axis=0,return_inverse=True);return inv.ravel()
def pecas(V,F,tol=2e-5):
    g=solda(V,tol);f=g[F];n=g.max()+1;A=coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(n,n));k,c=connected_components(A,directed=False);return c[g],k
