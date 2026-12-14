"""SEO catalog tree from the site-structure spreadsheet (Moscow Wordstat, Dec 2026)."""

from django.db.models import Q

# DB category slug → primary SEO path
CATEGORY_PATHS = {
    'plata': 'skupka-plat',
    'kondensator': 'kondensatory',
    'mikroshema': 'mikroshemy',
    'tranzistor': 'tranzistory',
    'rezistor': 'rezistory',
    'razem': 'razemy',
    'rele': 'rele',
    'electrovacuum': 'lampy',
    'ustrojstva': 'tehnika',
    'diod': 'skupka-radiodetaley',
    'perekluchateli': 'skupka-radiodetaley',
}

PAGES = {
    'ceny': {
        'h1': 'Цены на радиодетали — прайс-лист приёма',
        'title': 'Цены на радиодетали и платы — прайс приёма | ЭкоСкуп',
        'description': 'Актуальный прайс на радиодетали, платы, конденсаторы КМ и микросхемы. Цены в рублях, оценка по фото.',
        'lead': 'Предварительные цены приёма. Итог согласуем после осмотра и взвешивания.',
        'parent': None,
        'kind': 'price',
        'category_slug': None,
        'product_query': None,
        'children': [
            'skupka-radiodetaley', 'skupka-plat', 'kondensatory', 'mikroshemy',
            'tranzistory', 'lampy', 'razemy', 'rele', 'rezistory',
        ],
        'sections': [],
    },
    'skupka-radiodetaley': {
        'h1': 'Радиодетали: скупка и приём',
        'title': 'Скупка радиодеталей в Москве и МО — ЭкоСкуп',
        'description': 'Скупка и приём радиодеталей, радиолома и деталей с драгметаллами. Прайс, выезд, пункт в Москве.',
        'lead': 'Принимаем советские и современные радиодетали: от одной позиции до оптовых партий.',
        'parent': None,
        'kind': 'hub',
        'category_slug': None,
        'product_query': None,
        'extra_slugs': ('diod', 'perekluchateli'),
        'children': [
            'skupka-radiodetaley/sssr',
            'skupka-radiodetaley/radiolom',
            'skupka-radiodetaley/s-dragmetallami',
            'mikroshemy', 'tranzistory', 'razemy', 'rele', 'rezistory', 'transformatory',
        ],
        'sections': [],
    },
    'skupka-radiodetaley/sssr': {
        'h1': 'Скупка радиодеталей СССР',
        'title': 'Скупка радиодеталей СССР — ЭкоСкуп',
        'description': 'Приём советских радиодеталей в Москве. Оценка по маркировке и состоянию.',
        'lead': 'Советские серии и маркировка ценятся выше — пришлите фото или привезите партию на осмотр.',
        'parent': 'skupka-radiodetaley',
        'kind': 'landing',
        'category_slug': None,
        'product_query': Q(product_name__icontains='СССР') | Q(product_name__icontains='совет'),
        'extra_slugs': ('kondensator', 'tranzistor', 'mikroshema', 'rele', 'razem', 'rezistor'),
        'children': [],
        'sections': [],
    },
    'skupka-radiodetaley/radiolom': {
        'h1': 'Скупка радиолома',
        'title': 'Скупка радиолома в Москве — ЭкоСкуп',
        'description': 'Приём радиолома и смешанных партий радиодеталей. Выезд по Москве и области.',
        'lead': 'Смешанный радиолом принимаем после сортировки или оцениваем партией на месте.',
        'parent': 'skupka-radiodetaley',
        'kind': 'landing',
        'category_slug': None,
        'product_query': None,
        'children': [],
        'sections': [],
        'empty_note': 'Цена на смешанный радиолом зависит от состава. Оценим по фото или при выезде.',
    },
    'skupka-radiodetaley/s-dragmetallami': {
        'h1': 'Радиодетали с драгметаллами',
        'title': 'Приём радиодеталей с драгметаллами — ЭкоСкуп',
        'description': 'Скупка радиодеталей с содержанием драгметаллов. Оценка и оплата сразу.',
        'lead': 'Позиции с повышенным содержанием ДМ выделяем отдельно в прайсе и при осмотре.',
        'parent': 'skupka-radiodetaley',
        'kind': 'landing',
        'category_slug': 'kondensator',
        'product_query': Q(product_name__icontains='серебр') | Q(product_name__icontains='КМ'),
        'children': [],
        'sections': [],
    },
    'skupka-plat': {
        'h1': 'Скупка плат',
        'title': 'Скупка и приём плат в Москве — ЭкоСкуп',
        'description': 'Приём печатных плат, материнских плат, плат HDD и телефонов. Цены в рублях.',
        'lead': 'Принимаем платы целиком и сортированные партии. Материнские платы — отдельный прайс.',
        'parent': None,
        'kind': 'hub',
        'category_slug': 'plata',
        'product_query': None,
        'children': ['skupka-plat/materinskie'],
        'sections': [
            {
                'title': 'Платы HDD и GSM',
                'query': Q(product_name__icontains='HDD') | Q(product_name__icontains='GSM'),
            },
            {
                'title': 'Платы телефонов и планшетов',
                'query': Q(product_name__icontains='телефон') | Q(product_name__icontains='планшет'),
            },
        ],
    },
    'skupka-plat/materinskie': {
        'h1': 'Скупка материнских плат',
        'title': 'Скупка материнских плат — ЭкоСкуп',
        'description': 'Приём материнских плат компьютеров и серверов. Оценка по состоянию и комплектации.',
        'lead': 'Материнские платы принимаем отдельно от остального электронного лома.',
        'parent': 'skupka-plat',
        'kind': 'landing',
        'category_slug': 'plata',
        'product_query': Q(product_name__icontains='матер'),
        'children': [],
        'sections': [],
        'fallback_all': True,
    },
    'kondensatory': {
        'h1': 'Скупка конденсаторов',
        'title': 'Скупка конденсаторов КМ и других — ЭкоСкуп',
        'description': 'Приём конденсаторов КМ зелёных и рыжих, цена за грамм и килограмм.',
        'lead': 'Основной спрос — конденсаторы КМ. Другие серии принимаем по согласованию.',
        'parent': None,
        'kind': 'hub',
        'category_slug': 'kondensator',
        'product_query': None,
        'children': ['kondensatory/km', 'kondensatory/km-zelenye'],
        'sections': [],
    },
    'kondensatory/km': {
        'h1': 'Конденсаторы КМ — скупка, цена за грамм',
        'title': 'Конденсаторы КМ цена за грамм — скупка | ЭкоСкуп',
        'description': 'Скупка конденсаторов КМ в Москве. Прайс зелёных и рыжих, оценка по фото.',
        'lead': 'КМ — ядро прайса по конденсаторам. Ниже цены за килограмм; пересчёт за грамм в калькуляторе.',
        'parent': 'kondensatory',
        'kind': 'landing',
        'category_slug': 'kondensator',
        'product_query': Q(product_name__icontains='КМ') | Q(product_name__icontains='км'),
        'children': ['kondensatory/km-zelenye'],
        'sections': [
            {
                'title': 'КМ рыжие',
                'query': Q(product_name__icontains='рыж'),
            },
        ],
    },
    'kondensatory/km-zelenye': {
        'h1': 'Конденсаторы КМ зелёные',
        'title': 'Конденсаторы КМ зелёные — скупка и цена | ЭкоСкуп',
        'description': 'Приём зелёных конденсаторов КМ. Актуальные цены и оценка по маркировке.',
        'lead': 'Зелёные КМ выделяем по группе и маркировке — от этого зависит цена.',
        'parent': 'kondensatory/km',
        'kind': 'landing',
        'category_slug': 'kondensator',
        'product_query': Q(product_name__icontains='зелен'),
        'children': [],
        'sections': [],
    },
    'pribory': {
        'h1': 'Скупка измерительных приборов и приборов СССР',
        'title': 'Скупка измерительных приборов — ЭкоСкуп',
        'description': 'Приём осциллографов, блоков питания и лабораторных приборов СССР.',
        'lead': 'Принимаем лабораторные и измерительные приборы. Бытовые счётчики учёта — не наш профиль.',
        'parent': None,
        'kind': 'hub',
        'category_slug': 'ustrojstva',
        'product_query': None,
        'children': ['pribory/oscillyografy'],
        'sections': [
            {
                'title': 'Блоки питания и системные блоки',
                'query': Q(product_name__icontains='блок') | Q(product_name__icontains='системн'),
            },
        ],
    },
    'pribory/oscillyografy': {
        'h1': 'Скупка осциллографов',
        'title': 'Скупка осциллографов — ЭкоСкуп',
        'description': 'Приём осциллографов и измерительной техники. Оценка по фото.',
        'lead': 'Осциллографы оцениваем по модели, комплектности и состоянию.',
        'parent': 'pribory',
        'kind': 'landing',
        'category_slug': None,
        'product_query': Q(product_name__icontains='осциллограф'),
        'extra_slugs': ('ustrojstva', 'electrovacuum'),
        'children': [],
        'sections': [],
        'empty_note': 'Пришлите фото модели и комплекта — сориентируем по цене.',
    },
    'mikroshemy': {
        'h1': 'Скупка микросхем и процессоров',
        'title': 'Скупка микросхем и процессоров — ЭкоСкуп',
        'description': 'Приём микросхем и процессоров. Прайс в рублях, выезд по Москве и МО.',
        'lead': 'Принимаем отечественные и импортные микросхемы, процессоры — по согласованию.',
        'parent': None,
        'kind': 'landing',
        'category_slug': 'mikroshema',
        'product_query': None,
        'children': [],
        'sections': [],
    },
    'lampy': {
        'h1': 'Скупка генераторных ламп (ГИ, ГУ, ГМИ)',
        'title': 'Скупка генераторных ламп ГИ ГУ ГМИ — ЭкоСкуп',
        'description': 'Приём генераторных и электровакуумных ламп. Оценка по маркировке.',
        'lead': 'Генераторные лампы принимаем по серии и состоянию баллона.',
        'parent': None,
        'kind': 'landing',
        'category_slug': 'electrovacuum',
        'product_query': None,
        'children': [],
        'sections': [],
    },
    'tranzistory': {
        'h1': 'Скупка транзисторов',
        'title': 'Скупка транзисторов — ЭкоСкуп',
        'description': 'Приём транзисторов в Москве. Цены за штуку и килограмм.',
        'lead': 'Транзисторы принимаем по сериям — новые и б/у с сохранённой маркировкой.',
        'parent': None,
        'kind': 'landing',
        'category_slug': 'tranzistor',
        'product_query': None,
        'children': [],
        'sections': [],
    },
    'transformatory': {
        'h1': 'Скупка трансформаторов и дросселей',
        'title': 'Скупка трансформаторов и дросселей — ЭкоСкуп',
        'description': 'Приём трансформаторов и дросселей. Оценка по фото и весу.',
        'lead': 'Трансформаторы и дроссели оцениваем по типу и состоянию обмоток.',
        'parent': None,
        'kind': 'landing',
        'category_slug': None,
        'product_query': Q(product_name__icontains='трансформатор') | Q(product_name__icontains='дроссел'),
        'extra_slugs': ('ustrojstva', 'plata'),
        'children': [],
        'sections': [],
        'empty_note': 'Нет фиксированной строки в прайсе — оценим партию по фото.',
    },
    'razemy': {
        'h1': 'Скупка разъёмов (СНП, ШР, позолоченные)',
        'title': 'Скупка разъёмов СНП ШР — ЭкоСкуп',
        'description': 'Приём разъёмов СНП, ШР и позолоченных контактов.',
        'lead': 'Разъёмы с позолотой и военные серии принимаем отдельно от лома.',
        'parent': None,
        'kind': 'landing',
        'category_slug': 'razem',
        'product_query': None,
        'children': [],
        'sections': [],
    },
    'rele': {
        'h1': 'Скупка реле (РЭС, РП)',
        'title': 'Скупка реле РЭС РП — ЭкоСкуп',
        'description': 'Приём реле РЭС, РП и других серий. Прайс в рублях.',
        'lead': 'Реле принимаем по серии и сохранности контактов.',
        'parent': None,
        'kind': 'landing',
        'category_slug': 'rele',
        'product_query': None,
        'children': [],
        'sections': [],
    },
    'rezistory': {
        'h1': 'Скупка резисторов (СП5, ПТП, МЛТ)',
        'title': 'Скупка резисторов СП5 ПТП МЛТ — ЭкоСкуп',
        'description': 'Приём резисторов СП5, ПТП, МЛТ и других. Оценка по фото.',
        'lead': 'Резисторы с драгметаллами и прецизионные серии — отдельный интерес.',
        'parent': None,
        'kind': 'landing',
        'category_slug': 'rezistor',
        'product_query': None,
        'children': [],
        'sections': [],
    },
    'dragmetally': {
        'h1': 'Скупка технического серебра и драгметаллов',
        'title': 'Скупка технического серебра и драгметаллов — ЭкоСкуп',
        'description': 'Приём технического серебра и радиодеталей с драгметаллами.',
        'lead': 'Техническое серебро и детали с ДМ принимаем после оценки состава.',
        'parent': None,
        'kind': 'hub',
        'category_slug': 'kondensator',
        'product_query': Q(product_name__icontains='серебр'),
        'children': ['skupka-radiodetaley/s-dragmetallami', 'kondensatory/km'],
        'sections': [],
    },
    'katalizatory': {
        'h1': 'Приём катализаторов',
        'title': 'Приём катализаторов — ЭкоСкуп',
        'description': 'Приём автомобильных катализаторов. Оценка и условия уточняйте у специалиста.',
        'lead': 'Катализаторы — смежный профиль. Условия и цены согласуем отдельно от радиодеталей.',
        'parent': None,
        'kind': 'hub',
        'category_slug': None,
        'product_query': None,
        'children': [],
        'sections': [],
        'empty_note': 'Прайс на катализаторы зависит от типа и содержания. Напишите или позвоните.',
    },
    'tehnika': {
        'h1': 'Скупка бытовой техники и электроники',
        'title': 'Скупка бытовой техники и электроники — ЭкоСкуп',
        'description': 'Приём электроники и устройств. Условия отличаются от приёма радиодеталей.',
        'lead': 'Электронику и технику принимаем по отдельному прайсу — уточните перед визитом.',
        'parent': None,
        'kind': 'hub',
        'category_slug': 'ustrojstva',
        'product_query': None,
        'children': [],
        'sections': [],
    },
}

