from datetime import datetime


def _value(product: dict, key: str, default: str = '') -> str:
    """Return a stripped product value, using default for blank/None."""
    value = product.get(key)
    if value is None:
        return default
    value = str(value).strip()
    return value or default


def _is_mouse(product: dict) -> bool:
    category = _value(product, 'category').lower()
    layout = _value(product, 'layout').lower()
    switch = _value(product, 'switch').lower()
    return (
        'mouse' in category
        or '鼠标' in category
        or layout == 'mouse'
        or 'mouse' in layout
        or '鼠标' in layout
        or 'mouse switch' in switch
    )


def _has_no_rgb(product: dict) -> bool:
    rgb = _value(product, 'rgb').lower()
    return rgb in {'no rgb', 'none', 'no lighting', '无rgb', '无灯光'}


def _optional_part(value: str) -> str:
    return f', {value}' if value and value.lower() not in {'n/a', 'na', 'none'} else ''


def generate_amazon_title(product: dict) -> str:
    brand = _value(product, 'brand', 'AJAZZ')
    color = _value(product, 'color')
    connection = _value(product, 'connection', 'USB-C')

    if _is_mouse(product):
        model = _value(product, 'model', 'Gaming Mouse')
        switch = _value(product, 'switch', 'Gaming Mouse Switch')
        battery = _value(product, 'battery')
        return (
            f'{brand} {model} Gaming Mouse, {switch}, {connection}'
            f'{_optional_part(battery)}{_optional_part(color)}'
        )

    model = _value(product, 'model', 'Keyboard')
    layout = _value(product, 'layout', '75%')
    switch = _value(product, 'switch', 'Mechanical Switch')
    language = _value(product, 'language', 'US Layout')
    return (
        f'{brand} {model} Mechanical Gaming Keyboard, {layout} Layout, '
        f'{switch}, {connection}, {language}{_optional_part(color)}'
    )


def generate_bullets(product: dict):
    platform = _value(product, 'platform', 'Amazon / TEMU / TikTok Shop')
    connection = _value(product, 'connection', 'USB-C')

    if _is_mouse(product):
        switch = _value(product, 'switch', 'Gaming Mouse Switch')
        lighting = (
            'Clean, distraction-free design keeps the focus on control and comfort.'
            if _has_no_rgb(product)
            else f"{_value(product, 'rgb', 'RGB lighting')} adds a polished gaming look without distracting from gameplay."
        )
        return [
            f'{switch} delivers crisp clicks and fast, reliable response for gaming and daily work.',
            'Comfortable gaming shape supports natural hand placement during long sessions.',
            f'{connection} connection provides stable performance for daily use and competitive gaming.',
            lighting,
            f'Designed for {platform} users who want precision, comfort and value in one gaming mouse.',
        ]

    lighting = (
        'Clean, distraction-free design keeps the desktop focused and uncluttered.'
        if _has_no_rgb(product)
        else f"{_value(product, 'rgb', 'RGB lighting')} creates a clean desktop atmosphere and enhances the gaming setup."
    )
    return [
        f"{_value(product, 'switch', 'Mechanical Switch')} delivers fast response and satisfying typing feedback.",
        f"Compact {_value(product, 'layout', '75%')} layout saves desk space while keeping essential keys for work and gaming.",
        f'{connection} connection provides stable performance for daily use and competitive gaming.',
        lighting,
        f'Designed for {platform} users who want performance, style and value in one keyboard.',
    ]


def generate_description(product: dict) -> str:
    brand = _value(product, 'brand', 'AJAZZ')
    connection = _value(product, 'connection', 'USB-C')

    if _is_mouse(product):
        model = _value(product, 'model', 'gaming mouse')
        switch = _value(product, 'switch', 'gaming mouse switch')
        battery = _value(product, 'battery')
        battery_part = (
            f' It also features {battery} for convenient everyday use.'
            if battery and battery.lower() not in {'n/a', 'na', 'none'}
            else ''
        )
        return (
            f'The {brand} {model} is a gaming mouse designed for gamers, office users '
            f'and setup enthusiasts. With {switch} and {connection} connectivity, it '
            'balances precision, comfort and desktop aesthetics.'
            f'{battery_part} This product is suitable for Amazon listing, TEMU product '
            'pages and TikTok Shop short-form selling points.'
        )

    return (
        f"The {brand} {_value(product, 'model', 'keyboard')} is designed for gamers, office users and setup enthusiasts. "
        f"With a {_value(product, 'layout', '75%')} layout, {_value(product, 'switch', 'mechanical switch')} and {connection} connectivity, "
        'it balances performance, comfort and desktop aesthetics. This product is suitable for Amazon listing, TEMU product pages and TikTok Shop short-form selling points.'
    )


def generate_temu_points(product: dict):
    if _is_mouse(product):
        return [
            'High-value gaming mouse for daily use',
            'Comfortable shape for long sessions',
            f"{_value(product, 'switch', 'Gaming Mouse Switch')} crisp click feel",
            f"{_value(product, 'connection', 'USB-C')} stable connection",
            'Easy to present with clear main-image selling points',
        ]

    return [
        'High-value mechanical keyboard for daily use',
        f"{_value(product, 'layout', '75%')} compact design",
        f"{_value(product, 'switch', 'Mechanical Switch')} typing feel",
        'Gaming and office compatible',
        'Easy to present with clear main-image selling points',
    ]


