"""Build Gumroad product-page CLI arguments safely for IDs beginning with '-'.

The '--' end-of-options marker must precede the product ID; CLI flags stay before it.
"""
from __future__ import annotations


def product_page_command(action: str, product_id: str, *positionals: str, flags: tuple[str, ...] = ()) -> list[str]:
    if action not in {"preview", "publish", "url"}:
        raise ValueError(f"Unsupported product page action: {action}")
    if not product_id:
        raise ValueError("A canonical Gumroad product ID is required")
    return [
        "gumroad", "products", "page", action,
        *flags,
        "--", product_id,
        *positionals,
    ]
