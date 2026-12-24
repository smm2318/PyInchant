import math
import pytest
from pyinchant.runtime import mathx

def test_number_theory():
    assert mathx.gcd(48,18)==6
    assert mathx.gcd_many([18,30,42])==6
    assert mathx.lcm_many([4,6,10])==60
    assert mathx.factorial(6)==720
    assert mathx.fibonacci(10)==55
    assert mathx.is_prime(97) and not mathx.is_prime(1)
    assert mathx.primes_up_to(12)==[2,3,5,7,11]
    assert mathx.prime_factors(84)==[2,2,3,7]
    assert mathx.divisors(12)==[1,2,3,4,6,12]

def test_statistics():
    assert mathx.mean([1,2,3,4])==2.5
    assert mathx.median([1,4,2])==2
    assert mathx.mode([1,1,2])==1
    assert mathx.variance([1,2,3])==pytest.approx(2/3)
    assert mathx.variance([1,2,3],True)==1
    assert mathx.percentile([0,10],25)==2.5
    assert mathx.correlation([1,2,3],[2,4,6])==pytest.approx(1)

def test_vectors_and_matrices():
    assert mathx.vector_add([1,2],[3,4])==[4,6]
    assert mathx.vector_dot([1,2,3],[4,5,6])==32
    assert mathx.cross_product([1,0,0],[0,1,0])==[0,0,1]
    assert mathx.matrix_identity(2)==[[1,0],[0,1]]
    assert mathx.matrix_inverse([[1,0],[0,2]])==[[1.0,0.0],[0.0,0.5]]
    assert mathx.matrix_determinant([[1,2],[3,4]]) == -2
    assert type(mathx.matrix_determinant([[1,2],[3,4]])) is int
    assert mathx.matrix_multiply([[1,2]], [[3],[4]]) == [[11]]
    assert type(mathx.matrix_multiply([[1,2]], [[3],[4]])[0][0]) is int
    assert mathx.matrix_multiply([[1.0,2.0]], [[3.0],[4.0]]) == [[11.0]]

def test_numerical_methods():
    assert mathx.quadratic_roots(1,-3,2)==(1.0,2.0)
    assert mathx.solve_linear([[2,1],[1,-1]],[5,1])==pytest.approx([2,1])
    assert mathx.root_bisection(lambda x:x*x-2,1,2)==pytest.approx(math.sqrt(2),abs=1e-8)
    assert mathx.derivative(lambda x:x*x,3)==pytest.approx(6,rel=1e-6)
    assert mathx.integrate_simpson(lambda x:x*x,0,1)==pytest.approx(1/3,rel=1e-8)

def test_geometry_and_constants():
    assert mathx.circle_area(2)==pytest.approx(4*math.pi)
    assert mathx.triangle_area_heron(3,4,5)==6
    assert mathx.map_range(5,0,10,0,100)==50
    assert mathx.degrees(math.pi)==180

def test_import_free_namespace(tmp_path,capsys):
    from pyinchant.runtime import execute_source
    execute_source("print(gcd(48,18))\nprint(is_prime(29))\nprint(mean([2,4,6]))\nprint(circle_area(1))\n",str(tmp_path/"math.pyi"))
    out=capsys.readouterr().out.splitlines()
    assert out[:3]==["6","True","4.0"]
    assert float(out[3])==pytest.approx(math.pi)

def test_median_large_integers():
    huge = 10**400
    assert mathx.median([huge, huge + 2, huge + 1]) == huge + 1

def test_median_even_count():
    assert mathx.median([1, 4, 2, 3]) == 2.5
