"""Broad import-free mathematics toolkit for PyInchant programs."""
from __future__ import annotations
import math as _m
from collections import Counter
from statistics import median as _median
from itertools import combinations as _comb, permutations as _perm
from pyinchant.runtime.native import (
    gcd_ints as _native_gcd,
    is_prime_fast as _native_is_prime,
    matrix_determinant as _native_matrix_determinant,
)

PI, TAU, E, PHI, INF, NAN = _m.pi, _m.tau, _m.e, (1+5**0.5)/2, _m.inf, _m.nan

def _vals(xs, name="values"):
    xs=list(xs)
    if not xs: raise ValueError(f"{name} must not be empty")
    if any(isinstance(x,bool) or not isinstance(x,(int,float)) for x in xs): raise TypeError(f"{name} must contain real numbers")
    if any(isinstance(x, float) and not _m.isfinite(x) for x in xs): raise ValueError(f"{name} must be finite")
    return xs

def _mat(a, name="matrix"):
    a=[list(r) for r in a]
    if not a or not a[0]: raise ValueError(f"{name} must be non-empty")
    if any(len(r)!=len(a[0]) for r in a): raise ValueError(f"{name} must be rectangular")
    for r in a:
        for x in r:
            if isinstance(x,bool) or not isinstance(x,(int,float)): raise TypeError(f"{name} must contain real numbers")
    return a

# Arithmetic
def gcd(a,b): return _native_gcd(a,b)
def lcm(a,b): return _m.lcm(a,b)
def gcd_many(xs):
    xs=list(xs)
    if not xs: raise ValueError("gcd_many requires values")
    out=0
    for x in xs: out=_m.gcd(out,x)
    return out
def lcm_many(xs):
    xs=list(xs)
    if not xs: raise ValueError("lcm_many requires values")
    out=1
    for x in xs: out=_m.lcm(out,x)
    return out
def factorial(n):
    if not isinstance(n,int) or isinstance(n,bool): raise TypeError("factorial requires integer")
    if n<0: raise ValueError("factorial requires non-negative integer")
    return _m.factorial(n)
def fibonacci(n):
    if not isinstance(n,int) or isinstance(n,bool): raise TypeError("fibonacci requires integer")
    if n<0: raise ValueError("fibonacci requires non-negative index")
    a,b=0,1
    for _ in range(n): a,b=b,a+b
    return a
