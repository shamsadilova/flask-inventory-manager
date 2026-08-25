"""Small dataclasses used to pass rows around instead of raw sqlite3.Row.

Keeping them dumb on purpose: no database access here, the repositories build
them and the services work with them.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Product:
    id: int
    sku: str
    name: str
    description: Optional[str]
    unit_price: float
    quantity: int
    reorder_level: int
    category_id: Optional[int]
    supplier_id: Optional[int]
    category_name: Optional[str] = None
    supplier_name: Optional[str] = None

    @property
    def stock_value(self) -> float:
        return round(self.unit_price * self.quantity, 2)

    @property
    def needs_reorder(self) -> bool:
        return self.quantity <= self.reorder_level

    @classmethod
    def from_row(cls, row) -> "Product":
        keys = row.keys()
        return cls(
            id=row["id"],
            sku=row["sku"],
            name=row["name"],
            description=row["description"],
            unit_price=row["unit_price"],
            quantity=row["quantity"],
            reorder_level=row["reorder_level"],
            category_id=row["category_id"],
            supplier_id=row["supplier_id"],
            category_name=row["category_name"] if "category_name" in keys else None,
            supplier_name=row["supplier_name"] if "supplier_name" in keys else None,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "sku": self.sku,
            "name": self.name,
            "description": self.description,
            "unit_price": self.unit_price,
            "quantity": self.quantity,
            "reorder_level": self.reorder_level,
            "category": self.category_name,
            "supplier": self.supplier_name,
            "stock_value": self.stock_value,
            "needs_reorder": self.needs_reorder,
        }


@dataclass
class Movement:
    id: int
    product_id: int
    change: int
    reason: str
    created_at: str
    username: Optional[str] = None
    product_name: Optional[str] = None

    @classmethod
    def from_row(cls, row) -> "Movement":
        keys = row.keys()
        return cls(
            id=row["id"],
            product_id=row["product_id"],
            change=row["change"],
            reason=row["reason"],
            created_at=row["created_at"],
            username=row["username"] if "username" in keys else None,
            product_name=row["product_name"] if "product_name" in keys else None,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "product_id": self.product_id,
            "product_name": self.product_name,
            "change": self.change,
            "reason": self.reason,
            "created_at": self.created_at,
            "user": self.username,
        }
