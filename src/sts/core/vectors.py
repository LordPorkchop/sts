from __future__ import annotations
import math
from typing import Any, Iterator, Literal, overload

from .utils import clamp_number


class Vector2D:
    def __init__(self, x: int | float, y: int | float) -> None:
        self._x = x
        self._y = y
        self._mag = math.hypot(x, y)

    def dot(self, other: Vector2D) -> float:
        if isinstance(other, Vector2D):
            return sum([self[i] * other[i] for i in range(2)])
        else:
            raise TypeError(
                f"Cannot calculate cross product: expected 'Vector2D', got '{type(other).__name__}'"
            )

    def angle(self, other: Vector2D) -> float:
        if self.__bool__() and other.__bool__():
            inv_angle = (self.dot(other) / self._mag) / other.magnitude
            return math.acos(clamp_number(inv_angle, -1, 1))  # radians
        else:
            raise ValueError(
                f"At least one of {self.__str__()}, {other.__str__()} is (0 0)"
            )

    def unit(self) -> Vector2D:
        return self.__truediv__(self._mag)

    @property
    def x(self) -> float:
        return self._x

    @x.setter
    def x(self, value: int | float) -> None:
        if isinstance(value, (int, float)):
            self._x = value
            self._mag = math.hypot(self._x, self._y)
        else:
            raise TypeError(
                f"Cannot assign value of type '{type(value).__name__}' to Vector2D component 'x'"
            )

    @property
    def y(self) -> float:
        return self._y

    @y.setter
    def y(self, value: int | float) -> None:
        if isinstance(value, (int, float)):
            self._y = value
            self._mag = math.hypot(self._x, self._y)
        else:
            raise TypeError(
                f"Cannot assign value of type '{type(value).__name__}' to Vector2D component 'y'"
            )

    @property
    def magnitude(self) -> float:
        return self._mag

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(x={self._x}, y={self._y}, magnitude={self._mag})"

    def __str__(self) -> str:
        return f"Vector({self._x} {self._y})"

    def __iter__(self) -> Iterator[float]:
        yield self._x
        yield self._y

    def __getitem__(self, key: int | Literal["x", "y"]) -> float:
        match key:
            case 0, -2, "x":
                return self._x
            case 1, -1, "y":
                return self._y
            case _:
                if isinstance(key, int):
                    raise IndexError(
                        f"Index {key} is out of bounds for {self.__repr__()}"
                    )
                else:
                    raise KeyError(
                        f"No such key '{key}' for {self.__repr__()}. Supported keys are 'x' and 'y'"
                    )

    def __setitem__(self, key: int | Literal["x", "y"], value: int | float) -> None:
        if isinstance(value, (int, float)):
            match key:
                case 0, -2, "x":
                    self.x = value
                case 1, -1, "y":
                    self.y = value
                case _:
                    if isinstance(key, int):
                        raise IndexError(
                            f"Index {key} is out of bounds for {self.__repr__()}"
                        )
                    else:
                        raise KeyError(
                            f"No such key '{key}' for {self.__repr__()}. Supported keys are 'x' and 'y'"
                        )
        else:
            raise TypeError(
                f"Vector value must be 'int' or 'float', not '{type(value).__name__}'"
            )

    def __bool__(self) -> bool:
        return not (self._x == self._y == 0)

    def __abs__(self) -> float:
        return self._mag

    def __eq__(self, other: Vector2D) -> bool:
        if isinstance(other, Vector2D):
            return self._x == other.x and self._y == other.y
        return NotImplemented

    def __ne__(self, other: Vector2D) -> bool:
        if isinstance(other, Vector2D):
            return not self.__eq__(other)
        return NotImplemented

    def __neg__(self) -> Vector2D:
        return Vector2D(x=-self._x, y=-self._y)

    def __pow__(self, other: int | float) -> float:
        if isinstance(other, (int, float)):
            return pow(self._mag, other)
        return NotImplemented

    def __add__(self, other: Vector2D) -> Vector2D:
        if isinstance(other, Vector2D):
            new_x = self._x + other.x
            new_y = self._y + other.y
            return Vector2D(x=new_x, y=new_y)
        return NotImplemented

    def __sub__(self, other: Vector2D) -> Vector2D:
        if isinstance(other, Vector2D):
            new_x = self._x - other.x
            new_y = self._y - other.y
            return Vector2D(x=new_x, y=new_y)
        return NotImplemented

    @overload
    def __mul__(self, other: int | float) -> Vector2D: ...

    @overload
    def __mul__(self, other: Vector2D) -> float: ...

    def __mul__(self, other: int | float | Vector2D) -> Vector2D | float:
        if isinstance(other, (int, float)):
            new_x = self._x * other
            new_y = self._y * other
            return Vector2D(x=new_x, y=new_y)
        elif isinstance(other, Vector2D):
            return self.dot(other)
        else:
            return NotImplemented

    @overload
    def __rmul__(self, other: int | float) -> Vector2D: ...

    @overload
    def __rmul__(self, other: Vector2D) -> float: ...

    def __rmul__(self, other: int | float | Vector2D) -> Vector2D | float:
        if isinstance(other, (int, float, Vector2D)):
            return self.__mul__(other)
        return NotImplemented

    def __truediv__(self, other: int | float) -> Vector2D:
        if isinstance(other, (int, float)):
            if other == 0:
                raise ZeroDivisionError(f"Cannot divide {self.__str__()} by zero")
            res = self * (1 / other)
            return res
        else:
            return NotImplemented

    def __iadd__(self, other: Vector2D) -> Vector2D:
        if isinstance(other, Vector2D):
            self._x += other.x
            self.y += other.y
            return self
        return NotImplemented

    def __isub__(self, other: Vector2D) -> Vector2D:
        if isinstance(other, Vector2D):
            self._x -= other.x
            self.y -= other.y
            return self
        return NotImplemented

    def __imul__(self, other: int | float) -> Vector2D:
        if isinstance(other, (int, float)):
            self._x *= other
            self.y *= other
            return self
        return NotImplemented

    def __itruediv__(self, other: int | float) -> Vector2D:
        if isinstance(other, (int, float)):
            inv = 1 / other
            self._x *= inv
            self.y *= inv
            return self
        return NotImplemented