def ceil_div(a,b):
    if b==0: raise ZeroDivisionError("division by zero")
    return -(-a//b)
def is_even(n): return n%2==0
def is_odd(n): return n%2!=0
def sign(x): return (x>0)-(x<0)
def clamp(x,lo,hi):
    if lo>hi: raise ValueError("minimum exceeds maximum")
    return max(lo,min(x,hi))
def lerp(a,b,t): return a+(b-a)*t
def inverse_lerp(a,b,x):
    if a==b: raise ZeroDivisionError("equal endpoints")
    return (x-a)/(b-a)
def map_range(x,a,b,c,d): return lerp(c,d,inverse_lerp(a,b,x))
def is_close(a,b,rel_tol=1e-9,abs_tol=0.0): return _m.isclose(a,b,rel_tol=rel_tol,abs_tol=abs_tol)

# Number theory and combinatorics
def is_prime(n):
    if not isinstance(n,int) or isinstance(n,bool): raise TypeError("is_prime requires integer")
    if n<2:return False
    return _native_is_prime(n)
def primes_up_to(n):
    if not isinstance(n,int) or isinstance(n,bool): raise TypeError("limit requires integer")
    if n<2:return []
    sieve=bytearray([1])*(n+1); sieve[0]=sieve[1]=0
    for p in range(2,_m.isqrt(n)+1):
        if sieve[p]:
            for k in range(p*p,n+1,p):sieve[k]=0
    return [i for i,v in enumerate(sieve) if v]
def prime_factors(n):
    if not isinstance(n,int) or isinstance(n,bool): raise TypeError("requires integer")
    if n==0: raise ValueError("zero has no finite factorization")
    n=abs(n); out=[]
    while n>1 and n%2==0:out.append(2);n//=2
    p=3
    while p*p<=n:
        while n%p==0:out.append(p);n//=p
        p+=2
    if n>1:out.append(n)
    return out
def divisors(n):
    if not isinstance(n,int) or isinstance(n,bool):raise TypeError("requires integer")
    if n==0:raise ValueError("zero has infinitely many divisors")
    n=abs(n); lo=[];hi=[]
    for d in range(1,_m.isqrt(n)+1):
        if n%d==0:
            lo.append(d)
            if d!=n//d:hi.append(n//d)
    return lo+hi[::-1]
def is_perfect(n): return n>1 and sum(divisors(n)[:-1])==n
def combinations_count(n,r):return _m.comb(n,r)
def permutations_count(n,r=None):return _m.perm(n,r)
def combinations(xs,r):return list(_comb(xs,r))
def permutations(xs,r=None):return list(_perm(xs,r))

# Statistics
def total(xs):return sum(_vals(xs))
def mean(xs):
    v=_vals(xs);return _m.fsum(v)/len(v)
def median(xs):return _median(_vals(xs))
def modes(xs):
    c=Counter(_vals(xs));m=max(c.values());return [x for x,n in c.items() if n==m]
def mode(xs):
    out=modes(xs)
    if len(out)!=1:raise ValueError("mode is not unique")
    return out[0]
def variance(xs,sample=False):
    v=_vals(xs)
    if sample and len(v)<2:raise ValueError("sample variance needs two values")
    avg=_m.fsum(v)/len(v)
    return _m.fsum((x-avg)**2 for x in v)/(len(v)-int(sample))
def standard_deviation(xs,sample=False):return _m.sqrt(variance(xs,sample))
def percentile(xs,p):
    v=sorted(_vals(xs))
    if not 0<=p<=100:raise ValueError("percent must be 0..100")
    i=(len(v)-1)*p/100;lo=_m.floor(i);hi=_m.ceil(i)
    return lerp(v[lo],v[hi],i-lo)
def covariance(xs,ys,sample=False):
    x,y=_vals(xs,"xs"),_vals(ys,"ys")
    if len(x)!=len(y):raise ValueError("sequences must have equal length")
    if sample and len(x)<2:raise ValueError("sample covariance needs two pairs")
    ax,ay=mean(x),mean(y)
    return _m.fsum((a-ax)*(b-ay) for a,b in zip(x,y))/(len(x)-int(sample))
def correlation(xs,ys):
    c=covariance(xs,ys);sx=standard_deviation(xs);sy=standard_deviation(ys)
    if sx==0 or sy==0:raise ValueError("correlation undefined for constant data")
    return c/(sx*sy)
def normalize(xs):
    v=_vals(xs);lo=min(v);hi=max(v)
    return [0.0 for _ in v] if hi==lo else [(x-lo)/(hi-lo) for x in v]

# Vectors
def vector_add(a,b):
    x,y=_vals(a,"left"),_vals(b,"right")
    if len(x)!=len(y):raise ValueError("vector dimensions differ")
    return [i+j for i,j in zip(x,y)]
def vector_subtract(a,b):
    x,y=_vals(a,"left"),_vals(b,"right")
    if len(x)!=len(y):raise ValueError("vector dimensions differ")
    return [i-j for i,j in zip(x,y)]
def vector_scale(v,s):return [x*s for x in _vals(v)]
def vector_dot(a,b):
    x,y=_vals(a,"left"),_vals(b,"right")
    if len(x)!=len(y):raise ValueError("vector dimensions differ")
    return _m.fsum(i*j for i,j in zip(x,y))
def magnitude(v):return _m.hypot(*_vals(v))
def distance(a,b):return magnitude(vector_subtract(a,b))
def normalize_vector(v):
    x=_vals(v);n=magnitude(x)
    if n==0:raise ValueError("zero vector cannot be normalized")
    return [a/n for a in x]
def cross_product(a,b):
    x,y=_vals(a),_vals(b)
    if len(x)!=3 or len(y)!=3:raise ValueError("cross product requires 3D vectors")
    return [x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]]

