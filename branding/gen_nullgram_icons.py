"""Regenerates null gram's launcher icons, splash icon, icon-picker previews and badge glyphs
from branding/nullgram-logo.jpg (the glass tile with the silver paper plane).

What it writes:
  * drawable-nodpi/glassgram_icon_background.webp      108dp adaptive background (the tile artwork in the 72dp visible area)
  * drawable-nodpi/glassgram_icon_foreground.png       empty adaptive foreground layer (the plane is in the artwork)
  * drawable-nodpi/glassgram_icon_foreground_*.webp    adaptive foregrounds (paper plane) for the five coloured variants
  * drawable-anydpi-v26/glassgram_icon_monochrome.xml  themed-icon (Android 13+) monochrome paper plane
  * drawable-xxxhdpi/glassgram_splash.webp             Android 12+ splash icon (the tile clipped to a circle)
  * drawable-nodpi/glassgram_icon_pick_fg_*.png        icon picker previews (and the settings row icon)
  * drawable-nodpi/glassgram_icon_fg_*.webp            icon pack adaptive foregrounds (paper plane on transparency)
  * mipmap-*/ic_launcher*.png                          default legacy launcher icons (Android 7)
  * mipmap-*/icon_{2..6}_launcher*.png                 coloured legacy launcher icons
  * mipmap-*/glassgram_*_launcher*.webp                icon pack legacy launcher icons
  * drawable/notification.xml, glassgram_badge_arrow.xml, glassgram_badge_supporter.xml  paper-plane glyphs (status bar, badges)
  * ../TMessagesProj_AppStandalone/.../ic_launcher_sa.png  standalone legacy launcher icon

Usage: python branding/gen_nullgram_icons.py
"""
import os
import sys
import time

import cv2
import numpy as np
from PIL import Image, ImageDraw

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(REPO, 'TMessagesProj', 'src', 'main', 'res')
STANDALONE_RES = os.path.join(REPO, 'TMessagesProj_AppStandalone', 'src', 'main', 'res')
SRC = os.path.join(REPO, 'branding', 'nullgram-logo.jpg')

DENSITIES = {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}
TILE_BOX = (76, 66, 1178, 1168)  # the rounded glass tile inside the 1254 px artwork (1102 px square)

# The five coloured launcher icons that use gradients instead of the tile artwork.
# name -> (foreground resource suffix, legacy launcher resource, top colour, bottom colour, highlight alpha, dark plane)
VARIANTS = {
    'violet': ('violet', 'icon_6', '9B6BFF', '5B2BD6', 0x38, False),
    'teal': ('teal', 'icon_4', '2DD4BF', '0E7490', 0x38, False),
    'orange': ('orange', 'icon_3', 'FFA24C', 'F0592B', 0x38, False),
    'pink': ('pink', 'icon_5', 'FF6B9C', 'C9235F', 0x38, False),
    'light': ('dark', 'icon_2', 'FFFFFF', 'E3E5EC', 0x00, True),
}
# icon picker preview -> variant
PICKS = {'violet': 'violet', 'teal': 'teal', 'orange': 'orange', 'pink': 'pink', 'light': 'light', 'dark': 'dark'}

# Geometry of the paper plane inside the source artwork.
PLANE_ROI = (160, 318, 1009, 960)  # x0, y0, x1, y1 search window (excludes the glass rim highlight)
PLANE_THRESHOLD = 55
PLANE_BBOX = (188, 1004, 327, 945)
PLANE_CIRCLE = (623.2646, 556.8933, 439.6733)  # x, y, r of the minimum enclosing circle of the plane


def load_source():
    src = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
    # Plane mask: bright connected region, clipped to the plane's own right tip (the glass rim touches it at x>1004).
    b = src.mean(axis=2)
    x0, y0, x1, y1 = PLANE_ROI
    m = np.zeros_like(b, dtype=np.uint8)
    m[y0:y1, x0:x1] = (b[y0:y1, x0:x1] > PLANE_THRESHOLD)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(m, 4)
    m = (lab == lab[650, 750]).astype(np.uint8)
    m[:, PLANE_BBOX[1] + 1:] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, stats, cent = cv2.connectedComponentsWithStats(m, 4)
    m = (lab == lab[650, 750]).astype(np.uint8)
    # fill any enclosed holes
    inv = (1 - m).astype(np.uint8)
    ff = inv.copy()
    mk = np.zeros((ff.shape[0] + 2, ff.shape[1] + 2), np.uint8)
    cv2.floodFill(ff, mk, (0, 0), 2)
    m = np.where((ff == 1), 1, m).astype(np.uint8)
    return src, m