class Vector3D:
    def __init__(self, x: int | float, y: int | float, z: int | float) -> None:
        self._x = x
        self._y = y
        self._z = z
        self._mag = math.hypot(x, y, z)

    def dot(self, other: Vector3D) -> float:
        if isinstance(other, Vector3D):
            return sum([self[i] * other[i] for i in range(3)])
        else:
            raise TypeError(
                f"Cannot calculate dot product: expected 'Vector3D', got '{type(other).__name__}'"
            )

    def cross(self, other: Vector3D) -> Vector3D:
        if isinstance(other, Vector3D):
            new_x = self._y * other.z - self._z * other.y
            new_y = self._z * other.x - self._x * other.z
            new_z = self._x * other.y - self._y * other.x
            return Vector3D(new_x, new_y, new_z)
        else:
            raise TypeError(
                f"Cannot calculate cross product: expected 'Vector3D', got '{type(other).__name__}'"
            )

    def angle(self, other: Vector3D) -> float:
        if isinstance(other, Vector3D):
            if self.__bool__() and other.__bool__():
                inv_angle = self.dot(other) / (self._mag * other.magnitude)
                return math.acos(clamp_number(inv_angle, -1, 1))
            else:
                raise ValueError(
                    f"At least one of {self.__str__()}, {other.__str__()} is (0 0 0)"
                )
        else:
            raise TypeError(
                f"Cannot calculate angle between two non-vector objects: 'Vector3D' and '{type(other).__name__}'"
            )

    def unit(self) -> Vector3D:
        return self.__truediv__(self._mag)

    @property
    def x(self) -> float:
        return self._x

    @x.setter
    def x(self, value: int | float) -> None:
        if isinstance(value, (int, float)):
            self._x = value
            self._mag = math.hypot(value, self._y, self._z)
        else:
            raise TypeError(
                f"Cannot assign value of type '{type(value).__name__}' to Vector3D component 'x'"
            )

    @property
    def y(self) -> float:
        return self._y

    @y.setter
    def y(self, value: int | float) -> None:
        if isinstance(value, (int, float)):
            self._y = value
            self._mag = math.hypot(self._x, value, self._z)
        else:
            raise TypeError(
                f"Cannot assign value of type '{type(value).__name__}' to Vector3D component 'y'"
            )

    @property
    def z(self) -> float:
        return self._z

    @z.setter
    def z(self, value: int | float) -> None:
        if isinstance(value, (int, float)):
            self._z = value
            self._mag = math.hypot(self._x, self._y, value)
        else:
            raise TypeError(
                f"Cannot assign value of type '{type(value).__name__}' to Vector3D component 'z'"
            )

    @property
    def magnitude(self) -> float:
        return self._mag

    def __str__(self) -> str:
        return f"Vector({self._x} {self._y} {self._z})"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(x={self._x}, y={self._y}, z={self._z}, magnitude={self._mag})"

    def __bool__(self) -> bool:
        return not (self._x == self._y == self._z == 0)

    def __iter__(self) -> Iterator[float]:
        yield self._x
        yield self._y
        yield self._z

    def __getitem__(self, key: int | Literal["x", "y", "z"]) -> float:
        match key:
            case 0, -3, "x":
                return self._x
            case 1, -2, "y":
                return self._y
            case 2, -1, "z":
                return self._z
            case _:
                if isinstance(key, int):
                    raise IndexError(f"Index {key} is out of bounds for Vector3D")
                elif isinstance(key, str):
                    raise KeyError(f"No such key for Vector3D: {key}")
                else:
                    raise TypeError(
                        f"Invalid key type '{type(key).__name__}' for Vector3D"
                    )

    def __setitem__(
        self, key: int | Literal["x", "y", "z"], value: int | float
    ) -> None:
        if isinstance(value, (int, float)):
            match key:
                case 0, -3, "x":
                    self.x = value
                case 1, -2, "y":
                    self.y = value
                case 2, -1, "z":
                    self.z = value
                case _:
                    if isinstance(key, int):
                        raise IndexError(f"Index {key} is out of bounds for Vector3D")
                    elif isinstance(key, str):
                        raise KeyError(f"No such key for Vector3D: {key}")
                    else:
                        raise TypeError(
                            f"Invalid key type '{type(key).__name__}' for Vector3D"
                        )
        else:
            raise TypeError(
                f"Cannot assign value of type '{type(value).__name__}' to Vector3D component: only 'int' and 'float' are supported"
            )

    def __abs__(self) -> float:
        return self._mag

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, Vector3D):
            return self._x == other.x and self._y == other.y and self._z == other.z
        else:
            return False

    def __ne__(self, other: Any) -> bool:
        return not self.__eq__(other)

    def __neg__(self) -> Vector3D:
        return Vector3D(-self._x, -self._y, -self._z)

    def __pow__(self, other: int | float) -> float:
        if isinstance(other, (int, float)):
            return self._mag**other
        return NotImplemented

    def __add__(self, other: Vector3D) -> Vector3D:
        if isinstance(other, Vector3D):
            new_x = self._x + other.x
            new_y = self._y + other.y
            new_z = self._z + other.z
            return Vector3D(new_x, new_y, new_z)
        return NotImplemented

    def __sub__(self, other: Vector3D) -> Vector3D:
        if isinstance(other, Vector3D):
            new_x = self._x - other.x
            new_y = self._y - other.y
            new_z = self._z - other.z
            return Vector3D(new_x, new_y, new_z)
        return NotImplemented

    @overload
    def __mul__(self, other: int | float) -> Vector3D: ...

    @overload
    def __mul__(self, other: Vector3D) -> float: ...

    def __mul__(self, other: int | float | Vector3D) -> float | Vector3D:
        if isinstance(other, Vector3D):
            return self.dot(other)
        elif isinstance(other, (int, float)):
            new_x = self._x * other
            new_y = self._y * other
            new_z = self._z * other
            return Vector3D(new_x, new_y, new_z)
        return NotImplemented

    @overload
    def __rmul__(self, other: int | float) -> Vector3D: ...

    @overload
    def __rmul__(self, other: Vector3D) -> float: ...

    def __rmul__(self, other: int | float | Vector3D) -> float | Vector3D:
        return self.__mul__(other)

    def __truediv__(self, other: int | float) -> Vector3D:
        if not isinstance(other, (int, float)):
            return NotImplemented
        elif other == 0:
            raise ZeroDivisionError
        else:
            inv = 1 / other
            return self.__mul__(inv)

    def __iadd__(self, other: Vector3D) -> Vector3D:
        if isinstance(other, Vector3D):
            self._x += other.x
            self._y += other.y
            self.z += other.z
            return self
        return NotImplemented

    def __isub__(self, other: Vector3D) -> Vector3D:
        if isinstance(other, Vector3D):
            self._x -= other.x
            self._y -= other.y
            self.z -= other.z
            return self
        return NotImplemented

    def __imul__(self, other: int | float) -> Vector3D:
        if isinstance(other, (int, float)):
            self._x *= other
            self._y *= other
            self.z *= other
            return self
        else:
            return NotImplemented

    def __itruediv__(self, other: int | float) -> Vector3D:
        if isinstance(other, (int, float)):
            inv = 1 / other
            self._x *= inv
            self._y *= inv
            self.z *= inv
            return self
        else:
            return NotImplemented
