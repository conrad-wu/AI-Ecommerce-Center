import json
import re
from datetime import datetime
from pathlib import Path

from modules.content_generator import generate_image_prompts, generate_markdown


def _safe_name(text) -> str:
    """Make a filesystem-safe folder name, preserving unicode letters.

    Chinese model names therefore remain readable instead of collapsing
    to an empty string. Symbols and path separators become underscores.
    """
    text = '' if text is None else str(text).strip()
    text = re.sub(r'[^\w-]+', '_', text, flags=re.UNICODE)
    text = re.sub(r'_+', '_', text).strip('_-')
    return text or 'product'


def _package_folder_name(product: dict) -> str:
    sku = str(product.get('sku') or '').strip()
    model = str(product.get('model') or '').strip()

    if sku and model and sku.lower() not in model.lower():
        return _safe_name(f'{model}_{sku}')
    return _safe_name(sku or model)


def _unique_output_dir(output_root, folder_name: str) -> Path:
    root = Path(output_root)
    root.mkdir(parents=True, exist_ok=True)

    candidate = root / folder_name
    suffix = 2
    while True:
        try:
            candidate.mkdir(parents=False, exist_ok=False)
            return candidate
        except FileExistsError:
            candidate = root / f'{folder_name}_{suffix}'
            suffix += 1


def export_material_package(product: dict, output_root: str = 'output', markdown: str = None) -> str:
    """Export a material package without overwriting an existing one.

    If ``markdown`` is provided it is written verbatim. This lets the
    desktop app export exactly the AI-generated text the user saw,
    instead of silently regenerating local-template copy.
    """
    output_dir = _unique_output_dir(output_root, _package_folder_name(product))

    listing_markdown = markdown if markdown is not None else generate_markdown(product)
    image_prompts = generate_image_prompts(product)

    listing_path = output_dir / 'listing.md'
    prompts_path = output_dir / 'image_prompts.txt'
    assets_path = output_dir / 'assets.json'

    listing_path.write_text(listing_markdown, encoding='utf-8')

    prompts_text = '\n\n'.join([
        f'{key}:\n{value}' for key, value in image_prompts.items()
    ])
    prompts_path.write_text(prompts_text, encoding='utf-8')

    assets = {
        'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'product': product,
        'files': {
            'listing': str(listing_path),
            'image_prompts': str(prompts_path),
            'assets': str(assets_path),
        },
        'psd_layer_naming_guide': {
            'product_image': 'PRODUCT_IMAGE',
            'title': 'TITLE',
            'selling_point_1': 'SELLING_POINT_1',
            'selling_point_2': 'SELLING_POINT_2',
            'selling_point_3': 'SELLING_POINT_3',
            'logo': 'LOGO',
            'background': 'BACKGROUND'
        }
    }
    assets_path.write_text(json.dumps(assets, ensure_ascii=False, indent=2), encoding='utf-8')

    return str(output_dir)
