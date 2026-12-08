#!/usr/bin/env python3
"""김대민 개인·리크루팅 홈페이지(/profile/) 빌드.

- 명함 사진·PLAN H 마크·파비콘을 base64 data URI로 인라인 → 페이지가 외부 이미지 요청을 하지 않는다
- 카카오톡 미리보기용 og-image.png(1200x630)를 같이 만든다
- 결과: profile/index.html + profile/og-image.png
사용: python3 profile/build.py   (저장소 루트 기준)
"""
import base64
import io
import pathlib

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = ROOT / "assets"
TPL = HERE / "index.template.html"
OUT = HERE / "index.html"
OG = HERE / "og-image.png"

PHOTO_SRC = ASSETS / "photo_card.png"
MARK_SRC = ASSETS / "planh_mark.png"
FAVICON = ROOT / "favicon.png"

FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"

TEAL = (15, 76, 92)
TEAL_DARK = (10, 54, 68)
GOLD = (200, 155, 60)
GOLD_DEEP = (162, 118, 47)
CREAM = (250, 247, 242)
INK = (22, 35, 46)
INK_SOFT = (76, 85, 96)
MUTED = (124, 115, 101)


def data_uri(path, mime):
    return "data:%s;base64,%s" % (mime, base64.b64encode(path.read_bytes()).decode("ascii"))


def image_data_uri(im, mime, **save_kwargs):
    buf = io.BytesIO()
    im.save(buf, im.format or "WEBP", **save_kwargs)
    return "data:%s;base64,%s" % (mime, base64.b64encode(buf.getvalue()).decode("ascii"))


def crop_photo(size):
    im = Image.open(PHOTO_SRC).convert("RGB")
    tw, th = size
    ratio = tw / th
    w, h = im.size
    if w / h > ratio:
        nw = int(h * ratio)
        left = (w - nw) // 2
        im = im.crop((left, 0, left + nw, h))
    else:
        nh = int(w / ratio)
        top = int((h - nh) * 0.22)
        im = im.crop((0, top, w, top + nh))
    return im.resize((tw, th), Image.LANCZOS)


def rounded_mask(size, radius):
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0], size[1]), radius=radius, fill=255)
    return mask


def font(size):
    return ImageFont.truetype(FONT, size)


def text(d, xy, s, size, fill, bold=0, anchor="la"):
    f = font(size)
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=bold, stroke_fill=fill)


def make_og():
    W, H = 1200, 630
    S = 2  # 2배로 그린 뒤 줄여 계단 현상을 없앤다
    img = Image.new("RGB", (W * S, H * S), CREAM)

    deco = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(deco)
    dd.ellipse((760 * S, -230 * S, 1300 * S, 310 * S), fill=(231, 239, 241, 210))
    img = Image.alpha_composite(img.convert("RGBA"), deco).convert("RGB")
    d = ImageDraw.Draw(img)

    d.rectangle((0, 0, W * S, 6 * S), fill=TEAL)

    # PLAN H 마크 (흰 카드)
    mark = Image.open(MARK_SRC).convert("RGB")
    mw = 150 * S
    mh = int(mark.size[1] * mw / mark.size[0])
    mark = mark.resize((mw, mh), Image.LANCZOS)
    pad = 8 * S
    card = Image.new("RGBA", (mw + 2 * pad, mh + 2 * pad), (255, 255, 255, 255))
    card.putalpha(rounded_mask(card.size, 10 * S))
    card.paste(mark, (pad, pad))
    img.paste(card, (60 * S, 42 * S), card)

    text(d, (60 * S, 236 * S), "현대홈쇼핑GA 강대한사업단", 15 * S, GOLD_DEEP, bold=1)

    text(d, (57 * S, 266 * S), "김대민", 52 * S, INK, bold=2)
    text(d, (60 * S, 342 * S), "팀장 · 금융플래너", 26 * S, TEAL, bold=1)

    text(d, (60 * S, 410 * S), "30여개 보험사 비교 설계 · 정밀 보장분석 · 보험금 청구 안내", 17 * S, INK_SOFT)
    text(d, (60 * S, 452 * S), "보험 상담 · 설계사 지원(커피챗) 문의", 17 * S, MUTED)

    text(d, (60 * S, 552 * S), "010-5575-3205", 20 * S, TEAL, bold=1)

    # 사진 (오른쪽, 둥근 모서리 + 골드 테두리)
    pw, ph = 224 * S, 275 * S
    photo = crop_photo((pw, ph))
    ring = Image.new("RGBA", (pw + 16 * S, ph + 16 * S), (0, 0, 0, 0))
    ring.putalpha(rounded_mask(ring.size, 20 * S))
    ImageDraw.Draw(ring).rounded_rectangle(
        (0, 0, ring.size[0] - 1, ring.size[1] - 1), radius=20 * S, outline=GOLD, width=4 * S)
    inner = photo.convert("RGBA")
    inner.putalpha(rounded_mask((pw, ph), 16 * S))
    ring.paste(inner, (8 * S, 8 * S), inner)
    img.paste(ring, (912 * S, 152 * S), ring)

    img = img.resize((W, H), Image.LANCZOS)
    img.save(OG, "PNG", optimize=True)
    print("og     %s  %.1f KB" % (OG, OG.stat().st_size / 1024))


def main():
    html = TPL.read_text(encoding="utf-8")

    photo = crop_photo((360, 432))
    mark = Image.open(MARK_SRC).convert("RGB")
    mark = mark.resize((640, int(mark.size[1] * 640 / mark.size[0])), Image.LANCZOS)

    for token, value in (
        ("__PHOTO_DATA_URI__", image_data_uri(photo, "image/webp", quality=84, method=6)),
        ("__PLANH_DATA_URI__", image_data_uri(mark, "image/webp", quality=88, method=6)),
        ("__FAVICON_DATA_URI__", data_uri(FAVICON, "image/png")),
    ):
        assert token in html, "template placeholder missing: " + token
        html = html.replace(token, value)

    assert "__PHOTO_DATA_URI__" not in html and "__PLANH_DATA_URI__" not in html \
        and "__FAVICON_DATA_URI__" not in html, "placeholder left unfilled"

    OUT.write_text(html, encoding="utf-8")
    print("built  %s  %.1f KB" % (OUT, OUT.stat().st_size / 1024))

    make_og()


if __name__ == "__main__":
    main()
