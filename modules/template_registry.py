import json

from modules.app_paths import resource_path

REGISTRY_PATH = resource_path('templates', 'psd', 'template_registry.json')


def load_registry():
    try:
        with open(REGISTRY_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def get_template_names():
    return list(load_registry().keys())


def get_template(name: str):
    template = load_registry().get(name, {})
    return template if isinstance(template, dict) else {}
