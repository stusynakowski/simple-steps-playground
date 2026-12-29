"""Tools that are slow or fail on purpose, always in the same way.

They stand in for web services, and use no network.
"""

import time
from collections import Counter

from SIMPLE_STEPS import simple_step_tool

CITIES = {"1": "Lisbon", "3": "Coimbra", "4": "Porto", "8": "Faro", "9": "Funchal"}
_asked: Counter = Counter()


@simple_step_tool(category="Services")
def look_up_city(postcode: int) -> str:
    """The city of a postcode; fails for a postcode nobody uses.

    Args:
        postcode: a four-digit postcode.
    """
    try:
        return CITIES[str(postcode)[0]]
    except KeyError:
        raise ValueError(f"no city has postcode {postcode}") from None


@simple_step_tool(category="Services")
def busy_credit_check(customer_id: str) -> int:
    """A credit score from a busy service: every other request for a customer fails.

    Args:
        customer_id: the customer to check.
    """
    _asked[customer_id] += 1
    if _asked[customer_id] % 2:
        raise ConnectionError("the service is busy, try again")
    return 500 + 37 * int(customer_id[1:])


@simple_step_tool(category="Services")
def slow_greeting(name: str, seconds: float = 0.3) -> str:
    """A greeting that takes a while, to watch rows fill in.

    Args:
        name: who to greet.
        seconds: how long each greeting takes.
    """
    time.sleep(min(max(seconds, 0), 10))
    return f"Hello {name}"


@simple_step_tool(category="Services")
def shipping_label(name: str, city: str) -> str:
    """A shipping label for a customer.

    Args:
        name: the customer's name.
        city: the customer's city.
    """
    return f"{name}, {city}"
