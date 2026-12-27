from datetime import datetime
from decimal import Decimal

import pytest

from app.database.models import OrderItem, Product
from scripts.ingest_olist import PRODUCT_COLUMN_MAPPING, category_rows, convert_row


def test_product_conversion_preserves_nulls_and_corrects_source_spelling():
    row = {
        "product_id": "p1",
        "product_category_name": "",
        "product_name_lenght": "12.0",
        "product_description_lenght": "",
        "product_photos_qty": "1.0",
        "product_weight_g": "500.0",
        "product_length_cm": "10.0",
        "product_height_cm": "5.0",
        "product_width_cm": "8.0",
    }
    converted = convert_row(Product.__table__, row, PRODUCT_COLUMN_MAPPING)
    assert converted["product_category_name"] is None
    assert converted["product_name_length"] == 12
    assert converted["product_description_length"] is None
    assert converted["product_weight_g"] == 500


def test_order_item_conversion_preserves_exact_money_and_timestamp():
    row = {
        "order_id": "o1",
        "order_item_id": "1",
        "product_id": "p1",
        "seller_id": "s1",
        "shipping_limit_date": "2018-01-02 12:00:00",
        "price": "12.34",
        "freight_value": "3.45",
    }
    converted = convert_row(OrderItem.__table__, row)
    assert converted["price"] == Decimal("12.34")
    assert converted["shipping_limit_date"] == datetime(2018, 1, 2, 12)
    row["order_id"] = ""
    with pytest.raises(ValueError, match="order_items.order_id"):
        convert_row(OrderItem.__table__, row)


def test_categories_preserve_untranslated_names(tmp_path):
    (tmp_path / "product_category_name_translation.csv").write_text(
        "product_category_name,product_category_name_english\nknown,Known\n",
        encoding="utf-8",
    )
    (tmp_path / "olist_products_dataset.csv").write_text(
        "product_id,product_category_name\np1,known\np2,missing\np3,\n",
        encoding="utf-8",
    )
    assert list(category_rows(tmp_path)) == [
        {"product_category_name": "known", "product_category_name_english": "Known"},
        {"product_category_name": "missing", "product_category_name_english": None},
    ]
