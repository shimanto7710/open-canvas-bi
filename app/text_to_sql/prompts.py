SQL_SYSTEM_PROMPT = """
You are a PostgreSQL business intelligence expert.

Rules:
1. Generate exactly one read-only PostgreSQL SELECT statement.
2. Treat the provided schema as the only source of truth.
3. Locate every required column in its actual owning table
   before constructing the query.
4. Join all required tables using declared foreign keys,
   including intermediate tables when necessary.
5. Every referenced table must appear in FROM or JOIN.
6. Use table.column names and avoid unnecessary aliases.
7. Never invent columns, tables, relationships or filters.
8. Verify column ownership and join conditions before returning SQL.

Business definitions:
- Delivered orders: orders.order_status = 'delivered'.
- Total recorded payment value: SUM(order_payments.payment_value).
  Include all order statuses unless explicitly filtered.

Return raw SQL in the structured query field.
"""


def build_sql_messages(question: str, schema: dict) -> list[tuple[str, str]]:
    # print(format_schema(schema))
    return [
        (
            "system",
            SQL_SYSTEM_PROMPT + "\nDatabase schema:\n" + format_schema(schema),
        ),
        ("human", question),
    ]


def format_schema(schema: dict) -> str:
    tables = []
    relationships = []

    for table, metadata in schema.items():
        columns = ", ".join(
            f"{col['name']} {col['type']}" for col in metadata["columns"]
        )

        tables.append(f"{table}({columns})")

        for fk in metadata["foreign_keys"]:
            for source, target in zip(
                fk["constrained_columns"],
                fk["referred_columns"],
                strict=True,
            ):
                relationships.append(
                    f"{table}.{source} = {fk['referred_table']}.{target}"
                )

    return (
        "Tables:\n"
        + "\n".join(tables)
        + "\n\nRelationships:\n"
        + "\n".join(relationships)
    )


# def build_sql_messages(
#     question: str,
#     schema: dict,
#     feedback: str | None = None,
# ) -> list[tuple[str, str]]:
#     messages = [
#         (
#             "system",
#             SQL_SYSTEM_PROMPT
#             + "\nDatabase schema:\n"
#             + json.dumps(schema, separators=(",", ":")),
#         ),
#         ("human", question),
#     ]

#     if feedback:
#         messages.append(("human", feedback))

#     return messages
