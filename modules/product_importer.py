import pandas as pd

from modules.product_database import PRODUCT_FIELDS, upsert_product


REQUIRED_COLUMNS = ('brand', 'model')


def _clean(value):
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
    # Keep the first occurrence if a spreadsheet repeats a column name;
    # otherwise row.get() can return a Series instead of a scalar.
    df = df.loc[:, ~df.columns.duplicated()]

    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(
            'Excel file is missing required column(s): '
            + ', '.join(missing)
            + '. Required columns are: brand, model.'
        )
    return df


def import_products_from_excel(input_file: str):
    df = _normalize_dataframe(pd.read_excel(input_file))

    imported = []
    for _, row in df.iterrows():
        product = {field: _clean(row.get(field, '')) for field in PRODUCT_FIELDS}

        # Skip blank spacer rows and rows that cannot identify a product.
        if not any(product.values()):
            continue
        if not product['brand'] and not product['model']:
            continue

        imported.append(upsert_product(product))

    return imported


def create_product_import_template(output_file: str):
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
            'weight': '',
            'dimensions': '',
            'platform': 'Amazon',
            'notes': 'Sample product for import'
        }
    ])
    sample.to_excel(output_file, index=False)
    return output_file
