import tempfile
import unittest
from pathlib import Path

from modules import product_database, product_library
from modules.asset_exporter import _safe_name, export_material_package
from modules.content_generator import (
    generate_amazon_title,
    generate_aplus_modules,
    generate_bullets,
    generate_description,
    generate_image_prompts,
    generate_markdown,
    generate_temu_points,
    generate_tiktok_points,
)


class ContentGeneratorTests(unittest.TestCase):
    def test_blank_and_none_values_use_defaults(self):
        title = generate_amazon_title({
            'brand': '',
            'model': None,
            'layout': '   ',
            'switch': '',
            'connection': None,
            'language': '',
            'color': '',
        })

        self.assertEqual(
            title,
            'AJAZZ Keyboard Mechanical Gaming Keyboard, 75% Layout, '
            'Mechanical Switch, USB-C, US Layout',
        )
        self.assertNotIn(', ,', title)

    def test_keyboard_copy_is_preserved(self):
        product = {
            'brand': 'AJAZZ',
            'model': 'AK820 MAX',
            'category': 'Keyboard',
            'layout': '75%',
            'switch': 'Magnetic Switch',
            'connection': 'Wired',
            'language': 'German QWERTZ',
            'color': 'Grey White Yellow',
        }

        self.assertIn('Mechanical Gaming Keyboard', generate_amazon_title(product))
        self.assertIn('keyboard ASMR', ' '.join(generate_tiktok_points(product)))

    def test_mouse_copy_does_not_use_keyboard_language(self):
        product = {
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
        }

        combined = '\n'.join([
            generate_amazon_title(product),
            *generate_bullets(product),
            generate_description(product),
            *generate_temu_points(product),
            *generate_tiktok_points(product),
            *generate_aplus_modules(product).values(),
            *generate_image_prompts(product).values(),
            generate_markdown(product),
        ])

        self.assertIn('Gaming Mouse', generate_amazon_title(product))
        self.assertNotIn('Mechanical Gaming Keyboard', combined)
        self.assertNotIn('keyboard ASMR', combined)
        self.assertNotIn('typing', combined.lower())
        self.assertIn('- SKU: AJ139V2MC-BK', combined)
        self.assertIn('- Category: Mouse', combined)


class AssetExporterTests(unittest.TestCase):
    def test_safe_name_preserves_chinese_and_falls_back(self):
        self.assertEqual(_safe_name('中文键盘!!!'), '中文键盘')
        self.assertEqual(_safe_name('!!!'), 'product')
        self.assertEqual(_safe_name(None), 'product')

    def test_custom_markdown_unicode_folder_and_collision_suffix(self):
        with tempfile.TemporaryDirectory() as tmp:
            product = {
                'sku': '中文-SKU',
                'brand': 'AJAZZ',
                'model': '中文鼠标',
                'category': 'Mouse',
            }
            custom = '# AI result\n\nExactly what the user saw.\n'

            first = Path(export_material_package(product, tmp, markdown=custom))
            second = Path(export_material_package(product, tmp, markdown=custom))

            self.assertIn('中文鼠标', first.name)
            self.assertIn('中文-SKU', first.name)
            self.assertEqual(second.name, f'{first.name}_2')
            self.assertEqual((first / 'listing.md').read_text(encoding='utf-8'), custom)
            self.assertTrue((first / 'image_prompts.txt').is_file())
            self.assertTrue((first / 'assets.json').is_file())


