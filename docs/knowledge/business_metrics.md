# OpenCanvas BI — Business metric definitions

These are project-defined analytical conventions for the historical Olist dataset, not official Olist business policies. Calculate metric values from authorized business tables at query time; do not treat documentation as live numerical evidence. Amounts retain the source currency and are not converted.

## Total orders

- Meaning: Number of distinct orders recorded in the dataset, across all order statuses unless a filter is requested.
- Source: `orders.order_id`.
- Calculation: Count distinct order IDs. When joining to one-to-many child tables, preserve distinct order IDs to prevent double counting.

## Delivered orders

- Meaning: Orders whose recorded order status is delivered.
- Source: `orders.order_id`, `orders.order_status`.
- Calculation: Count distinct order IDs where `orders.order_status = 'delivered'`.
- Do not use the presence of a delivery timestamp as a substitute for delivered status. Some status and timestamp records are inconsistent or incomplete.

## Canceled orders and cancellation rate

- Meaning: Orders whose recorded status is canceled; cancellation rate is their proportion of all orders in the same requested population.
- Source: `orders.order_id`, `orders.order_status`.
- Calculation: Count distinct canceled order IDs where `order_status = 'canceled'`; divide by the distinct total order count and multiply by 100 for the percentage. A zero denominator produces an undefined rate, not zero percent.

## Unique customers

- Meaning: Distinct customers represented by the source's persistent customer identifier.
- Source: `customers.customer_unique_id`.
- Calculation: Count distinct `customer_unique_id` values. Do not equate this with `customer_id`, which identifies the customer record associated with an order.

## Total recorded payment value

- Meaning: Sum of recorded payment amounts, regardless of payment method or order status unless the user explicitly requests a filter.
- Source: `order_payments.payment_value`; payment grain is `(order_id, payment_sequential)`.
- Calculation: Sum `payment_value`. For a requested order-status filter, join `order_payments.order_id` to `orders.order_id` and apply the requested status.
- Do not add item prices or freight values to payment value: these are different measures. Recorded payments are not verified net revenue or profit.

## Payment value by payment type

- Meaning: Total recorded payment value grouped by the payment method recorded on each payment row.
- Source: `order_payments.payment_type`, `order_payments.payment_value`.
- Calculation: Group by `payment_type` and sum `payment_value` for each group. Include all recorded payment types unless the question explicitly restricts them; do not assume there are payments only for delivered orders.

## Average recorded payment per order

- Meaning: Average recorded payment value per order with at least one payment record in the selected population.
- Source: `order_payments.order_id`, `order_payments.payment_value`.
- Calculation: Sum payment values divided by the number of distinct order IDs represented by the relevant payment rows. A zero denominator produces an undefined result.
- Do not use the average of individual payment rows as an average per order.

## Gross merchandise value (GMV)

- Meaning: For this project, the sum of listed order item prices, excluding freight, across the selected order population.
- Source: `order_items.price`; item grain is `(order_id, order_item_id)`.
- Calculation: Sum `order_items.price`. Apply an order status filter only if requested. Do not describe this as net revenue or profit.

## Freight value

- Meaning: Sum of the freight values recorded for order items in the selected population.
- Source: `order_items.freight_value`.
- Calculation: Sum freight value at the item grain. Keep freight separate from the item-price measure unless a combined measure is requested.

## Customer state and seller state

- Customer state is the state recorded on `customers.customer_state` and requires the relationship `orders.customer_id = customers.customer_id` when analyzing orders.
- Seller state is the state recorded on `sellers.seller_state` and requires the relationship `order_items.seller_id = sellers.seller_id` when analyzing items.
- For item prices by customer state, traverse `order_items.order_id = orders.order_id` and then `orders.customer_id = customers.customer_id`. Keep any order-status filter on `orders.order_status`.
- Do not substitute seller state for customer state.

## Delivery time

- Meaning: Elapsed calendar time from purchase to customer delivery, expressed in days, for orders marked delivered with both timestamps available and a nonnegative duration.
- Source: `orders.order_purchase_timestamp`, `orders.order_delivered_customer_date`, `orders.order_status`.
- Calculation: Customer delivery timestamp minus purchase timestamp; convert elapsed time to days and report the requested summary. Exclude missing or invalid durations, and report exclusions where relevant. Source timestamps have no supplied time zone.

## Average review score

- Meaning: Mean recorded review score across review records in the selected population.
- Source: `order_reviews.review_score`; review grain is `(review_id, order_id)`.
- Calculation: Average `review_score`. This is a review-record-weighted average, not automatically an order-weighted or customer-weighted average.

## Aggregation and data limitations

- Respect the grain of each table. Joining multiple one-to-many child tables (items, payments, reviews) can multiply records. Aggregate each measure at the appropriate grain before combining it with another child-table measure.
- For time-based order metrics, use `orders.order_purchase_timestamp` unless the question identifies a different event date.
- Refunds, operating costs, profit, inventory, marketing spend and customer traffic are not available in the initial dataset. Do not fabricate these metrics. Geolocation detail is deferred.
- Live database schema is authoritative for column names and foreign keys. These definitions specify analytical conventions; executable numerical evidence must come from authorized SQL results.
