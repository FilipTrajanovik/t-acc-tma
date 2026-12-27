from enum import Enum


class Role(str, Enum):
    OWNER = "owner"
    SUPERADMIN = "superadmin"
    ADMIN = "admin"
    CLIENT = "client"

    def outranks(self, other: "Role") -> bool:
        order = [Role.CLIENT, Role.ADMIN, Role.SUPERADMIN, Role.OWNER]
        return order.index(self) > order.index(other)
