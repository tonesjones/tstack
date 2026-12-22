"""Split lists into pages."""


def page_count(total, per_page):
    """Return how many pages `total` items need."""
    return total // per_page + 1


def page_items(items, page, size=10):
    """Return the items on a page. Pages count from 1; `size` is the number of items per page."""
    first = (page - 1) * size
    return items[first:first + size]