# Single, shadow-free cutouts, ordered from the main subject to the accents.
HERO_PIECES = {
    'plata': ('plata/05', 'plata/03', 'plata/02', 'plata/01', 'plata/04'),
    'kondensator': ('kondensator/05', 'kondensator/07', 'kondensator/03', 'kondensator/04', 'kondensator/06'),
    'mikroshema': ('mikroshema/01', 'mikroshema/04', 'mikroshema/06', 'mikroshema/02', 'mikroshema/08'),
    'tranzistor': ('tranzistor/01', 'tranzistor/04', 'tranzistor/07', 'tranzistor/03', 'tranzistor/06'),
    'rezistor': ('rezistor/01', 'rezistor/03', 'rezistor/04', 'rezistor/02', 'rezistor/05'),
    'razem': ('razem/02', 'razem/06', 'razem/04', 'razem/05', 'razem/07'),
    'rele': ('rele/06', 'rele/07', 'rele/05', 'rele/04'),
    'electrovacuum': ('lampy/02', 'lampy/05', 'lampy/04', 'lampy/07', 'lampy/03'),
    'ustrojstva': ('tehnika/01', 'mikroshema/02', 'tehnika/02', 'razem/04', 'plata/03'),
}
MIXED_PIECES = ('plata/05', 'kondensator/05', 'mikroshema/04', 'tranzistor/02', 'rezistor/03')


