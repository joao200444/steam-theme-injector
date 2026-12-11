import colorsys
import re

BLUE_MIN = 175
BLUE_MAX = 265
ACCENT_SATURATION = 0.5
TINT_SATURATION = 0.02
GREEN_HUE = 171 / 360
GREEN_SATURATION = 0.78
BACKGROUND_ACCENT_LIGHTNESS = 0.7
NEUTRAL_BACKGROUND_LIGHTNESS = 0.75

COLOR_PATTERN = re.compile(
    r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b"
    r"|rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)(?:\s*[,/]\s*([\d.%]+))?\s*\)"
)
BLOCK_PATTERN = re.compile(r"\{([^{}]*)\}")
DECLARATION_PATTERN = re.compile(r"([-\w]+)(\s*:\s*)([^;{}]*)")
BACKGROUND_PROPERTY = re.compile(r"^(background|fill)")


def convert(r, g, b, is_background):
    hue, lightness, saturation = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    degrees = hue * 360
    if degrees < BLUE_MIN or degrees > BLUE_MAX or saturation < TINT_SATURATION:
        return None
    if saturation >= ACCENT_SATURATION:
        target = lightness * BACKGROUND_ACCENT_LIGHTNESS if is_background else lightness
        out = colorsys.hls_to_rgb(GREEN_HUE, target, GREEN_SATURATION)
    else:
        target = lightness * NEUTRAL_BACKGROUND_LIGHTNESS if is_background else lightness
        out = colorsys.hls_to_rgb(0, target, 0)
    return tuple(round(channel * 255) for channel in out)


def expand_hex(value):
    if len(value) == 3:
        return "".join(ch * 2 for ch in value)
    return value


def replace_value(value, is_background):
    def swap(match):
        before = value[: match.start()]
        if before.rfind("url(") > before.rfind(")"):
            return match.group(0)
        if match.group(1):
            digits = expand_hex(match.group(1))
            red, green, blue = (int(digits[i : i + 2], 16) for i in (0, 2, 4))
            alpha = digits[6:8] or None
        else:
            red, green, blue = (int(match.group(i)) for i in (2, 3, 4))
            alpha = match.group(5)
        out = convert(red, green, blue, is_background)
        if out is None:
            return match.group(0)
        if match.group(1):
            return "#%02x%02x%02x%s" % (*out, alpha or "")
        if alpha is None:
            return "rgb(%d, %d, %d)" % out
        return "rgba(%d, %d, %d, %s)" % (*out, alpha)

    return COLOR_PATTERN.sub(swap, value)


def replace_declarations(block):
    def swap(match):
        name, separator, value = match.groups()
        if "#" not in value and "rgb" not in value:
            return match.group(0)
        is_background = bool(BACKGROUND_PROPERTY.match(name))
        return name + separator + replace_value(value, is_background)

    return DECLARATION_PATTERN.sub(swap, block)


def recolor_css(css):
    return BLOCK_PATTERN.sub(lambda match: "{" + replace_declarations(match.group(1)) + "}", css)
