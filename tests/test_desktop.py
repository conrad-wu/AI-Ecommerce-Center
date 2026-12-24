"""Exercise the real desktop widgets and export handlers without API calls."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# Create real Qt widgets without requiring a desktop/display.
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
try:
    from PySide6.QtWidgets import QApplication, QPushButton
except ImportError:
    QApplication = None

from modules import product_database


@unittest.skipIf(QApplication is None, 'PySide6 not installed')
class DesktopExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        import desktop_app
        cls.desktop = desktop_app

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.addCleanup(patch.stopall)
        patch.object(product_database, 'DB_PATH', self.root / 'products.db').start()
        self.info = patch.object(self.desktop.QMessageBox, 'information').start()
        self.warning = patch.object(self.desktop.QMessageBox, 'warning').start()
        self.critical = patch.object(self.desktop.QMessageBox, 'critical').start()
        self.directory = patch.object(self.desktop.QFileDialog, 'getExistingDirectory',
                                      return_value=str(self.root / 'packages')).start()
        self.markdown_path = self.root / 'standalone.md'
        patch.object(self.desktop.QFileDialog, 'getSaveFileName',
                     return_value=(str(self.markdown_path), '')).start()
        self.a = {
            'sku': 'TEST-KEYBOARD-A', 'brand': 'Synthetic A', 'model': 'Keyboard A',
            'category': 'Keyboard', 'layout': '75%', 'switch': 'Mechanical Switch',
            'connection': 'Wired', 'color': 'Blue', 'language': 'US Layout',
            'weight': 'A_WEIGHT', 'dimensions': 'A_DIMENSIONS', 'notes': 'A_NOTES',
        }
        self.b = {
            'sku': 'TEST-MOUSE-B', 'brand': 'Synthetic B', 'model': 'Mouse B',
            'category': 'Mouse', 'layout': 'Mouse', 'switch': 'Gaming Mouse Switch',
            'connection': '2.4G', 'color': 'Black', 'language': 'Universal',
        }
        patch.object(self.desktop, 'get_product_names', return_value=['Mouse B']).start()
        patch.object(self.desktop, 'get_product_by_name', return_value=self.b).start()
        self.window = self.desktop.MainWindow()
        self.addCleanup(self.window.close)
        self.window.fill_product_form(self.a)

    def click(self, label):
        button, = [b for b in self.window.findChildren(QPushButton)
                   if b.text().startswith(label)]
        button.click()
        self.app.processEvents()
        self.critical.assert_not_called()

    def package(self):
        root = self.root / 'packages'
        before = set(root.iterdir()) if root.exists() else set()
        self.click('Generate Package')
        folder, = set(root.iterdir()) - before
        return folder, (folder / 'listing.md').read_text(encoding='utf-8')

    def assert_mouse_only(self, folder, listing):
        self.assertIn('Synthetic B Mouse B', listing)
        self.assertIn('Gaming Mouse', listing)
        self.assertNotIn('Keyboard A', listing)
        self.assertNotIn('A_EDIT', listing)
        product = json.loads((folder / 'assets.json').read_text(encoding='utf-8'))['product']
        self.assertEqual(product['sku'], 'TEST-MOUSE-B')
        for key in ('weight', 'dimensions', 'notes'):
            self.assertEqual(product[key], '')
        self.assertEqual(product_database.find_product_by_sku('TEST-MOUSE-B')['weight'], '')
        prompts = (folder / 'image_prompts.txt').read_text(encoding='utf-8')
        self.assertNotIn('Keyboard A', prompts)
        self.assertIn('mouse', prompts.lower())

    def test_library_switch_regenerates_package_and_clears_missing_specs(self):
        self.click('Generate /')
        self.window.output.append('A_EDIT')
        self.window.product_library.setCurrentText('Mouse B')
        self.click('Load Product')
        self.assertEqual(self.window.output.toPlainText(), '')
        self.assertEqual(self.window.weight.text(), '')
        self.assertEqual(self.window.dimensions.text(), '')
        self.assertEqual(self.window.notes.text(), '')
        folder, listing = self.package()
        self.assert_mouse_only(folder, listing)
        self.click('Export Markdown')
        self.assertEqual(self.markdown_path.read_text(encoding='utf-8'), listing)

    def test_database_switch_regenerates_standalone_and_package(self):
        product_database.upsert_product({**self.b, 'platform': 'TEMU'})
        self.click('Generate /')
        self.window.output.append('A_EDIT')
        self.window.sku.setText(self.b['sku'])
        self.click('Load by SKU')
        self.assertEqual(self.window.platform.currentText(), 'TEMU')
        self.click('Export Markdown')
        text = self.markdown_path.read_text(encoding='utf-8')
        folder, listing = self.package()
        self.assertEqual(listing, text)
        self.assert_mouse_only(folder, listing)

    def test_manual_edits_preserved_across_status_and_repeated_exports(self):
        # Verify AI-generated copy without making a network/API request.
        self.window.generate_mode.setCurrentIndex(1)
        with patch.object(self.desktop, 'generate_ai_markdown',
                          return_value='# Mock AI result') as ai:
            self.click('Generate /')
            self.window.output.append('A_EDIT')
            edited = self.window.output.toPlainText()
            self.click('Save to DB')
            self.click('Search DB')
            self.click('Load by SKU')  # same product and specs
            self.assertEqual(self.window.output.toPlainText(), edited)
            self.click('Export Markdown')
            self.assertEqual(self.markdown_path.read_text(encoding='utf-8'), edited)
            self.package()
            self.package()
            self.assertEqual(self.window.output.toPlainText(), edited)
            folders = list((self.root / 'packages').iterdir())
            self.assertEqual(len(folders), 2)
            for folder in folders:
                self.assertEqual((folder / 'listing.md').read_text(encoding='utf-8'), edited)
            ai.assert_called_once()

    def test_spec_change_same_sku_invalidates_copy(self):
        self.click('Generate /')
        self.window.output.append('A_EDIT')
        self.window.weight.setText('NEW_WEIGHT')
        self.assertEqual(self.window.output.toPlainText(), '')
        folder, listing = self.package()
        self.assertNotIn('A_EDIT', listing)
        self.assertEqual(json.loads((folder / 'assets.json').read_text())['product']['weight'],
                         'NEW_WEIGHT')
        self.assertEqual(product_database.find_product_by_sku(self.a['sku'])['weight'],
                         'NEW_WEIGHT')

    def test_platform_or_mode_change_invalidates_copy(self):
        self.click('Generate /')
        self.window.output.append('A_EDIT')
        self.window.platform.setCurrentText('TEMU')
        self.assertEqual(self.window.output.toPlainText(), '')
        self.click('Export Markdown')
        self.assertNotIn('A_EDIT', self.markdown_path.read_text(encoding='utf-8'))
        self.window.generate_mode.setCurrentIndex(1)
        self.assertEqual(self.window.output.toPlainText(), '')

    def test_empty_user_edit_cannot_export_stale_copy(self):
        self.click('Generate /')
        self.window.output.clear()
        self.window.export_markdown()
        self.critical.assert_called_once()
        self.assertFalse(self.markdown_path.exists())


if __name__ == '__main__':
    unittest.main()
