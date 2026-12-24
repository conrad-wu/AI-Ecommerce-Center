import json

from modules.app_paths import resource_path


LIBRARY_PATH = resource_path('data', 'product_library.json')


def load_product_library() -> dict:
    """Load the bundled product library, returning {} if it is unusable.

    A missing or malformed JSON file must not prevent the desktop app
    from starting; the user can still enter product details manually.
    """
    try:
        with open(LIBRARY_PATH, 'r', encoding='utf-8') as file:
            data = json.load(file)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def get_product_names():
    return list(load_product_library().keys())


def get_product_by_name(name: str) -> dict:
    product = load_product_library().get(name, {})
    return product if isinstance(product, dict) else {}
