"""Nearest oriented triangle on a refitted hierarchy. Inputs share one coordinate system."""
import numpy as np
from numba import njit


@njit(inline="always")
def _edge(squared, projection, length):
    ratio = max(0., min(1., projection / max(1e-30, length)))
    return squared - ratio * (2*projection - ratio*length), ratio


@njit(inline="always")
def _closest(p, a, b, c):
    aa = ab = bb = aq = bq = qq = 0.
    for axis in range(3):
        u, v, q = b[axis]-a[axis], c[axis]-a[axis], p[axis]-a[axis]
        aa += u*u
        ab += u*v
        bb += v*v
        aq += q*u
        bq += q*v
        qq += q*q
    det = aa*bb-ab*ab
    i, j = aq*bb-bq*ab, bq*aa-aq*ab
    if det > 0 and min(i,j) >= 0 and i+j <= det:
        return qq - (i*aq+j*bq)/det, i/det, j/det
    d, x = _edge(qq,aq,aa)
    e, y = _edge(qq,bq,bb)
    f, z = _edge(qq-2*aq+aa, bq-aq-ab+aa, aa+bb-2*ab)
    if min(d,e) > f:
        return f, 1-z, z
    if e < d:
        return e, 0., y
    return d, x, 0.


@njit(nogil=True)
def _distance(vertices, faces, order, boxes, queries):
    # Bottom-up bounds use actual positions, even if surfaces have slid past
    # one another. The rest ordering affects speed only.
    count = len(boxes)
    limits = np.empty((count, 6))
    for node in range(count-1, -1, -1):
        start, end, left, right = boxes[node]
        for axis in range(3):
            if left >= 0:
                lo = min(limits[left,axis], limits[right,axis])
                hi = max(limits[left,axis+3], limits[right,axis+3])
            else:
                lo, hi = np.inf, -np.inf
                for item in range(start, end):
                    for j in range(3):
                        val = vertices[faces[order[item], j], axis]
                        lo, hi = min(lo,val), max(hi,val)
            limits[node,axis], limits[node,axis+3] = lo, hi
    rows = np.empty((len(queries), 4))
    stack = np.empty(80, dtype=np.int64)
    for k,p in enumerate(queries):
        top, stack[0], best = 1, 0, np.inf
        while top:
            top -= 1
            node = stack[top]
            bound = 0.
            for i in range(3):
                gap = max(limits[node,i]-p[i], p[i]-limits[node,i+3], 0.)
                bound += gap*gap
            if bound > best:
                continue
            start, end, left, right = boxes[node]
            if left >= 0:
                dl, dr = 0., 0.
                for i in range(3):
                    dl += (limits[left,i]+limits[left,i+3]-2*p[i])**2
                    dr += (limits[right,i]+limits[right,i+3]-2*p[i])**2
                if dr < dl:
                    left,right = right,left
                stack[top],stack[top+1] = right,left
                top += 2
                continue
            for item in range(start,end):
                index = order[item]
                a,b,c = faces[index]
                d,x,y = _closest(p,vertices[a],vertices[b],vertices[c])
                if d < best:
                    best = d
                    rows[k,0],rows[k,1],rows[k,2],rows[k,3] = np.sqrt(max(0., d)),index,x,y
    return rows


def points(p):
    v = np.ascontiguousarray(p,dtype=np.float64)
    if v.ndim != 2 or v.shape[1] != 3 or not len(v) or not np.isfinite(v).all():
        raise ValueError("Expected finite nonempty XYZ points")
    return v


def topology(f, n):
    a = np.asarray(f)
    if (a.ndim != 2 or a.shape[1] != 3 or not len(a) or a.dtype.kind not in 'iu'
            or a.min() < 0 or a.max() >= n):
        raise ValueError("Invalid triangle indices")
    return np.ascontiguousarray(a, dtype=np.int64)


class Surface:
    """Outward-oriented body or lining. Reuse with fixed topology in each pose."""
    def __init__(self, vertices, faces):
        v = points(vertices)
        self.size = len(v)
        self.faces = topology(faces,len(v))
        centers = v[self.faces].mean(1)
        self.order = np.arange(len(centers),dtype=np.int64)
        boxes = []

        def build(a,b):
            index = len(boxes)
            boxes.append(None)
            left = right = -1
            if b-a > 6:
                segment = self.order[a:b]
                c = centers[segment]
                mid = (a+b)//2
                segment[:] = segment[np.argpartition(c[:,np.ptp(c,axis=0).argmax()], mid-a)]
                left, right = build(a,mid),build(mid,b)
            boxes[index] = (a,b,left,right)
            return index

        build(0,len(centers))
        self.boxes = np.asarray(boxes,dtype=np.int64)

    def contact(self, vertices, query):
        v,p = points(vertices),points(query)
        if len(v) != self.size:
            raise ValueError("Surface topology changed")
        hits = _distance(v,self.faces,self.order,self.boxes,p)
        ids = self.faces[hits[:,1].astype(int)]
        a,b,c = v[ids].transpose(1,0,2)
        normal = np.cross(b-a,c-a)
        length = np.linalg.norm(normal,axis=1)
        if length.min() <= 0 or not np.isfinite(hits).all():
            raise ValueError("Invalid closest triangle")
        normal /= length[:,None]
        # At a shared edge or vertex the first tied face can give the wrong
        # sign. Use the incident area-weighted normal on the shared feature.
        bary = np.column_stack((1.-hits[:,2:].sum(1),hits[:,2:]))
        edge = bary.min(axis=1) < 1e-8
        if edge.any():
            normals = _vertex_normals(v,self.faces)
            smoothed = np.einsum('ijk,ij->ik',normals[ids[edge]],bary[edge])
            normal[edge] = smoothed/np.maximum(np.linalg.norm(smoothed,axis=1)[:,None],1e-25)
        nearest = np.einsum("ijk,ij->ik",v[ids],bary)
        depth = np.where(np.einsum("ij,ij->i",p-nearest,normal)<0,-hits[:,0],hits[:,0])
        return depth, ids, bary, normal


@njit(nogil=True)
def _vertex_normals(v, faces):
    out = np.zeros_like(v)
    for tri in faces:
        a,b,c = tri
        for axis in range(3):
            i,j = (axis+1)%3, (axis+2)%3
            cross = ((v[b,i]-v[a,i])*(v[c,j]-v[a,j]) -
                     (v[b,j]-v[a,j])*(v[c,i]-v[a,i]))
            for point in tri:
                out[point,axis] += cross
    return out
