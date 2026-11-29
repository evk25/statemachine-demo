from dataclasses import dataclass, field
from pathlib import Path
import yaml
from pyray import *

NAMED_COLORS: dict[str, Color] = {
    "DARKGRAY": DARKGRAY,
    "GRAY": GRAY,
    "LIGHTGRAY": LIGHTGRAY,
    "SKYBLUE": SKYBLUE,
    "BLUE": BLUE,
    "RED": RED,
    "GREEN": GREEN,
    "ORANGE": ORANGE,
    "PURPLE": PURPLE,
}


def _parse_color(value: str | list[int] | None, default: Color) -> Color:
    if value is None:
        return default
    if isinstance(value, str):
        return NAMED_COLORS.get(value.upper(), default)
    if isinstance(value, list) and len(value) in (3, 4):
        r, g, b = value[:3]
        a = value[3] if len(value) == 4 else 255
        return Color(int(r), int(g), int(b), int(a))
    return default


@dataclass
class Solid:
    rect: Rectangle
    color: Color = DARKGRAY


@dataclass
class JumpThru:
    """One-way Platform"""

    rect: Rectangle
    color: Color = SKYBLUE


@dataclass
class World:
    solids: list[Solid] = field(default_factory=list)
    jump_thrus: list[JumpThru] = field(default_factory=list)
    spawn: tuple[float, float] = (400.0, 280.0)

    @classmethod
    def from_yaml(cls, path: str | Path) -> "World":
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}

        spawn_data = data.get("spawn", {})
        spawn = (
            float(spawn_data.get("x", 400.0)),
            float(spawn_data.get("y", 280.0)),
        )

        solids = [
            Solid(
                rect=Rectangle(
                    float(item["x"]),
                    float(item["y"]),
                    float(item["width"]),
                    float(item["height"]),
                ),
                color=_parse_color(item.get("color"), DARKGRAY),
            )
            for item in data.get("solids", [])
        ]

        jump_thrus = [
            JumpThru(
                rect=Rectangle(
                    float(item["x"]),
                    float(item["y"]),
                    float(item["width"]),
                    float(item["height"]),
                ),
                color=_parse_color(item.get("color"), SKYBLUE),
            )
            for item in data.get("jump_thrus", [])
        ]

        return cls(solids=solids, jump_thrus=jump_thrus, spawn=spawn)

    @classmethod
    def create_demo_level(cls) -> "World":
        default_path = Path(__file__).resolve().parent / "levels" / "test_arena.yaml"
        return cls.from_yaml(default_path)

    def collide_solid(self, rect: Rectangle) -> Solid | None:
        for solid in self.solids:
            if check_collision_recs(rect, solid.rect):
                return solid
        return None

    def collide_jump_thru_below(self, rect: Rectangle) -> JumpThru | None:
        """Check 1px below rect for a one-way platform we are currently above"""
        shifted = Rectangle(rect.x, rect.y + 1, rect.width, rect.height)
        bottom = rect.y + rect.height
        for jt in self.jump_thrus:
            if bottom <= jt.rect.y and check_collision_recs(shifted, jt.rect):
                return jt
        return None

    def on_ground(self, hitbox: Rectangle, vy: float = 0.0) -> bool:
        below = Rectangle(hitbox.x, hitbox.y + 1, hitbox.width, hitbox.height)
        if self.collide_solid(below) is not None:
            return True
        if vy >= 0.0 and self.collide_jump_thru_below(hitbox) is not None:
            return True
        return False

    def wall_check(self, hitbox: Rectangle, direction: int, dist: int = 3) -> bool:
        shifted = Rectangle(
            hitbox.x + direction * dist, hitbox.y, hitbox.width, hitbox.height
        )
        return self.collide_solid(shifted) is not None

    def draw(self) -> None:
        for solid in self.solids:
            draw_rectangle_rec(solid.rect, solid.color)
        for jt in self.jump_thrus:
            draw_rectangle_rec(jt.rect, jt.color)