SRC_RGB, PLANE_MASK = load_source()
PLANE_SOFT = cv2.GaussianBlur(PLANE_MASK.astype(np.float32), (0, 0), 0.8)
_PX0, _PX1, _PY0, _PY1 = PLANE_BBOX
_PAD = 6
_CX0, _CX1, _CY0, _CY1 = _PX0 - _PAD, _PX1 + _PAD + 1, _PY0 - _PAD, _PY1 + _PAD + 1
_PLANE_W_SRC = _PX1 - _PX0 + 1
_PLANE_RGB = SRC_RGB[_CY0:_CY1, _CX0:_CX1].copy()
_PLANE_A = np.clip(PLANE_SOFT[_CY0:_CY1, _CX0:_CX1], 0.0, 1.0)
_PLANE_PREM = np.dstack([_PLANE_RGB * _PLANE_A[..., None], _PLANE_A * 255.0]).astype(np.float32)


def _over(dst, src_rgb, src_a):
    out_a = src_a + dst[:, :, 3] * (1 - src_a)
    dst[:, :, :3] = src_rgb * src_a[..., None] + dst[:, :, :3] * (dst[:, :, 3] * (1 - src_a))[..., None]
    dst[:, :, 3] = out_a


def _premul_downsample(out, size):
    pm = out.copy()
    pm[:, :, :3] *= pm[:, :, 3:4] / 255.0
    arr = cv2.resize(pm, (size, size), interpolation=cv2.INTER_AREA)
    aa = arr[:, :, 3] / 255.0
    st = np.zeros((size, size, 4), np.float32)
    nz = aa > 1e-5
    st[:, :, :3][nz] = arr[:, :, :3][nz] / aa[nz][:, None]
    st[:, :, 3] = arr[:, :, 3]
    return Image.fromarray(np.clip(st, 0, 255).astype(np.uint8), 'RGBA')


def plane_layer(size, width, center=None, tint_dark=False, shadow=True, outline=True, ss=2):
    """RGBA image (size x size) with the silver paper plane, positioned so its enclosing circle is at center."""
    if center is None:
        center = (size / 2.0, size / 2.0)
    S = size * ss
    w = width * ss
    scale = w / _PLANE_W_SRC
    h = max(1, int(round(_PLANE_PREM.shape[0] * scale)))
    interp = cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC
    pr = cv2.resize(_PLANE_PREM, (max(1, int(round(w))), h), interpolation=interp)
    canvas = np.zeros((S, S, 4), np.float32)
    enc_cx, enc_cy, _ = PLANE_CIRCLE
    ox = (enc_cx - _CX0) * scale
    oy = (enc_cy - _CY0) * scale
    x0 = int(round(center[0] * ss - ox))
    y0 = int(round(center[1] * ss - oy))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    cw = min(pr.shape[1] - sx0, S - dx0)
    ch = min(pr.shape[0] - sy0, S - dy0)
    canvas[dy0:dy0 + ch, dx0:dx0 + cw] = pr[sy0:sy0 + ch, sx0:sx0 + cw]
    alpha = canvas[:, :, 3] / 255.0
    rgb = np.zeros((S, S, 3), np.float32)
    nz = alpha > 1e-4
    rgb[nz] = canvas[:, :, :3][nz] / alpha[nz][:, None]
    rgb = np.clip(rgb, 0, 255)
    if tint_dark:
        lum = rgb.mean(axis=2)
        rgb = np.dstack([22 + 0.27 * lum, 24 + 0.29 * lum, 32 + 0.35 * lum])
    res = np.zeros((S, S, 4), np.float32)
    if shadow:
        off = max(1, int(round(size * ss * 0.024)))
        blur = max(1.0, size * ss * 0.028)
        sh_a = cv2.GaussianBlur(np.roll(np.roll(alpha, off, axis=0), off, axis=1), (0, 0), blur) * 0.42
        _over(res, np.zeros((S, S, 3), np.float32) + np.array([4, 5, 8], np.float32), sh_a)
    if outline:
        k = max(3, int(round(size * ss * 0.014)) | 1)
        dil = cv2.dilate(alpha, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        dil = cv2.GaussianBlur(dil, (0, 0), max(0.6, size * ss * 0.003))
        _over(res, np.zeros((S, S, 3), np.float32) + np.array([12, 14, 20], np.float32), np.clip(dil - alpha, 0, 1) * 0.5)
    _over(res, rgb, alpha)
    a_out = res[:, :, 3]
    out = np.zeros((S, S, 4), np.float32)
    nz = a_out > 1e-5
    out[:, :, :3][nz] = res[:, :, :3][nz] / a_out[nz][:, None]
    out[:, :, 3] = a_out * 255.0
    return _premul_downsample(out, size) if ss != 1 else Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')


def rounded_mask(size, radius_frac, ss=4):
    S = size * ss
    m = Image.new('L', (S, S), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, S - 1, S - 1], radius=int(round(radius_frac * S)), fill=255)
    return m.resize((size, size), Image.LANCZOS)


