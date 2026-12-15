from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
F = "/workspace/fonts/"
navy = (31, 58, 95)
sky = (140, 176, 224)
cream = (250, 249, 245)
accent = (31, 111, 235)


def font(size, weight=700):
    return ImageFont.truetype(F + f"NotoSansKR-{weight}.ttf", size)


def wrap(d, text, fnt, max_w):
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


img = Image.new("RGB", (W, H), navy)
d = ImageDraw.Draw(img)

for y in range(H):
    t = y / H
    r = int(31 + (16 - 31) * t)
    g = int(58 + (30 - 58) * t)
    b = int(95 + (52 - 95) * t)
    d.line([(0, y), (W, y)], fill=(r, g, b))

d.text((70, 62), "늦을 때, 비울 때, 한 줄로 정리", font=font(32, 500), fill=sky)
d.text((66, 116), "지각·병가 완벽 사유 연구소", font=font(78, 700), fill=(255, 255, 255))
d.text((70, 242), "상황별 현실 사유 71개 · 꼬리 질문 방어 · 대상별 복붙 메시지", font=font(28, 500), fill=(214, 226, 243))

# 말풍선 카드 (실제 예시 문장)
x0, y0, x1, y1 = 70, 314, 776, 516
d.rounded_rectangle([x0 + 6, y0 + 8, x1 + 6, y1 + 8], radius=22, fill=(11, 21, 38))
d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=cream)
d.text((x0 + 26, y0 + 20), "직장 상사에게 보내는 문장", font=font(21, 700), fill=navy)
sample = ("팀장님, 죄송합니다. 택시에서 내리다 지갑을 두고 내려서 "
          "기사님이 돌아오는 중입니다. 이것만 받고 5분 늦을 것 같습니다.")
y = y0 + 60
for line in wrap(d, sample, font(25, 500), x1 - x0 - 52):
    d.text((x0 + 26, y), line, font=font(25, 500), fill=(52, 62, 78))
    y += 38

# 오른쪽 상황별 개수
tags = [("지각", "14"), ("연차·반차", "12"), ("병가·병원", "12"),
        ("조퇴·외출", "12"), ("학교·강의", "10"), ("약속·모임", "11")]
tx, ty = 824, 314
for label, n in tags:
    d.rounded_rectangle([tx, ty, tx + 300, ty + 40], radius=11, fill=(45, 75, 116))
    d.text((tx + 15, ty + 7), label, font=font(21, 700), fill=(232, 240, 252))
    w = d.textlength(n, font=font(21, 700))
    d.text((tx + 285 - w, ty + 7), n, font=font(21, 700), fill=sky)
    ty += 49

# 하단
d.text((70, 552), "reason-lab.pages.dev", font=font(26, 500), fill=(150, 172, 204))
badge = "무료 · 회원가입 없음"
bx = 70 + d.textlength("reason-lab.pages.dev", font=font(26, 500)) + 26
bw = d.textlength(badge, font=font(21, 700))
d.rounded_rectangle([bx, 546, bx + bw + 30, 588], radius=21, fill=accent)
d.text((bx + 15, 553), badge, font=font(21, 700), fill=(255, 255, 255))

img.save("/workspace/apps/reason-lab/og.png", "PNG", optimize=True)
print("saved", img.size)
