# AI Ecommerce Center

AI Ecommerce Center 是一个面向跨境电商运营的桌面素材生成工具，用于快速生成 Amazon、TEMU、TikTok Shop、AliExpress 等平台的商品标题、五点描述、A+ 页面文案、主图卖点文案和图片提示词。

当前桌面版为 **V10.2**，支持键盘与鼠标产品、本地模板生成、OpenAI 生成、产品数据库、Excel 导入、批量 Listing 导出和一键素材包。

## 功能

- 产品库型号自动填充，也可以手动填写 SKU、品牌、型号、分类、布局、轴体/微动、连接方式、语言、配色、电池、灯光等信息
- 本地模板或 OpenAI 生成 Amazon 标题、五点描述、产品描述、A+ 模块、TEMU/TikTok Shop 卖点和图片提示词
- 键盘与鼠标使用不同的本地文案模板；鼠标不会被生成成机械键盘文案
- 产品保存到 SQLite 数据库，可按 SKU 加载或按关键词搜索
- 从 Excel（`.xlsx` / `.xls`）导入产品到数据库；Excel 必须包含 `brand` 和 `model` 列，空行会被跳过
- 批量读取 Excel 并导出 Listing Excel；批量表同样必须包含 `brand` 和 `model` 列
- 导出 Markdown，或一键生成包含 `listing.md`、`image_prompts.txt`、`assets.json` 的素材包
- 切换产品、修改产品参数、平台或生成模式时，旧文案自动失效。Markdown 与素材包都使用当前有效的文案；同一产品的手动编辑不会被保存、搜索或导出提示覆盖。
- 素材包使用型号/SKU 命名；同名素材包不会被覆盖，而是自动追加 `_2`、`_3` 等后缀

## 适用场景

- AJAZZ / NACODEX 键盘、鼠标等产品上架
- Amazon Listing 文案优化
- TEMU / TikTok Shop 商品卖点整理
- A+ 页面设计前的文案规划
- 主图和场景图生成提示词整理

## 快速开始

安装依赖后启动桌面应用：

```bash
pip install -r requirements.txt
python desktop_app.py
```

`app.py` 是一个命令行演示程序，会使用内置的示例键盘产品打印一遍本地模板文案：

```bash
python app.py
```

## 环境变量与 OpenAI

本地模板模式不需要 API Key。使用 OpenAI 模式时，在本地创建 `.env` 文件：

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-mini
```

`.env` 可以放在以下位置，程序会依次查找：

1. 打包版：与 `AI Ecommerce Center.exe` 相同的目录
2. 启动程序时的当前工作目录
3. 源码项目根目录

不要把 `.env` 提交到 Git。仓库的 `.gitignore` 已默认忽略 `.env`、本地数据库、生成输出和打包目录。

## 数据文件位置

- 源码运行：产品数据库保存在 `data/products.db`
- Windows 打包版：产品数据库保存在 `%APPDATA%\AI Ecommerce Center\products.db`，不会写进 PyInstaller 的临时解压目录，因此关闭程序后数据仍然保留
- 内置产品库 `data/product_library.json` 和 `templates/` 是只读资源，打包时会随 EXE 一起分发

如果内置产品库 JSON 缺失或损坏，桌面应用仍可启动，只是产品库下拉列表为空，产品信息需要手动填写。

## 打包 Windows EXE

在 Windows 上运行：

```bat
build_exe.bat
```

脚本会安装依赖，并使用 PyInstaller 生成：

```text
dist\AI Ecommerce Center.exe
```

打包脚本会把 `data\product_library.json` 和 `templates\` 作为只读资源打进 EXE，但不会把本地 `data\products.db` 打包进去。发布前请确认没有把自己的 `.env` 或产品数据库放进发布包。

## 测试

使用 Python 标准库 `unittest`。核心测试不需要 GUI；桌面回归测试使用 PySide6 offscreen 模式和临时数据库，不需要显示器、不调用 OpenAI（模拟 AI 结果）：

```bash
python -m unittest discover -s tests -v
```

## 项目结构

```text
AI-Ecommerce-Center/
├── app.py                    # 命令行演示
├── desktop_app.py            # PySide6 桌面应用
├── config.py                 # .env / OpenAI 配置
├── build_exe.bat             # Windows 打包脚本
├── requirements.txt
├── data/
│   └── product_library.json  # 内置只读产品库
├── modules/
│   ├── app_paths.py          # 开发/打包版路径处理
│   ├── asset_exporter.py     # 素材包导出
│   ├── batch_processor.py    # Excel 批量 Listing
│   ├── content_generator.py  # 本地键盘/鼠标文案模板
│   ├── openai_generator.py   # OpenAI 生成
│   ├── product_database.py   # SQLite 产品数据库
│   ├── product_importer.py   # Excel 产品导入
│   ├── product_library.py    # 内置产品库读取
│   └── ...                   # 图片、PSD 与模板相关模块
├── templates/
│   ├── sample_product.json
│   └── psd/
└── tests/
    ├── test_core.py
    └── test_desktop.py
```