def hero_scatter_for(page):
    slug = page.get('category_slug')
    if page.get('path') in ('pribory/oscillyografy', 'transformatory'):
        slug = 'ustrojstva'
    return [f'img/pieces/{piece}.webp' for piece in HERO_PIECES.get(slug, MIXED_PIECES)]


# Short labels for menus and child cards
LABELS = {
    'ceny': 'Цены',
    'skupka-radiodetaley': 'Радиодетали',
    'skupka-radiodetaley/sssr': 'Радиодетали СССР',
    'skupka-radiodetaley/radiolom': 'Радиолом',
    'skupka-radiodetaley/s-dragmetallami': 'С драгметаллами',
    'skupka-plat': 'Платы',
    'skupka-plat/materinskie': 'Материнские платы',
    'kondensatory': 'Конденсаторы',
    'kondensatory/km': 'Конденсаторы КМ',
    'kondensatory/km-zelenye': 'КМ зелёные',
    'pribory': 'Приборы',
    'pribory/oscillyografy': 'Осциллографы',
    'mikroshemy': 'Микросхемы',
    'lampy': 'Лампы',
    'tranzistory': 'Транзисторы',
    'transformatory': 'Трансформаторы',
    'razemy': 'Разъёмы',
    'rele': 'Реле',
    'rezistory': 'Резисторы',
    'dragmetally': 'Драгметаллы',
    'katalizatory': 'Катализаторы',
    'tehnika': 'Техника',
}

