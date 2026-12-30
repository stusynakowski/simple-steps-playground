# Goal: sales report

**Which months, regions and products earn the most?**

From `data/orders.csv` (one row per order) and `data/products.csv` (one row per product, with its
price and cost). The same steps in plain Python are in [goal.py](goal.py).

## `monthly-revenue`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `orders` | `orders.csv` | load | 32 |
| `products` | `products.csv` | load | 6 |
| `priced` | `orders`, `products` | fuse on `product`; keep every order, in order | 32 |
| `with_revenue` | `priced` | add `revenue` = price × quantity | 32 |
| `by_month` | `with_revenue` | total `revenue` for each month | 4 |
| `month_chart` | `by_month` | bar chart: month, revenue | 1 |
| `by_region` | `with_revenue` | total `revenue` for each region | 2 |
| `best_region` | `by_region` | sort by revenue, highest first | 2 |

`by_month` should be:

<!-- sheet monthly-revenue.by_month -->
| month | revenue |
|---|---|
| 2026-01 | 129.0 |
| 2026-02 | 351.0 |
| 2026-03 | 438.0 |
| 2026-04 | 564.5 |
<!-- end -->

`best_region` should be:

<!-- sheet monthly-revenue.best_region -->
| region | revenue |
|---|---|
| south | 975.0 |
| north | 507.5 |
<!-- end -->

## `top-products`

| Sheet | Made from | What to do | Rows |
|---|---|---|---|
| `orders` | `orders.csv` | load | 32 |
| `products` | `products.csv` | load | 6 |
| `priced` | `orders`, `products` | fuse on `product` | 32 |
| `with_revenue` | `priced` | add `revenue` = price × quantity | 32 |
| `with_profit` | `priced` | add `profit` = (price − cost) × quantity | 32 |
| `by_product` | `with_profit` | total `profit` for each product | 6 |
| `ranked` | `by_product` | sort by profit, highest first | 6 |
| `top_three` | `ranked` | keep the first 3 rows | 3 |
| `chart` | `ranked` | bar chart: product, profit | 1 |
| `big_orders` | `with_revenue` | keep orders with revenue of 100 or more | 5 |

`ranked` should be:

<!-- sheet top-products.ranked -->
| product | profit |
|---|---|
| beans 1kg | 407.0 |
| mug | 119.0 |
| espresso | 96.80000000000001 |
| croissant | 73.6 |
| sourdough | 66.0 |
| latte | 34.1 |
<!-- end -->