def circle_mask(size, ss=4):
    S = size * ss
    m = Image.new('L', (S, S), 0)
    ImageDraw.Draw(m).ellipse([0, 0, S - 1, S - 1], fill=255)
    return m.resize((size, size), Image.LANCZOS)


def save_image(im, path, fmt=None, **kwargs):
    """Atomic, retrying image write (Windows antivirus/indexer can briefly lock a target)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if fmt is None:
        fmt = {'.webp': 'WEBP', '.png': 'PNG', '.jpg': 'JPEG'}[os.path.splitext(path)[1].lower()]
    last = None
    for attempt in range(20):
        tmp = os.path.join(os.path.dirname(path), f'.{os.path.basename(path)}.{os.getpid()}.{attempt}.tmp')
        try:
            with open(tmp, 'wb') as fp:
                im.save(fp, fmt, **kwargs)
            for _ in range(20):
                try:
                    os.replace(tmp, path)
                    return
                except OSError as e:
                    last = e
                    time.sleep(0.05)
            raise last
        except OSError as e:
            last = e
            time.sleep(0.1)
        finally:
            try:
                if os.path.exists(tmp):
                    os.remove(tmp)
            except OSError:
                pass
    raise last


def save_webp(im, path, quality=92):
    if im.mode == 'RGBA':
        save_image(im, path, 'WEBP', quality=quality, method=6, exact=False)
    else:
        save_image(im, path, 'WEBP', quality=quality, method=6)


def gradient_bg(size, top, bot, hl_alpha):
    """Renders the variant gradient (0,0)->(108,108) plus the radial highlight at (30,18) r=70."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    t = (xx + yy) / (2.0 * (size - 1))
    c0 = np.array([int(top[0:2], 16), int(top[2:4], 16), int(top[4:6], 16)], np.float32)
    c1 = np.array([int(bot[0:2], 16), int(bot[2:4], 16), int(bot[4:6], 16)], np.float32)
    rgb = c0[None, None, :] * (1 - t[..., None]) + c1[None, None, :] * t[..., None]
    if hl_alpha:
        u = xx / size
        v = yy / size
        d = np.sqrt((u - 30 / 108.0) ** 2 + (v - 18 / 108.0) ** 2)
        a = np.clip(1 - d / (70 / 108.0), 0, 1) * (hl_alpha / 255.0)
        rgb = rgb * (1 - a[..., None]) + 255.0 * a[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), 'RGB')


def legacy_default_icon(tile, size, round_icon):
    im = tile.resize((size, size), Image.LANCZOS).convert('RGBA')
    im.putalpha(circle_mask(size) if round_icon else rounded_mask(size, 0.205))
    return im


def legacy_variant_icon(name, size, round_icon):
    _, _, top, bot, hl, dark = VARIANTS[name]
    bg = gradient_bg(size * 2, top, bot, hl).resize((size, size), Image.LANCZOS).convert('RGBA')
    plane = plane_layer(size, size * 0.5, tint_dark=dark)
    im = Image.alpha_composite(bg, plane)
    im.putalpha(circle_mask(size) if round_icon else rounded_mask(size, 0.205))
    return im


def legacy_pack_icon(variant, bg_path, fg_path, size, round_icon):
    bg = Image.open(bg_path).convert('RGBA').resize((size, size), Image.LANCZOS)
    fg = Image.open(fg_path).convert('RGBA').resize((size, size), Image.LANCZOS)
    im = Image.alpha_composite(bg, fg)
    im.putalpha(circle_mask(size) if round_icon else rounded_mask(size, 0.205))
    return im


