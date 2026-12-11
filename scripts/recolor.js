(function () {
  if (/(^|\.)(steampowered|steamcommunity)\.com$/.test(location.hostname)) {
    return;
  }
  if (window.__modsteamRecolor) {
    clearInterval(window.__modsteamRecolor);
  }

  var BLUE_MIN = 175;
  var BLUE_MAX = 265;
  var ACCENT_SATURATION = /(^|\.)(steampowered|steamcommunity)\.com$/.test(location.hostname) ? 0.5 : 0.35;
  var TINT_SATURATION = 0.02;
  var GREEN_HUE = 171;
  var GREEN_SATURATION = 0.78;
  var BACKGROUND_ACCENT_LIGHTNESS = 0.7;
  var NEUTRAL_BACKGROUND_LIGHTNESS = 0.75;
  var COLOR_PATTERN = /#([0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3})\b|rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)(?:\s*[,\/]\s*([\d.%]+))?\s*\)/gi;
  var seenRules = new WeakMap();

  function rgbToHsl(r, g, b) {
    r /= 255;
    g /= 255;
    b /= 255;
    var max = Math.max(r, g, b);
    var min = Math.min(r, g, b);
    var l = (max + min) / 2;
    var h = 0;
    var s = 0;
    var d = max - min;
    if (d) {
      s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
      if (max === r) {
        h = (g - b) / d + (g < b ? 6 : 0);
      } else if (max === g) {
        h = (b - r) / d + 2;
      } else {
        h = (r - g) / d + 4;
      }
      h *= 60;
    }
    return [h, s, l];
  }

  function hueToChannel(p, q, t) {
    if (t < 0) t += 1;
    if (t > 1) t -= 1;
    if (t < 1 / 6) return p + (q - p) * 6 * t;
    if (t < 1 / 2) return q;
    if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6;
    return p;
  }

  function hslToRgb(h, s, l) {
    if (!s) {
      var v = Math.round(l * 255);
      return [v, v, v];
    }
    h /= 360;
    var q = l < 0.5 ? l * (1 + s) : l + s - l * s;
    var p = 2 * l - q;
    return [
      Math.round(hueToChannel(p, q, h + 1 / 3) * 255),
      Math.round(hueToChannel(p, q, h) * 255),
      Math.round(hueToChannel(p, q, h - 1 / 3) * 255)
    ];
  }

  function convert(r, g, b, isBackground) {
    var hsl = rgbToHsl(r, g, b);
    var h = hsl[0];
    var s = hsl[1];
    var l = hsl[2];
    var legacyGreen = h >= 140 && h <= 144 && s >= 0.5 && s <= 0.7;
    if (!legacyGreen && (h < BLUE_MIN || h > BLUE_MAX || s < TINT_SATURATION)) {
      return null;
    }
    if (legacyGreen || s >= ACCENT_SATURATION) {
      return hslToRgb(GREEN_HUE, GREEN_SATURATION, isBackground ? l * BACKGROUND_ACCENT_LIGHTNESS : l);
    }
    return hslToRgb(0, 0, isBackground ? l * NEUTRAL_BACKGROUND_LIGHTNESS : l);
  }

  function toHex(n) {
    var s = n.toString(16);
    return s.length < 2 ? "0" + s : s;
  }

  function parseHex(hex) {
    if (hex.length === 3) {
      hex = hex[0] + hex[0] + hex[1] + hex[1] + hex[2] + hex[2];
    }
    return {
      r: parseInt(hex.substr(0, 2), 16),
      g: parseInt(hex.substr(2, 2), 16),
      b: parseInt(hex.substr(4, 2), 16),
      a: hex.length === 8 ? hex.substr(6, 2) : null
    };
  }

  function replaceColors(value, isBackground) {
    return value.replace(COLOR_PATTERN, function (match, hex, r, g, b, alpha, offset) {
      var before = value.slice(0, offset);
      if (before.lastIndexOf("url(") > before.lastIndexOf(")")) {
        return match;
      }
      var parsed = hex ? parseHex(hex) : { r: +r, g: +g, b: +b, a: alpha || null };
      var out = convert(parsed.r, parsed.g, parsed.b, isBackground);
      if (!out) {
        return match;
      }
      if (hex) {
        return "#" + toHex(out[0]) + toHex(out[1]) + toHex(out[2]) + (parsed.a || "");
      }
      return parsed.a === null
        ? "rgb(" + out[0] + ", " + out[1] + ", " + out[2] + ")"
        : "rgba(" + out[0] + ", " + out[1] + ", " + out[2] + ", " + parsed.a + ")";
    });
  }

  function processStyle(style) {
    for (var i = 0; i < style.length; i++) {
      var name = style[i];
      var value = style.getPropertyValue(name);
      if (!value || (value.indexOf("#") < 0 && value.indexOf("rgb") < 0)) {
        continue;
      }
      var isBackground = /^(background|fill)/.test(name);
      var next = replaceColors(value, isBackground);
      if (next !== value) {
        style.setProperty(name, next, style.getPropertyPriority(name));
      }
    }
  }

  function processRules(rules) {
    for (var i = 0; i < rules.length; i++) {
      var rule = rules[i];
      if (rule.style) {
        processStyle(rule.style);
      }
      if (rule.cssRules) {
        processRules(rule.cssRules);
      }
    }
  }

  function processSheet(sheet) {
    if (sheet.ownerNode && sheet.ownerNode.id === "modsteam-style") {
      return;
    }
    var rules;
    try {
      rules = sheet.cssRules;
    } catch (error) {
      return;
    }
    if (seenRules.get(sheet) === rules.length) {
      return;
    }
    seenRules.set(sheet, rules.length);
    processRules(rules);
  }

  function processAll() {
    var sheets = Array.prototype.slice.call(document.styleSheets);
    if (document.adoptedStyleSheets) {
      sheets = sheets.concat(Array.prototype.slice.call(document.adoptedStyleSheets));
    }
    sheets.forEach(processSheet);
  }

  processAll();
  window.__modsteamRecolor = setInterval(processAll, 1000);
})();
