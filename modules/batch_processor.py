import pandas as pd

from modules.content_generator import (
    generate_amazon_title,
    generate_aplus_modules,
    generate_bullets,
    generate_description,
    generate_image_prompts,
    generate_temu_points,
    generate_tiktok_points,
)


INPUT_COLUMNS = [
    'sku', 'brand', 'model', 'category', 'layout', 'switch', 'connection',
    'language', 'color', 'battery', 'rgb', 'platform'
]

REQUIRED_COLUMNS = ('brand', 'model')

OUTPUT_COLUMNS = [
    'SKU', 'Brand', 'Model', 'Amazon Title',
    'Bullet 1', 'Bullet 2', 'Bullet 3', 'Bullet 4', 'Bullet 5',
    'Product Description', 'TEMU Selling Points', 'TikTok Selling Points',
    'A+ Module 1', 'A+ Module 2', 'A+ Module 3', 'A+ Module 4', 'A+ Module 5',
    'Amazon Main Image Prompt', 'A+ Hero Prompt', 'Lifestyle Prompt',
    'TikTok Ad Prompt',
]


def _get(row, key: str) -> str:
    value = row.get(key, '')
    if value is None:
        return ''
    try:
        if pd.isna(value):
            return ''
    except (TypeError, ValueError):
        pass
    return str(value).strip()


def _normalize_dataframe(df):
    df = df.copy()
    df.columns = [str(col).strip().lower() for col in df.columns]
    df = df.loc[:, ~df.columns.duplicated()]

    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(
            'Excel file is missing required column(s): '
            + ', '.join(missing)
            + '. Required columns are: brand, model.'
        )
    return df


def row_to_product(row) -> dict:
    return {
        'sku': _get(row, 'sku'),
        'brand': _get(row, 'brand'),
        'model': _get(row, 'model'),
        'category': _get(row, 'category'),
        'layout': _get(row, 'layout'),
        'switch': _get(row, 'switch'),
        'connection': _get(row, 'connection'),
        'language': _get(row, 'language'),
        'color': _get(row, 'color'),
        'battery': _get(row, 'battery'),
        'rgb': _get(row, 'rgb'),
        'platform': _get(row, 'platform'),
    }


def process_excel(input_file: str, output_file: str):
    df = _normalize_dataframe(pd.read_excel(input_file))

    results = []

    for _, row in df.iterrows():
        product = row_to_product(row)

        # Skip blank rows and rows with no identifiable product. Without
        # this, defaults would invent a generic keyboard listing.
        if not any(product.values()):
            continue
        if not product['brand'] and not product['model']:
            continue

        bullets = generate_bullets(product)
        aplus = generate_aplus_modules(product)
        image_prompts = generate_image_prompts(product)

        results.append({
            'SKU': product['sku'],
            'Brand': product['brand'],
            'Model': product['model'],
            'Amazon Title': generate_amazon_title(product),
            'Bullet 1': bullets[0] if len(bullets) > 0 else '',
            'Bullet 2': bullets[1] if len(bullets) > 1 else '',
            'Bullet 3': bullets[2] if len(bullets) > 2 else '',
            'Bullet 4': bullets[3] if len(bullets) > 3 else '',
            'Bullet 5': bullets[4] if len(bullets) > 4 else '',
            'Product Description': generate_description(product),
            'TEMU Selling Points': '\n'.join(generate_temu_points(product)),
            'TikTok Selling Points': '\n'.join(generate_tiktok_points(product)),
            'A+ Module 1': aplus.get('module1_hero', ''),
            'A+ Module 2': aplus.get('module2_switch', ''),
            'A+ Module 3': aplus.get('module3_layout', ''),
            'A+ Module 4': aplus.get('module4_connection', ''),
            'A+ Module 5': aplus.get('module5_specs', ''),
            'Amazon Main Image Prompt': image_prompts.get('amazon_main_image', ''),
            'A+ Hero Prompt': image_prompts.get('aplus_hero', ''),
            'Lifestyle Prompt': image_prompts.get('lifestyle', ''),
            'TikTok Ad Prompt': image_prompts.get('tiktok_ad', ''),
        })

    pd.DataFrame(results, columns=OUTPUT_COLUMNS).to_excel(output_file, index=False)
    return output_file


def create_sample_excel(output_file: str):
    sample = pd.DataFrame([
        {
            'sku': 'AK820MAX-DE-GWY',
            'brand': 'AJAZZ',
            'model': 'AK820 MAX',
            'category': 'Keyboard',
            'layout': '75%',
            'switch': 'Magnetic Switch',
            'connection': 'Wired',
            'language': 'German QWERTZ',
            'color': 'Grey White Yellow',
            'battery': 'N/A',
            'rgb': 'RGB',
            'platform': 'Amazon',
        },
        {
            'sku': 'AJ139V2MC-BK',
            'brand': 'AJAZZ',
            'model': 'AJ139 V2 MC',
            'category': 'Mouse',
            'layout': 'Mouse',
            'switch': 'Gaming Mouse Switch',
            'connection': '2.4G / USB-C / Bluetooth',
            'language': 'Universal',
            'color': 'Black',
            'battery': 'Rechargeable',
            'rgb': 'No RGB',
            'platform': 'Amazon',
        },
    ])
    sample.to_excel(output_file, index=False)
    return output_file
