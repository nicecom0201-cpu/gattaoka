# -*- coding: utf-8 -*-
"""
가따오까 자동 업데이트 (GitHub Actions에서 매달 실행)
- 한국관광공사 TourAPI에서 전국 장소(관광지·문화시설·축제·레포츠·숙박·음식점)와
  올해 축제 일정을 새로 받아 data/t0~t16.json, data/fest.json 을 바꿔요.
- 인증키는 저장소 Settings → Secrets 의 TOURAPI_KEY 에서 읽어요. (코드에 적지 않아요)
- 새로 받은 자료가 지금보다 너무 적으면(오류 의심) 파일을 바꾸지 않아요.
"""
import datetime as dt
import json
import os
import sys
import time

import requests

sys.path.insert(0, os.path.dirname(__file__))
import convert  # noqa: E402

KEY = os.environ.get("TOURAPI_KEY", "").strip()
BASE = "https://apis.data.go.kr/B551011/KorService2/"
DATA = os.path.join(os.path.dirname(__file__), "..", "data")
TYPES = {12: "관광지", 14: "문화시설", 15: "축제·행사", 28: "레포츠", 32: "숙박", 39: "음식점"}


def call(op, **extra):
    params = {"serviceKey": KEY, "MobileOS": "ETC", "MobileApp": "Gattaoka", "_type": "json", "numOfRows": 1000}
    params.update(extra)
    for attempt in range(3):
        try:
            res = requests.get(BASE + op, params=params, timeout=60)
            if "LIMITED_NUMBER_OF_SERVICE_REQUESTS" in res.text:
                sys.exit("오늘 사용량 초과 - 다음 실행 때 다시 시도해요")
            if "SERVICE_KEY_IS_NOT_REGISTERED" in res.text:
                sys.exit("인증키(TOURAPI_KEY)가 올바르지 않아요")
            body = res.json()["response"]["body"]
            items = (body.get("items") or {})
            items = items.get("item", []) if isinstance(items, dict) else []
            return ([items] if isinstance(items, dict) else items), int(body.get("totalCount", 0))
        except (requests.RequestException, ValueError, KeyError) as e:
            print("  다시 시도:", e)
            time.sleep(5)
    sys.exit(f"{op} 요청 실패")


def fetch_all(op, **extra):
    out, page = [], 1
    while True:
        items, total = call(op, pageNo=page, **extra)
        out += items
        print(f"  {op} {extra} {len(out)}/{total}")
        if len(out) >= total or not items:
            return out
        page += 1
        time.sleep(0.3)


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return []


def save(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, separators=(",", ":"))


def main():
    if not KEY:
        sys.exit("TOURAPI_KEY 가 없어요. 저장소 Settings → Secrets and variables → Actions 에 등록하세요.")

    # 1) 전국 장소
    items = []
    for tid, name in TYPES.items():
        for it in fetch_all("areaBasedList2", contentTypeId=tid, arrange="C"):
            items.append({"type": name, "name": it.get("title", ""), "addr": (it.get("addr1", "") + " " + it.get("addr2", "")).strip(),
                          "tel": it.get("tel", ""), "img": it.get("firstimage", ""), "x": it.get("mapx"), "y": it.get("mapy"),
                          "region_code": it.get("lDongRegnCd", "") or it.get("areacode", "")})
    files = convert.tour_files(items)
    old_total = sum(len(load(os.path.join(DATA, f"t{i}.json"))) for i in range(17))
    new_total = sum(len(v) for v in files.values())
    print(f"장소: 기존 {old_total} → 새 {new_total}")
    if new_total >= old_total * 0.8:
        for i, rows in files.items():
            save(os.path.join(DATA, f"t{i}.json"), rows)
    else:
        print("⚠ 새 장소 자료가 너무 적어서 바꾸지 않았어요")

    # 2) 축제 일정: 올해 1월 1일부터 (12월이면 내년 일정도 함께)
    year = dt.date.today().year
    fest = []
    for it in fetch_all("searchFestival2", eventStartDate=f"{year}0101", arrange="A"):
        fest.append({"name": it.get("title", ""), "start": it.get("eventstartdate", ""), "end": it.get("eventenddate", ""),
                     "addr": (it.get("addr1", "") + " " + it.get("addr2", "")).strip(), "tel": it.get("tel", ""),
                     "img": it.get("firstimage", "") or it.get("firstimage2", ""), "lon": it.get("mapx", ""), "lat": it.get("mapy", ""),
                     "area": it.get("lDongRegnCd", "") or it.get("areacode", "")})
    rows = convert.fest_rows(fest)
    old_f = len(load(os.path.join(DATA, "fest.json")))
    print(f"축제: 기존 {old_f} → 새 {len(rows)}")
    if len(rows) >= min(old_f * 0.5, 200) or (dt.date.today().month <= 2 and len(rows) >= 50):
        save(os.path.join(DATA, "fest.json"), rows)
    else:
        print("⚠ 새 축제 자료가 너무 적어서 바꾸지 않았어요")


if __name__ == "__main__":
    main()
