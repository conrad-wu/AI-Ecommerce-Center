import json

from modules.app_paths import resource_path


CONFIG_PATH = resource_path('templates', 'psd', 'template_config.json')


def load_template_config():
    try:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as file:
            data = json.load(file)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def get_template(template_name: str):
    template = load_template_config().get(template_name, {})
    return template if isinstance(template, dict) else {}


def build_layer_payload(product: dict, bullets=None):
    bullets = bullets or []

    return {
        'TITLE': f"{product.get('brand', '')} {product.get('model', '')}".strip(),
        'SUBTITLE': product.get('switch', ''),
        'SELLING_POINT_1': bullets[0] if len(bullets) > 0 else '',
        'SELLING_POINT_2': bullets[1] if len(bullets) > 1 else '',
        'SELLING_POINT_3': bullets[2] if len(bullets) > 2 else '',
        'SELLING_POINT_4': bullets[3] if len(bullets) > 3 else '',
        'SELLING_POINT_5': bullets[4] if len(bullets) > 4 else '',
        'PRODUCT_IMAGE': 'Replace with product image path',
        'LOGO': 'Replace with logo image path'
    }