# Matrices
def matrix_identity(n):
    if not isinstance(n,int) or isinstance(n,bool) or n<1:raise ValueError("size must be positive")
    return [[int(i==j) for j in range(n)] for i in range(n)]
def matrix_add(a,b):
    x,y=_mat(a,"left"),_mat(b,"right")
    if len(x)!=len(y) or len(x[0])!=len(y[0]):raise ValueError("matrix shapes differ")
    return [[i+j for i,j in zip(r,s)] for r,s in zip(x,y)]
def matrix_subtract(a,b):
    x,y=_mat(a,"left"),_mat(b,"right")
    if len(x)!=len(y) or len(x[0])!=len(y[0]):raise ValueError("matrix shapes differ")
    return [[i-j for i,j in zip(r,s)] for r,s in zip(x,y)]
def matrix_scale(a,s):return [[x*s for x in r] for r in _mat(a)]
def matrix_transpose(a):return [list(c) for c in zip(*_mat(a))]
def matrix_multiply(a,b):
    x,y=_mat(a,"left"),_mat(b,"right")
    if len(x[0])!=len(y):raise ValueError("matrix dimensions incompatible")
    cols=list(zip(*y))
    integer_inputs = all(isinstance(value, int) and not isinstance(value, bool) for row in x + y for value in row)
    if integer_inputs:
        return [[sum(i*j for i,j in zip(r,c)) for c in cols] for r in x]
    return [[_m.fsum(i*j for i,j in zip(r,c)) for c in cols] for r in x]
def matrix_determinant(a):
    values = _mat(a)
    n = len(values)
    if len(values[0]) != n: raise ValueError("determinant requires square matrix")
    if all(isinstance(value, int) and not isinstance(value, bool) for row in values for value in row):
        return _native_matrix_determinant(values)
    w=[list(map(float,r)) for r in values];n=len(w)
    if len(w[0])!=n:raise ValueError("determinant requires square matrix")
    sign=1;det=1.0
    for c in range(n):
        p=max(range(c,n),key=lambda r:abs(w[r][c]))
        if abs(w[p][c])<1e-15:return 0.0
        if p!=c:w[c],w[p]=w[p],w[c];sign=-sign
        pivot=w[c][c];det*=pivot
        for r in range(c+1,n):
            factor=w[r][c]/pivot
            for j in range(c+1,n):w[r][j]-=factor*w[c][j]
    return sign*det
def matrix_inverse(a):
    x=_mat(a);n=len(x)
    if len(x[0])!=n:raise ValueError("inverse requires square matrix")
    w=[[float(v) for v in row]+[float(v) for v in ident] for row,ident in zip(x,matrix_identity(n))]
    for c in range(n):
        p=max(range(c,n),key=lambda r:abs(w[r][c]))
        if abs(w[p][c])<1e-15:raise ValueError("matrix is singular")
        w[c],w[p]=w[p],w[c];v=w[c][c];w[c]=[z/v for z in w[c]]
        for r in range(n):
            if r!=c:
                f=w[r][c];w[r]=[u-f*v for u,v in zip(w[r],w[c])]
    return [r[n:] for r in w]
def matrix_trace(a):
    x=_mat(a)
    if len(x)!=len(x[0]):raise ValueError("trace requires square matrix")
    return sum(x[i][i] for i in range(len(x)))

# Algebra and numerical analysis
def quadratic_roots(a,b,c):
    if a==0:
        if b==0:raise ValueError("not a unique linear equation")
        return (-c/b,)
    d=b*b-4*a*c
    if d<0:return ()
    s=_m.sqrt(d);q=-0.5*(b+_m.copysign(s,b))
    if q==0:return (-b/(2*a),)
    r1,r2=q/a,c/q
    return (r1,) if is_close(r1,r2) else tuple(sorted((r1,r2)))
