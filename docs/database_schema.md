# OpenCanvas BI — Olist relational schema

## Data source and scope

Nine historical Olist CSVs have been profiled in `data/`. The initial schema will cover the eight core CSVs (including category translations); the large geolocation CSV is deferred until a geographic analysis actually needs it. ZIP prefixes are retained in customer and seller records. Raw downloaded data is not part of Git. Do not mix synthetic evaluation fixtures into real business records.

## Entities and keys

| Table | Primary key | Foreign keys | Source rows |
|---|---|---|---:|
| customers | customer_id | — | 99,441 |
| categories | product_category_name | — | 73 distinct names across products and translations |
| products | product_id | product_category_name → categories (nullable) | 32,951 |
| sellers | seller_id | — | 3,095 |
| orders | order_id | customer_id → customers | 99,441 |
| order_items | (order_id, order_item_id) | order_id → orders; product_id → products; seller_id → sellers | 112,650 |
| order_payments | (order_id, payment_sequential) | order_id → orders | 103,886 |
| order_reviews | (review_id, order_id) | order_id → orders | 99,224 |

## Relationships

- Customer → orders (general one-to-many; the source has distinct per-order customer IDs). Use `customer_unique_id` to group repeat customers, not as the primary key: 96,096 distinct values across 99,441 rows.
- Category → products, product → order items, seller → order items.
- Order → items, payments, reviews. Do not directly join all three child tables before aggregation; fan-out can multiply totals.
- Geolocation has 1,000,163 rows but only 19,015 unique ZIP prefixes; a ZIP prefix is not a primary key or a direct one-to-one location reference. Defer geographic mapping and choose a deterministic ZIP aggregation later if needed.

## Column types and ingestion rules

- Identifiers and ZIP prefixes: text; preserve leading zeroes and identifier strings.
- Order, delivery, shipping and review timestamps: PostgreSQL `timestamp without time zone` because the source supplies no time zone. Leave source-missing timestamps null; do not assume UTC.
- Prices, freight and payment values: `numeric(12,2)`; observed amounts have at most two decimal places. Preserve source currency/context and do not silently relabel as EUR.
- Item/payment sequences, rating and installment counts, product lengths, photo counts and dimensions: integers (nullable as applicable); check source numeric representation during ingestion.
- Names, locations, status, payment type, and review text: text. Preserve empty review comments as null. Normalize only the two source spelling mistakes `product_name_lenght` and `product_description_lenght` to `product_name_length` and `product_description_length` with explicit ingestion mapping.
- Populate categories from the union of non-empty product category names and the translation file. Two category names are absent from translations (13 product rows); retain those names with nullable English labels. 610 products have no category and retain null foreign keys.
- `review_id` alone is not unique (98,410 distinct IDs across 99,224 reviews), but `(review_id, order_id)` is unique and complete. All other listed primary key combinations were verified unique and complete.
- Verified no unmatched required foreign keys for orders, order items, payments or reviews.

## Implementation sequencing

All eight SQLAlchemy models are implemented and verified. Alembic will manage physical tables and constraints; import parent tables before children. Validate row counts and foreign keys before using the data for analytics. Document metric definitions in a later task; avoid counting payment and item data together without explicit aggregation. The initial Alembic migration `92a5b83ab584` has been applied and verified. All eight business tables have been populated using `scripts/ingest_olist.py`; verified counts match the table above (550,761 total records, including 73 derived category rows). The loader is transactional, batched and rejects non-empty target tables to prevent duplicate imports.