MENU_HUBS = [
    'skupka-radiodetaley',
    'skupka-plat',
    'kondensatory',
    'mikroshemy',
    'tranzistory',
    'lampy',
    'pribory',
    'razemy',
    'rele',
    'rezistory',
    'transformatory',
    'dragmetally',
    'tehnika',
    'katalizatory',
    'ceny',
]


def normalize_path(path: str) -> str:
    return path.strip('/')


def get_page(path: str):
    key = normalize_path(path)
    page = PAGES.get(key)
    if not page:
        return None
    return {'path': key, 'label': LABELS.get(key, page['h1']), **page}


def page_url(path: str) -> str:
    return f'/{normalize_path(path)}/'


def breadcrumbs(path: str):
    key = normalize_path(path)
    crumbs = [{'label': 'Главная', 'url': '/'}]
    parts = key.split('/')
    for i in range(len(parts)):
        part_path = '/'.join(parts[: i + 1])
        page = get_page(part_path)
        if page:
            crumbs.append({'label': page['label'], 'url': page_url(part_path)})
    return crumbs


def child_pages(path: str):
    page = get_page(path)
    if not page:
        return []
    return [get_page(child) for child in page.get('children', []) if get_page(child)]


def menu_pages():
    return [get_page(path) for path in MENU_HUBS if get_page(path)]