class ProductLibraryTests(unittest.TestCase):
    def test_invalid_json_returns_empty_library(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'product_library.json'
            path.write_text('{not valid json', encoding='utf-8')
            original = product_library.LIBRARY_PATH
            product_library.LIBRARY_PATH = path
            try:
                self.assertEqual(product_library.load_product_library(), {})
                self.assertEqual(product_library.get_product_names(), [])
            finally:
                product_library.LIBRARY_PATH = original


class ProductDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original_db_path = product_database.DB_PATH
        product_database.DB_PATH = Path(self.tmp.name) / 'products.db'

    def tearDown(self):
        product_database.DB_PATH = self.original_db_path
        self.tmp.cleanup()

    def test_rejects_product_without_sku_brand_or_model(self):
        with self.assertRaisesRegex(ValueError, 'SKU, brand, or model'):
            product_database.upsert_product({
                'sku': '',
                'brand': None,
                'model': '  ',
                'color': 'Black',
            })

    def test_generated_sku_does_not_become_dashes(self):
        sku = product_database.upsert_product({'brand': 'AJAZZ', 'model': ''})
        self.assertEqual(sku, 'AJAZZ')

    def test_search_escapes_like_wildcards(self):
        product_database.upsert_product({
            'sku': 'A%B',
            'brand': 'AJAZZ',
            'model': 'Percent',
        })
        product_database.upsert_product({
            'sku': 'AXB',
            'brand': 'AJAZZ',
            'model': 'Other',
        })
        product_database.upsert_product({
            'sku': 'A_B',
            'brand': 'AJAZZ',
            'model': 'Underscore',
        })

        percent_results = product_database.search_products('%')
        underscore_results = product_database.search_products('_')

        self.assertEqual([row['sku'] for row in percent_results], ['A%B'])
        self.assertEqual([row['sku'] for row in underscore_results], ['A_B'])


class ExcelTests(unittest.TestCase):
    """Pandas tests are skipped gracefully if the Excel stack is absent."""

    def setUp(self):
        try:
            import pandas  # noqa: F401
            import openpyxl  # noqa: F401
        except ImportError:
            self.skipTest('pandas/openpyxl not available')

        self.tmp = tempfile.TemporaryDirectory()
        self.original_db_path = product_database.DB_PATH
        product_database.DB_PATH = Path(self.tmp.name) / 'products.db'

    def tearDown(self):
        if hasattr(self, 'original_db_path'):
            product_database.DB_PATH = self.original_db_path
        if hasattr(self, 'tmp'):
            self.tmp.cleanup()

    def test_importer_validates_columns_and_skips_empty_rows(self):
        import pandas as pd
        from modules.product_importer import import_products_from_excel

        missing = Path(self.tmp.name) / 'missing.xlsx'
        pd.DataFrame([{'brand': 'AJAZZ'}]).to_excel(missing, index=False)
        with self.assertRaisesRegex(ValueError, 'model'):
            import_products_from_excel(str(missing))

        source = Path(self.tmp.name) / 'products.xlsx'
        pd.DataFrame([
            {'sku': 'SKU-1', 'brand': 'AJAZZ', 'model': 'AK820 MAX'},
            {'sku': '', 'brand': '', 'model': ''},
            {'sku': 'SKU-ONLY', 'brand': '', 'model': ''},
            {'sku': 'SKU-2', 'brand': 'AJAZZ', 'model': 'AJ139 V2 MC', 'category': 'Mouse'},
        ]).to_excel(source, index=False)

        self.assertEqual(
            import_products_from_excel(str(source)),
            ['SKU-1', 'SKU-2'],
        )

    def test_batch_validates_columns_skips_empty_and_generates_mouse_copy(self):
        import pandas as pd
        from modules.batch_processor import process_excel

        missing = Path(self.tmp.name) / 'batch-missing.xlsx'
        pd.DataFrame([{'model': 'AJ139 V2 MC'}]).to_excel(missing, index=False)
        with self.assertRaisesRegex(ValueError, 'brand'):
            process_excel(str(missing), str(Path(self.tmp.name) / 'out.xlsx'))

        source = Path(self.tmp.name) / 'batch.xlsx'
        output = Path(self.tmp.name) / 'batch-output.xlsx'
        pd.DataFrame([
            {
                'sku': 'AJ139V2MC-BK',
                'brand': 'AJAZZ',
                'model': 'AJ139 V2 MC',
                'category': 'Mouse',
                'layout': 'Mouse',
                'switch': 'Gaming Mouse Switch',
                'connection': '2.4G',
                'rgb': 'No RGB',
            },
            {'sku': '', 'brand': '', 'model': ''},
        ]).to_excel(source, index=False)

        process_excel(str(source), str(output))
        result = pd.read_excel(output)

        self.assertEqual(len(result), 1)
        self.assertIn('Gaming Mouse', result.loc[0, 'Amazon Title'])
        self.assertNotIn('Mechanical Gaming Keyboard', result.loc[0, 'Amazon Title'])


if __name__ == '__main__':
    unittest.main()
