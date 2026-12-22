_WIDTHS = (32,)
_ACCESSES = ("RW", "RO")


class Memory:
    """A memory (SRAM, DDR bank, ...) mapped into a RegisterSystem. Described
    for software and verification only; no hardware is generated for it."""

    def __init__(
        self,
        name: str,
        depth: int,
        width: int = 32,
        access: str = "RW",
        description: str = "",
        metadata: dict = None,
    ):
        self.name = name
        self.depth = depth
        self.width = width
        self.access = access
        self.description = description
        self.metadata = metadata or {}

    @property
    def address_space(self) -> int:
        return self.depth * (self.width // 8)

    def to_system_child(self, offset, address_space=None, name=None, description=""):
        from .system import SystemChild

        return SystemChild(
            kind="memory",
            file=None,
            obj=self,
            name=name or self.name,
            offset=offset,
            address_space=self.address_space if address_space is None else address_space,
            description=description or self.description,
        )

    def _validate(self):
        errors = []
        if not isinstance(self.depth, int) or self.depth < 1:
            errors.append(f"depth must be a positive integer, got {self.depth!r}")
        if self.width not in _WIDTHS:
            errors.append(f"width must be one of {list(_WIDTHS)}, got {self.width!r}")
        if self.access not in _ACCESSES:
            errors.append(f"access must be one of {list(_ACCESSES)}, got {self.access!r}")

        if errors:
            raise ValueError(f"Memory {self.name} validation failed:\n  - " + "\n  - ".join(errors))
