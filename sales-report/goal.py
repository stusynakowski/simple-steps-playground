"""The goal of sales-report in plain pandas: what each sheet should hold.

No Simple Steps here. goal.md says the same in words.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px

DATA = Path(__file__).parent / "data"


def priced_orders() -> dict:
    orders = pd.read_csv(DATA / "orders.csv")
    products = pd.read_csv(DATA / "products.csv")
    priced = orders.merge(products, on="product", how="left", validate="many_to_one")
    with_revenue = priced.assign(revenue=priced.price * priced.quantity)
    return {"orders": orders, "products": products, "priced": priced, "with_revenue": with_revenue}


def monthly_revenue() -> dict:
    sheets = priced_orders()
    sales = sheets["with_revenue"]
    by_month = sales.groupby("month", sort=False, as_index=False)["revenue"].sum()
    by_region = sales.groupby("region", sort=False, as_index=False)["revenue"].sum()
    return {
        **sheets,
        "by_month": by_month,
        "month_chart": px.bar(by_month, x="month", y="revenue"),
        "by_region": by_region,
        "best_region": by_region.sort_values("revenue", ascending=False, kind="stable"),
    }


def top_products() -> dict:
    sheets = priced_orders()
    priced = sheets["priced"]
    with_profit = priced.assign(profit=(priced.price - priced.cost) * priced.quantity)
    by_product = with_profit.groupby("product", sort=False, as_index=False)["profit"].sum()
    ranked = by_product.sort_values("profit", ascending=False, kind="stable")
    return {
        **sheets,
        "with_profit": with_profit,
        "by_product": by_product,
        "ranked": ranked,
        "top_three": ranked.head(3),
        "chart": px.bar(ranked, x="product", y="profit"),
        "big_orders": sheets["with_revenue"].query("revenue >= 100"),
    }


GOALS = {"monthly-revenue": monthly_revenue, "top-products": top_products}
