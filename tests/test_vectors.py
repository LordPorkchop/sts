import math

import pytest
from hypothesis import given, settings, strategies as st

from src.sts.core.vectors import Vector2D, Vector3D

# ---------------------------------------------------------------------------
# Strategies
# ---------------------------------------------------------------------------

INTEGER = st.integers(min_value=-1_000, max_value=1_000)

NONZERO_2D = (
    st.tuples(INTEGER, INTEGER)
    .filter(lambda values: values != (0, 0))
    .map(lambda values: Vector2D(*values))
)

NONZERO_3D = (
    st.tuples(INTEGER, INTEGER, INTEGER)
    .filter(lambda values: values != (0, 0, 0))
    .map(lambda values: Vector3D(*values))
)


# ---------------------------------------------------------------------------
# Existing deterministic tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        (Vector2D(1, 2), Vector2D(3, 4), 11),
        (Vector3D(1, 2, 3), Vector3D(4, 5, 6), 32),
    ],
)
def test_dot_product(left, right, expected):
    assert left.dot(right) == expected


def test_vector2d_perpendicular_angle():
    assert Vector2D(1, 0).angle(Vector2D(0, 1)) == pytest.approx(math.pi / 2)


def test_vector3d_cross_product():
    assert Vector3D(1, 2, 3).cross(Vector3D(4, 5, 6)) == Vector3D(-3, 6, -3)


def test_zero_vector_has_no_unit_vector():
    with pytest.raises(ZeroDivisionError):
        Vector2D(0, 0).unit()


# ---------------------------------------------------------------------------
# Hypothesis: Dot product
# ---------------------------------------------------------------------------


@settings(max_examples=200)
@given(left=NONZERO_2D, right=NONZERO_2D)
def test_vector2d_dot_product_commutative(left, right):
    assert left.dot(right) == right.dot(left)


@settings(max_examples=200)
@given(
    left=st.tuples(INTEGER, INTEGER),
    right=st.tuples(INTEGER, INTEGER),
)
def test_vector2d_dot_product_matches_definition(left, right):
    expected = left[0] * right[0] + left[1] * right[1]

    assert Vector2D(*left).dot(Vector2D(*right)) == expected


@settings(max_examples=200)
@given(left=NONZERO_3D, right=NONZERO_3D)
def test_vector3d_dot_product_commutative(left, right):
    assert left.dot(right) == right.dot(left)


@settings(max_examples=200)
@given(
    left=st.tuples(INTEGER, INTEGER, INTEGER),
    right=st.tuples(INTEGER, INTEGER, INTEGER),
)
def test_vector3d_dot_product_matches_definition(left, right):
    expected = sum(a * b for a, b in zip(left, right))

    assert Vector3D(*left).dot(Vector3D(*right)) == expected


# ---------------------------------------------------------------------------
# Hypothesis: Angles
# ---------------------------------------------------------------------------


@settings(max_examples=200)
@given(
    x=st.integers(min_value=1, max_value=1_000),
    y=st.integers(min_value=1, max_value=1_000),
)
def test_vector2d_perpendicular_angle_property(x, y):
    horizontal = Vector2D(x, 0)
    vertical = Vector2D(0, y)

    assert horizontal.angle(vertical) == pytest.approx(math.pi / 2)


# ---------------------------------------------------------------------------
# Hypothesis: Cross product
# ---------------------------------------------------------------------------


@settings(max_examples=200)
@given(left=NONZERO_3D, right=NONZERO_3D)
def test_vector3d_cross_product_anticommutative(left, right):
    result = left.cross(right)
    inverse = right.cross(left)

    assert result == Vector3D(
        -inverse.x,
        -inverse.y,
        -inverse.z,
    )


@settings(max_examples=200)
@given(left=NONZERO_3D, right=NONZERO_3D)
def test_vector3d_cross_product_perpendicular(left, right):
    result = left.cross(right)

    assert result.dot(left) == 0
    assert result.dot(right) == 0


@settings(max_examples=200)
@given(
    left=st.tuples(INTEGER, INTEGER, INTEGER),
    right=st.tuples(INTEGER, INTEGER, INTEGER),
)
def test_vector3d_cross_product_matches_definition(left, right):
    a, b, c = left
    d, e, f = right

    expected = Vector3D(
        b * f - c * e,
        c * d - a * f,
        a * e - b * d,
    )

    assert Vector3D(*left).cross(Vector3D(*right)) == expected


# ---------------------------------------------------------------------------
# Hypothesis: Unit vectors
# ---------------------------------------------------------------------------


@settings(max_examples=200)
@given(vector=NONZERO_2D)
def test_vector2d_unit_vector_has_unit_length(vector):
    unit = vector.unit()

    assert unit.dot(unit) == pytest.approx(1.0)


@settings(max_examples=200)
@given(vector=NONZERO_3D)
def test_vector3d_unit_vector_has_unit_length(vector):
    unit = vector.unit()

    assert unit.dot(unit) == pytest.approx(1.0)


def test_vector3d_zero_vector_has_no_unit_vector():
    with pytest.raises(ZeroDivisionError):
        Vector3D(0, 0, 0).unit()
