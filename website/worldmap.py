import xml.etree.ElementTree as ET
from os import path

from .countries import continent_of

SVG_NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', SVG_NS)

SOURCE_PATH = path.join(path.dirname(path.abspath(__file__)), 'static', 'world-map-source.svg')

# The source map uses an underscore prefix for the one region it has that
# isn't a plain ISO 3166-1 code; the app's own country list spells it without
# one, so this is the one place the two need to be told about each other.
SPECIAL_ALIASES = {'somaliland': '_somaliland'}

# This map draws a few of France's overseas departments (French Guiana,
# Réunion, Guadeloupe, Martinique, Mayotte) as unlabelled extra shapes
# bundled into the same group as mainland France. The app already treats
# those as their own separate places (they have their own country codes),
# so visiting mainland France shouldn't light up a dot on the other side of
# the world -- only the shape marked "mainland" gets highlighted for these.
MAINLAND_ONLY_IDS = frozenset({'fr'})

_ROOT = ET.parse(SOURCE_PATH).getroot()
_SOURCE_XML = ET.tostring(_ROOT, encoding='unicode')

MAP_IDS = frozenset(element.attrib['id'] for element in _ROOT.iter()
                    if 'id' in element.attrib and element is not _ROOT)
MAP_VIEWBOX = _ROOT.attrib.get('viewBox', '')


def map_id(code):
    """The map shape a visited code lights up, or None if it has none."""
    if code in MAP_IDS:
        return code
    alias = SPECIAL_ALIASES.get(code)
    if alias in MAP_IDS:
        return alias
    prefix = code.split('-')[0]
    return prefix if prefix in MAP_IDS else None


def continent_of_shape(shape_id):
    if shape_id.startswith('_'):
        for app_code, alias in SPECIAL_ALIASES.items():
            if alias == shape_id:
                return continent_of(app_code)
        return None
    return continent_of(shape_id)


def render_map(highlighted_ids, label='World map'):
    """A standalone, self-contained <svg> string with the given shapes marked visited."""
    root = ET.fromstring(_SOURCE_XML)
    for element in root.iter():
        if element is root or 'id' not in element.attrib:
            continue
        element_id = element.attrib['id']
        is_highlighted = element_id in highlighted_ids
        mainland_only = is_highlighted and element_id in MAINLAND_ONLY_IDS

        classes = element.attrib.get('class', '').split() + ['map-shape']
        if is_highlighted and not mainland_only:
            classes.append('visited')
        element.set('class', ' '.join(classes))

        if mainland_only:
            for child in element:
                if 'mainland' in child.attrib.get('class', '').split():
                    child_classes = child.attrib.get('class', '').split() + ['map-shape', 'visited']
                    child.set('class', ' '.join(child_classes))

    root.set('class', 'world-map')
    root.set('role', 'img')
    root.set('aria-label', label)
    for attribute in ('width', 'height', 'x', 'y', 'id'):
        root.attrib.pop(attribute, None)

    return ET.tostring(root, encoding='unicode')