def solve_linear(a,b,tolerance=1e-12):
    x=_mat(a);y=_vals(b,"constants");n=len(x)
    if len(x[0])!=n or len(y)!=n:raise ValueError("system must be square")
    w=[[float(v) for v in r]+[float(z)] for r,z in zip(x,y)]
    for c in range(n):
        p=max(range(c,n),key=lambda r:abs(w[r][c]))
        if abs(w[p][c])<=tolerance:raise ValueError("system has no unique solution")
        w[c],w[p]=w[p],w[c];v=w[c][c];w[c]=[z/v for z in w[c]]
        for r in range(n):
            if r!=c:
                f=w[r][c];w[r]=[u-f*z for u,z in zip(w[r],w[c])]
    return [r[-1] for r in w]
def root_bisection(fn,left,right,tolerance=1e-10,max_iterations=1000):
    a,b=float(left),float(right);fa,fb=fn(a),fn(b)
    if fa==0:return a
    if fb==0:return b
    if fa*fb>0:raise ValueError("endpoints must bracket a root")
    for _ in range(max_iterations):
        m=(a+b)/2;fm=fn(m)
        if abs(fm)<=tolerance or abs(b-a)<=tolerance:return m
        if fa*fm<=0:b,fb=m,fm
        else:a,fa=m,fm
    raise RuntimeError("bisection did not converge")
def derivative(fn,x,step=1e-5):
    if step<=0:raise ValueError("step must be positive")
    return (fn(x+step)-fn(x-step))/(2*step)
def integrate_simpson(fn,a,b,intervals=1000):
    if not isinstance(intervals,int) or intervals<2 or intervals%2:raise ValueError("intervals must be positive and even")
    h=(b-a)/intervals
    return h/3*(fn(a)+fn(b)+4*sum(fn(a+i*h) for i in range(1,intervals,2))+2*sum(fn(a+i*h) for i in range(2,intervals,2)))

# Geometry and elementary functions
def circle_area(r):
    if r<0:raise ValueError("radius cannot be negative")
    return PI*r*r
def circle_circumference(r):
    if r<0:raise ValueError("radius cannot be negative")
    return TAU*r
def rectangle_area(w,h):
    if min(w,h)<0:raise ValueError("dimensions cannot be negative")
    return w*h
def rectangle_perimeter(w,h):
    if min(w,h)<0:raise ValueError("dimensions cannot be negative")
    return 2*(w+h)
def triangle_area(b,h):
    if min(b,h)<0:raise ValueError("dimensions cannot be negative")
    return b*h/2
def triangle_area_heron(a,b,c):
    if min(a,b,c)<=0 or a+b<=c or a+c<=b or b+c<=a:raise ValueError("invalid triangle sides")
    s=(a+b+c)/2
    return _m.sqrt(s*(s-a)*(s-b)*(s-c))
def sphere_volume(r):
    if r<0:raise ValueError("radius cannot be negative")
    return 4*PI*r**3/3
def sphere_surface_area(r):
    if r<0:raise ValueError("radius cannot be negative")
    return 4*PI*r*r
def degrees(x):return _m.degrees(x)
def radians(x):return _m.radians(x)
def sin(x):return _m.sin(x)
def cos(x):return _m.cos(x)
def tan(x):return _m.tan(x)
def asin(x):return _m.asin(x)
def acos(x):return _m.acos(x)
def atan(x):return _m.atan(x)
def atan2(y,x):return _m.atan2(y,x)
def sqrt(x):return _m.sqrt(x)
def cbrt(x):return _m.cbrt(x)
def exp(x):return _m.exp(x)
def log(x,base=_m.e):return _m.log(x,base)
def log10(x):return _m.log10(x)
def log2(x):return _m.log2(x)
def floor(x):return _m.floor(x)
def ceil(x):return _m.ceil(x)
def hypot(*xs):return _m.hypot(*xs)
def gamma(x):return _m.gamma(x)
def erf(x):return _m.erf(x)
def fsum(xs):return _m.fsum(xs)
def product(xs):return _m.prod(xs)

__all__=[name for name,value in globals().copy().items() if not name.startswith("_") and callable(value) and getattr(value,"__module__",None)==__name__]
__all__ += ["PI","TAU","E","PHI","INF","NAN"]