def contour_points(transform, epsilon=1.6, mask=None):
    src_mask = PLANE_MASK if mask is None else mask
    contours, _ = cv2.findContours(src_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(contours, key=cv2.contourArea)
    approx = cv2.approxPolyDP(c, epsilon, True).reshape(-1, 2)
    return [transform(float(x), float(y)) for x, y in approx]


def path_data(points):
    return 'M' + ' L'.join('%.2f,%.2f' % p for p in points) + ' Z'


def write_badge_vectors():
    def transform_small(x, y):
        # 24dp badge space: the plane 14 units wide, centred at (12, 12)
        s = 14.0 / _PLANE_W_SRC
        return (12.0 - 14.0 / 2.0 + (x - _PX0) * s, 12.0 - 619 * s / 2.0 + (y - _PY0) * s)

    def transform_supporter(x, y):
        # slightly smaller, raised, leaving room for the star at the lower left
        s = 12.2 / _PLANE_W_SRC
        return (6.6 + (x - _PX0) * s, 11.2 - 619 * s / 2.0 + (y - _PY0) * s)

    d = os.path.join(RES, 'drawable')
    tpl = '''<?xml version="1.0" encoding="utf-8"?>
<!-- null gram badge glyph (%s), drawn white on the badge's shape -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path
        android:pathData="%s"
        android:fillColor="#FFFFFFFF" />%s
</vector>
'''
    star = '''
    <path
        android:pathData="M7.30,13.50 L8.09,15.61 L10.34,15.71 L8.58,17.12 L9.18,19.29 L7.30,18.05 L5.42,19.29 L6.02,17.12 L4.26,15.71 L6.51,15.61 Z"
        android:fillColor="#FFFFFFFF" />'''
    plane = path_data(contour_points(transform_small, 1.6))
    open(os.path.join(d, 'glassgram_badge_arrow.xml'), 'w', encoding='utf-8', newline='\n').write(
        tpl % ('paper plane', plane, ''))
    plane_s = path_data(contour_points(transform_supporter, 1.6))
    open(os.path.join(d, 'glassgram_badge_supporter.xml'), 'w', encoding='utf-8', newline='\n').write(
        tpl % ('supporter: the paper plane with a small star', plane_s, star))


def write_notification_icon():
    """The status-bar notification icon: the paper plane as a white silhouette in the 24dp space."""
    def transform(x, y):
        s = 17.0 / _PLANE_W_SRC
        return (12.0 - 17.0 / 2.0 + (x - _PX0) * s, 12.0 - 619 * s / 2.0 + (y - _PY0) * s)

    data = path_data(contour_points(transform, 1.2))
    xml = f'''<?xml version="1.0" encoding="utf-8"?>
<!-- null gram notification icon: the paper plane, white on transparency for the status bar -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path
        android:pathData="{data}"
        android:fillColor="#FFFFFFFF"
        android:strokeColor="#FFFFFFFF"
        android:strokeWidth="0.7"
        android:strokeLineJoin="round" />
</vector>
'''
    open(os.path.join(RES, 'drawable', 'notification.xml'), 'w', encoding='utf-8', newline='\n').write(xml)


def write_monochrome():
    def transform(x, y):
        s = 72.0 / 1102.0  # the tile artwork occupies the central 72dp of the 108dp adaptive layer
        return (18.0 + (x - TILE_BOX[0]) * s, 18.0 + (y - TILE_BOX[1]) * s)

    pts = contour_points(transform, 1.2)
    data = path_data(pts)
    xml = f'''<?xml version="1.0" encoding="utf-8"?>
<!-- null gram launcher icon: monochrome paper plane for themed icons (Android 13+). -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:pathData="{data}"
        android:fillColor="#FFFFFFFF" />
</vector>
'''
    open(os.path.join(RES, 'drawable-anydpi-v26', 'glassgram_icon_monochrome.xml'), 'w', encoding='utf-8', newline='\n').write(xml)


def main():
    src_img = Image.open(SRC).convert('RGB')
    tile = src_img.crop(TILE_BOX)  # 1102 x 1102

    nodpi = os.path.join(RES, 'drawable-nodpi')
    anydpi26 = os.path.join(RES, 'drawable-anydpi-v26')

    # --- Adaptive default icon: the tile artwork in the central 72dp of the 108dp layer ---
    canvas_size = 648
    yy, xx = np.mgrid[0:canvas_size, 0:canvas_size].astype(np.float32)
    dist = np.sqrt(((xx - canvas_size / 2) / (canvas_size / 2)) ** 2 + ((yy - canvas_size / 2) / (canvas_size / 2)) ** 2)
    v = np.clip(22 - 16 * dist, 4, 24)
    fill = np.stack([v * 0.95, v * 0.97, v * 1.08], axis=2)
    canvas = Image.fromarray(np.clip(fill, 0, 255).astype(np.uint8), 'RGB')
    canvas.paste(tile.resize((432, 432), Image.LANCZOS), (108, 108))
    save_webp(canvas, os.path.join(nodpi, 'glassgram_icon_background.webp'), 95)
    # The plane is part of that artwork, so the adaptive foreground layer is empty.
    save_image(Image.new('RGBA', (1, 1), (0, 0, 0, 0)), os.path.join(nodpi, 'glassgram_icon_foreground.png'), 'PNG')
    for old in ('glassgram_icon_background.xml', 'glassgram_icon_foreground.xml'):
        p = os.path.join(anydpi26, old)
        if os.path.exists(p):
            os.remove(p)

    # --- Adaptive foregrounds of the coloured variants ---
    for name, (suffix, _, _, _, _, dark) in VARIANTS.items():
        fg = plane_layer(432, 216, tint_dark=dark)
        save_webp(fg, os.path.join(nodpi, f'glassgram_icon_foreground_{suffix}.webp'), 95)
        p = os.path.join(anydpi26, f'glassgram_icon_foreground_{suffix}.xml')
        if os.path.exists(p):
            os.remove(p)

    write_monochrome()
    write_notification_icon()
    write_badge_vectors()

    # --- Splash icon (Android 12+): the tile clipped to the circle of the old splash (192dp of 288dp) ---
    splash = Image.new('RGBA', (1152, 1152), (0, 0, 0, 0))
    d = 768
    circle = tile.resize((d, d), Image.LANCZOS).convert('RGBA')
    circle.putalpha(circle_mask(d))
    splash.alpha_composite(circle, ((1152 - d) // 2, (1152 - d) // 2))
    save_webp(splash, os.path.join(RES, 'drawable-xxxhdpi', 'glassgram_splash.webp'), 95)
    old_splash = os.path.join(RES, 'drawable', 'glassgram_splash.xml')
    if os.path.exists(old_splash):
        os.remove(old_splash)

    # --- Icon picker foregrounds (324 px) ---
    for pick, variant in PICKS.items():
        # "dark" pick = silver plane on the dark gradient; "light" (Nox) pick = dark plane on the light background.
        dark = pick == 'light'
        fg = plane_layer(324, 162, tint_dark=dark)
        save_image(fg, os.path.join(nodpi, f'glassgram_icon_pick_fg_{pick}.png'), 'PNG')

    # --- Icon pack foregrounds (432 px) overwritten with the paper plane ---
    pack_variants = sorted(f[len('glassgram_icon_bg_'):-len('.webp')] for f in os.listdir(nodpi)
                           if f.startswith('glassgram_icon_bg_') and f.endswith('.webp'))
    pack_fg = {}
    for variant in pack_variants:
        fg = plane_layer(432, 216)
        pack_fg[variant] = fg
        save_webp(fg, os.path.join(nodpi, f'glassgram_icon_fg_{variant}.webp'), 92)

    # --- Legacy launcher icons (Android 7 and below) ---
    for density, size in DENSITIES.items():
        folder = os.path.join(RES, 'mipmap-' + density)
        for round_icon in (False, True):
            suffix = '_round' if round_icon else ''
            save_image(legacy_default_icon(tile, size, round_icon), os.path.join(folder, f'ic_launcher{suffix}.png'), 'PNG', optimize=True)
            for name, (_, legacy_name, _, _, _, _) in VARIANTS.items():
                save_image(legacy_variant_icon(name, size, round_icon), os.path.join(folder, f'{legacy_name}_launcher{suffix}.png'), 'PNG', optimize=True)
            for variant in pack_variants:
                bg_path = os.path.join(nodpi, f'glassgram_icon_bg_{variant}.webp')
                fg_path = os.path.join(nodpi, f'glassgram_icon_fg_{variant}.webp')
                im = legacy_pack_icon(variant, bg_path, fg_path, size, round_icon)
                save_webp(im, os.path.join(folder, f'glassgram_{variant}_launcher{suffix}.webp'), 92)

    # --- Standalone legacy launcher icon ---
    for density, size in DENSITIES.items():
        folder = os.path.join(STANDALONE_RES, 'mipmap-' + density)
        p = os.path.join(folder, 'ic_launcher_sa.png')
        if os.path.isdir(folder):
            save_image(legacy_default_icon(tile, size, False), p, 'PNG', optimize=True)

    print('Generated null gram icons from', SRC)


if __name__ == '__main__':
    main()