def generate_tiktok_points(product: dict):
    if _is_mouse(product):
        return [
            'Desk setup upgrade in seconds',
            'Crisp clicks and smooth tracking for short videos',
            'Gaming-ready look and feel',
            'Comfortable control for fast-paced gameplay',
            'Clean visual style for TikTok product showcases',
        ]

    return [
        'Desk setup upgrade in seconds',
        'Satisfying typing sound for short videos',
        'Gaming-ready look and feel',
        'Great for keyboard ASMR content',
        'Clean visual style for TikTok product showcases',
    ]


def generate_aplus_modules(product: dict):
    brand = _value(product, 'brand', 'AJAZZ')
    connection = _value(product, 'connection', 'USB-C')

    if _is_mouse(product):
        model = _value(product, 'model', 'Gaming Mouse')
        return {
            'module1_hero': f'{brand} {model} | Built for Gaming, Work and Clean Desk Setups',
            'module2_switch': f"{_value(product, 'switch', 'Gaming Mouse Switch')} | Crisp Clicks and Fast Response",
            'module3_layout': 'Comfortable Shape | Natural Control for Long Sessions',
            'module4_connection': f'{connection} | Stable Connection for Daily Use',
            'module5_specs': 'Product Specifications | Switch, Connection, Battery, Lighting, Color and Compatibility',
        }

    model = _value(product, 'model', 'Keyboard')
    return {
        'module1_hero': f'{brand} {model} | Built for Gaming, Work and Clean Desk Setups',
        'module2_switch': f"{_value(product, 'switch', 'Mechanical Switch')} | Fast Response and Smooth Typing Feel",
        'module3_layout': f"{_value(product, 'layout', '75%')} Layout | Compact Size, Practical Function",
        'module4_connection': f'{connection} | Stable Connection for Daily Use',
        'module5_specs': 'Product Specifications | Layout, Switch, Connection, Lighting, Color and Compatibility',
    }


def generate_image_prompts(product: dict):
    brand = _value(product, 'brand', 'AJAZZ')
    color = _value(product, 'color', 'clean neutral color')

    if _is_mouse(product):
        model = _value(product, 'model', 'gaming mouse')
        return {
            'amazon_main_image': f'Create a premium Amazon main image for {brand} {model} gaming mouse, clean white background, product centered, sharp details, ecommerce-ready lighting, no extra logo added.',
            'aplus_hero': f'Create an Amazon A+ hero banner for {brand} {model} gaming mouse, modern gaming desk setup, {color} theme, premium lighting, space for English headline text.',
            'lifestyle': f'Create a lifestyle scene for {brand} {model} gaming mouse, European gaming desk setup, hand naturally resting on the mouse, clean desktop, soft lighting, premium gaming atmosphere.',
            'tiktok_ad': f'Create a dynamic TikTok product showcase image for {brand} {model} gaming mouse, trendy desk setup, mouse close-up, energetic gaming atmosphere.',
        }

    model = _value(product, 'model', 'keyboard')
    return {
        'amazon_main_image': f'Create a premium Amazon main image for {brand} {model}, clean white background, product centered, sharp details, ecommerce-ready lighting, no extra logo added.',
        'aplus_hero': f'Create an Amazon A+ hero banner for {brand} {model}, modern gaming desk setup, {color} theme, premium lighting, space for English headline text.',
        'lifestyle': f'Create a lifestyle scene for {brand} {model}, European gaming desk setup, clean desktop, soft lighting, premium mechanical keyboard atmosphere.',
        'tiktok_ad': f'Create a dynamic TikTok product showcase image for {brand} {model}, trendy desk setup, keyboard close-up, energetic gaming atmosphere.',
    }


def generate_markdown(product: dict) -> str:
    bullets = '\n'.join([f'- {item}' for item in generate_bullets(product)])
    temu = '\n'.join([f'- {item}' for item in generate_temu_points(product)])
    tiktok = '\n'.join([f'- {item}' for item in generate_tiktok_points(product)])
    aplus = '\n'.join([f'- **{key}**: {value}' for key, value in generate_aplus_modules(product).items()])
    image_prompts = '\n'.join([f'- **{key}**: {value}' for key, value in generate_image_prompts(product).items()])

    return f"""# AI Ecommerce Material Output

Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Product Info

- SKU: {_value(product, 'sku')}
- Brand: {_value(product, 'brand')}
- Model: {_value(product, 'model')}
- Category: {_value(product, 'category')}
- Layout: {_value(product, 'layout')}
- Switch: {_value(product, 'switch')}
- Connection: {_value(product, 'connection')}
- Language: {_value(product, 'language')}
- Color: {_value(product, 'color')}
- Platform: {_value(product, 'platform')}

## Amazon Title

{generate_amazon_title(product)}

## Amazon Bullet Points

{bullets}

## Product Description

{generate_description(product)}

## TEMU Selling Points

{temu}

## TikTok Selling Points

{tiktok}

## Amazon A+ Modules

{aplus}

## Image Prompts

{image_prompts}
"""
