import sqlite3
from contextlib import closing
from pathlib import Path

from modules.app_paths import database_path


# Kept as a module-level value for compatibility (and easy test overrides).
# database_path() keeps data/products.db in development and uses a
# persistent per-user directory in packaged builds.
DB_PATH = database_path()

PRODUCT_FIELDS = [
    'sku', 'brand', 'model', 'category', 'layout', 'switch', 'connection',
    'language', 'color', 'battery', 'rgb', 'weight', 'dimensions', 'platform', 'notes'
]

_CREATE_TABLE_SQL = '''
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku TEXT UNIQUE,
    brand TEXT,
    model TEXT,
    category TEXT,
    layout TEXT,
    switch TEXT,
    connection TEXT,
    language TEXT,
    color TEXT,
    battery TEXT,
    rgb TEXT,
    weight TEXT,
    dimensions TEXT,
    platform TEXT,
    notes TEXT
)
'''


def get_connection():
    path = Path(DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(path)


def _init_connection(conn):
    conn.execute(_CREATE_TABLE_SQL)


def init_database():
    with closing(get_connection()) as conn:
        with conn:
            _init_connection(conn)


def _clean(value) -> str:
    if value is None:
        return ''
    return str(value).strip()


def upsert_product(product: dict):
    data = {field: _clean(product.get(field, '')) for field in PRODUCT_FIELDS}

    if not data['sku'] and not data['brand'] and not data['model']:
        raise ValueError(
            'Cannot save product: provide at least a SKU, brand, or model.'
        )

    if not data['sku']:
        parts = [data['brand'], data['model'], data['color']]
        data['sku'] = '-'.join(part for part in parts if part).replace(' ', '_')

    placeholders = ', '.join(['?'] * len(PRODUCT_FIELDS))
    update_clause = ', '.join(
        f'{field}=excluded.{field}' for field in PRODUCT_FIELDS if field != 'sku'
    )

    with closing(get_connection()) as conn:
        with conn:
            _init_connection(conn)
            conn.execute(
                f'''
                INSERT INTO products ({', '.join(PRODUCT_FIELDS)})
                VALUES ({placeholders})
                ON CONFLICT(sku) DO UPDATE SET {update_clause}
                ''',
                [data[field] for field in PRODUCT_FIELDS],
            )
    return data['sku']


def list_products():
    with closing(get_connection()) as conn:
        with conn:
            _init_connection(conn)
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            'SELECT * FROM products ORDER BY brand, model, sku'
        ).fetchall()
    return [dict(row) for row in rows]


def find_product_by_sku(sku: str):
    with closing(get_connection()) as conn:
        with conn:
            _init_connection(conn)
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            'SELECT * FROM products WHERE sku = ?', (_clean(sku),)
        ).fetchone()
    return dict(row) if row else None


def _escape_like(value: str) -> str:
    return (
        value.replace('\\', '\\\\')
        .replace('%', '\\%')
        .replace('_', '\\_')
    )


def search_products(keyword: str):
    keyword = _clean(keyword)
    if not keyword:
        return list_products()

    pattern = f'%{_escape_like(keyword)}%'
    with closing(get_connection()) as conn:
        with conn:
            _init_connection(conn)
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            '''
            SELECT * FROM products
            WHERE sku LIKE ? ESCAPE '\\'
               OR brand LIKE ? ESCAPE '\\'
               OR model LIKE ? ESCAPE '\\'
               OR category LIKE ? ESCAPE '\\'
               OR notes LIKE ? ESCAPE '\\'
            ORDER BY brand, model, sku
            ''',
            (pattern, pattern, pattern, pattern, pattern),
        ).fetchall()
    return [dict(row) for row in rows]
