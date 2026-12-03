import math

import pytest

from src.common.vectors import Vector2D, Vector3D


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
