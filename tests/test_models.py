from app.database.base import Base
from app.database.models import OrderItem, OrderPayment, OrderReview, Product


def test_all_business_tables_are_registered():
    assert set(Base.metadata.tables) == {
        "categories",
        "customers",
        "order_items",
        "order_payments",
        "order_reviews",
        "orders",
        "products",
        "sellers",
    }


def test_composite_primary_keys():
    assert list(OrderItem.__table__.primary_key.columns.keys()) == [
        "order_id",
        "order_item_id",
    ]
    assert list(OrderPayment.__table__.primary_key.columns.keys()) == [
        "order_id",
        "payment_sequential",
    ]
    assert list(OrderReview.__table__.primary_key.columns.keys()) == [
        "review_id",
        "order_id",
    ]


def test_foreign_keys_resolve_and_category_is_nullable():
    actual = {
        (table.name, fk.parent.name, fk.column.table.name, fk.column.name)
        for table in Base.metadata.tables.values()
        for fk in table.foreign_keys
    }
    assert actual == {
        ("orders", "customer_id", "customers", "customer_id"),
        ("products", "product_category_name", "categories", "product_category_name"),
        ("order_items", "order_id", "orders", "order_id"),
        ("order_items", "product_id", "products", "product_id"),
        ("order_items", "seller_id", "sellers", "seller_id"),
        ("order_payments", "order_id", "orders", "order_id"),
        ("order_reviews", "order_id", "orders", "order_id"),
    }
    assert Product.__table__.c.product_category_name.nullable
