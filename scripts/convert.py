# -*- coding: utf-8 -*-
"""관광공사 원본 자료를 앱이 읽는 작은 파일(data/t0~t16.json, data/fest.json)로 바꿔요."""
REG = ["서울","부산","제주","강원","경기","인천","대구","대전","광주","경북","경남","전북","전남","충북","충남","울산","세종"]
AC = {"11":"서울","26":"부산","27":"대구","28":"인천","29":"광주","30":"대전","31":"울산","36":"세종","41":"경기","43":"충북","44":"충남","46":"전남","47":"경북","48":"경남","50":"제주","51":"강원","52":"전북"}
SIDO = [("서울","서울"),("부산","부산"),("대구","대구"),("인천","인천"),("광주","광주"),("대전","대전"),("울산","울산"),("세종","세종"),("경기","경기"),("충청북","충북"),("충북","충북"),("충청남","충남"),("충남","충남"),("경상북","경북"),("경북","경북"),("경상남","경남"),("경남","경남"),("제주","제주"),("강원","강원"),("전북","전북"),("전라북","전북"),("전남","전남"),("전라남","전남")]
TYPES = {"관광지":0,"문화시설":1,"축제·행사":2,"레포츠":3,"숙박":4,"음식점":5}
IMG = "https://tong.visitkorea.or.kr/cms/resource/"


def region_of(code, addr):
    ad = (addr or "").split()
    code = str(code or "")[:2]
    if code == "12":
        return "광주" if len(ad) > 1 and ad[1].endswith("구") else "전남"
    r = AC.get(code)
    if not r and ad:
        for k, v in SIDO:
            if ad[0].startswith(k):
                return v
    return r


def strip_sido(addr):
    ad = (addr or "").split()
    if ad and (ad[0].endswith(("시", "도")) or any(ad[0].startswith(k) for k, _ in SIDO)):
        return " ".join(ad[1:])
    return addr or ""


def num(v):
    try:
        return round(float(v), 5)
    except (TypeError, ValueError):
        return 0


def short_img(u):
    u = (u or "").replace("http://", "https://", 1)
    return u[len(IMG):] if u.startswith(IMG) else u


def tour_files(items):
    """tour_data.json 형식 목록 → {파일번호: 행 목록}"""
    out = {i: [] for i in range(len(REG))}
    for x in items:
        r = region_of(x.get("region_code"), x.get("addr"))
        t = TYPES.get(x.get("type"))
        if r is None or t is None:
            continue
        out[REG.index(r)].append([x.get("name", "").strip(), t, strip_sido(x.get("addr")), (x.get("tel") or "").strip(), num(x.get("x")), num(x.get("y")), short_img(x.get("img"))])
    return out


def fest_rows(items):
    rows = []
    for x in items:
        r = region_of(x.get("area"), x.get("addr"))
        if r is None or len(x.get("start", "")) != 8:
            continue
        rows.append([x["name"].strip(), x["start"], x.get("end") or x["start"], REG.index(r), strip_sido(x.get("addr")), (x.get("tel") or "").split("<")[0].strip()[:30], num(x.get("lon")), num(x.get("lat")), short_img(x.get("img"))])
    rows.sort(key=lambda t: (t[1], t[0]))
    return rows
