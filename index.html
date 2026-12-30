"""
GachaPulse — 멀티 게임 픽업 일정 자동 수집 봇 (auto_updater.py)
=================================================================
GitHub Actions에서 주기적으로 실행되어 6개 게임(명조, 젠존제, 이환, 카제나,
아주르 프로밀리아, 실버 팰리스)의 현재/예정 픽업 정보를 자동 수집하고,
웹사이트가 읽어갈 `data.json` 및 캐시 이미지를 생성합니다.

핵심 동작 방식:
1. Gemini API (Google Search 그라운딩 활성화)를 이용해 6개 게임의 최신 한국 서버(KST)
   픽업 일정, 캐릭터/전용 무기 정보, 배너 이미지 URL을 실시간 검색 후 JSON으로 추출합니다.
2. 수집된 배너 이미지는 핫링크 차단(엑스박스)을 막기 위해 `assets/banners/` 폴더에
   직접 다운로드하여 로컬 경로로 저장합니다.
3. 특정 게임의 수집이 일시적으로 실패하더라도 기존 `data.json`의 해당 게임 데이터를
   보존하는 Fallback(안전장치)을 적용합니다.

필요 환경변수:
- GEMINI_API_KEY: Google AI Studio에서 무료로 발급받은 Gemini API 키
"""

import json
import os
import re
import hashlib
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional
import requests

# ==============================================================================
# 1. 기본 설정 및 경로 정의
# ==============================================================================
KST = timezone(timedelta(hours=9))
DATA_FILE = Path("data.json")
BANNER_DIR = Path("assets/banners")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

# 6개 대상 게임 정보 및 검색 키워드
TARGET_GAMES = [
    {
        "id": "wuwa",
        "name": "명조: 워더링 웨이브 (Wuthering Waves)",
        "accent": "#22d3ee",
        "weapon_label": "전용 무기",
        "search_hint": "명조 현재 픽업 튜닝 일정 캐릭터 전용무기 한국 서버",
    },
    {
        "id": "zzz",
        "name": "젠레스 존 제로 (Zenless Zone Zero)",
        "accent": "#facc15",
        "weapon_label": "전용 W-엔진",
        "search_hint": "젠레스 존 제로 젠존제 현재 픽업 독점 채널 W-엔진 일정",
    },
    {
        "id": "nte",
        "name": "이환 (Neverness to Everness)",
        "accent": "#e879f9",
        "weapon_label": "전용 장비",
        "search_hint": "이환 NTE 현재 픽업 한정 보드 캐릭터 일정 한국 서버",
    },
    {
        "id": "czn",
        "name": "카오스 제로 나이트메어 (카제나)",
        "accent": "#f43f5e",
        "weapon_label": "전용 파트너",
        "search_hint": "카오스 제로 나이트메어 카제나 현재 픽업 캐릭터 전용 파트너 일정",
    },
    {
        "id": "azur",
        "name": "아주르 프로밀리아 (Azur Promilia)",
        "accent": "#38bdf8",
        "weapon_label": "전용 장비",
        "search_hint": "아주르 프로밀리아 현재 픽업 한정 캐릭터 일정 한국 서버",
    },
    {
        "id": "silver",
        "name": "실버 팰리스 (Silver Palace)",
        "accent": "#cbd5e1",
        "weapon_label": "기간 한정 독백",
        "search_hint": "실버 팰리스 현재 픽업 기간 한정 공연 캐릭터 독백 일정",
    },
]


# ==============================================================================
# 2. 유틸리티 함수 (기존 데이터 로드, 이미지 로컬 캐싱, JSON 정제)
# ==============================================================================
def load_existing_data() -> Dict[str, Any]:
    """기존 data.json이 존재하면 로드하여 Fallback(안전장치)용으로 반환합니다."""
    if DATA_FILE.exists():
        try:
            with DATA_FILE.open("r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[WARN] 기존 data.json 읽기 실패: {e}")
    return {"lastAutoSync": None, "source": "github-actions-bot-v1", "pickups": []}


def extract_json_block(text: str) -> Optional[Any]:
    """AI 응답 텍스트에서 순수 JSON 배열/객체만 안전하게 추출합니다."""
    if not text:
        return None
    # ```json ... ``` 코드 블록 우선 탐색
    fenced = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    candidate = fenced.group(1).strip() if fenced else text.strip()

    # 대괄호 [ ... ] 영역 추출
    start_idx = candidate.find("[")
    end_idx = candidate.rfind("]")
    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
        candidate = candidate[start_idx : end_idx + 1]

    try:
        return json.loads(candidate)
    except json.JSONDecodeError as e:
        print(f"[WARN] JSON 파싱 실패: {e}")
        return None


def cache_banner_image(image_url: str, pickup_id: str) -> str:
    """
    외부 일러스트 URL을 다운로드하여 `assets/banners/` 폴더에 로컬 저장합니다.
    핫링크 차단이나 원본 삭제 시에도 웹사이트에서 이미지가 깨지지 않게 보호합니다.
    실패하면 빈 문자열을 반환해 웹사이트가 자동으로 테마 아트워크를 그리도록 합니다.
    """
    if not image_url or not image_url.startswith(("http://", "https://")):
        return ""

    # 이미 로컬 캐시 경로인 경우 그대로 유지
    if image_url.startswith("./assets/banners/"):
        return image_url

    BANNER_DIR.mkdir(parents=True, exist_ok=True)

    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
            )
        }
        resp = requests.get(image_url, headers=headers, timeout=12, stream=True)
        resp.raise_for_status()

        content_type = resp.headers.get("Content-Type", "").lower()
        if "image/" not in content_type:
            return ""

        ext = ".webp"
        if "png" in content_type:
            ext = ".png"
        elif "jpeg" in content_type or "jpg" in content_type:
            ext = ".jpg"

        safe_hash = hashlib.md5(f"{pickup_id}:{image_url}".encode("utf-8")).hexdigest()[:10]
        filename = f"{re.sub(r'[^a-zA-Z0-9_-]', '', pickup_id)}_{safe_hash}{ext}"
        filepath = BANNER_DIR / filename

        # 최대 5MB까지만 저장
        data = resp.content
        if len(data) > 5 * 1024 * 1024 or len(data) < 1024:
            return ""

        with filepath.open("wb") as f:
            f.write(data)

        return f"./assets/banners/{filename}"
    except Exception as e:
        print(f"[INFO] 이미지 캐싱 건너뜀 ({pickup_id}): {e}")
        return ""


def is_valid_iso_datetime(value: str) -> bool:
    """ISO-8601 형식의 유효한 날짜 문자열인지 검증합니다."""
    if not isinstance(value, str) or not value:
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+09:00"))
        return True
    except ValueError:
        return False


# ==============================================================================
# 3. Gemini API + Google Search 그라운딩을 통한 게임별 최신 픽업 수집
# ==============================================================================
def fetch_game_pickups_via_gemini(game: Dict[str, str], now_kst: datetime) -> Optional[List[Dict[str, Any]]]:
    """
    Gemini REST API에 Google Search 도구를 연결하여 특정 게임의 현재/예정 픽업을 조사합니다.
    """
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY 환경변수가 설정되지 않았습니다.")

    endpoint = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    )

    today_str = now_kst.strftime("%Y-%m-%d %H:%M KST")

    prompt = f"""
현재 시각은 {today_str} 입니다.
Google 검색을 사용하여 [{game['name']}] 게임의 한국 서버(KST) 기준 **현재 진행 중이거나 14일 이내에 시작 예정인 한정 캐릭터 픽업 일정**을 정확히 조사해 주세요.

검색 참고 키워드: {game['search_hint']}

반드시 아래 JSON 배열 스키마로만 응답하세요. 설명이나 사족을 붙이지 마세요.
각 캐릭터의 전용 장비({game['weapon_label']})가 함께 픽업 중이면 `signatureWeapon` 객체에 넣고, 확인되지 않으면 `null`로 두세요.
배너 이미지 URL(`imageUrl`)은 공식 위키나 공지에서 직접 확인된 이미지 주소가 있을 때만 넣고, 확실하지 않으면 빈 문자열 `""`로 두세요.
이미 종료된 픽업은 제외하세요.

JSON 스키마 예시:
[
  {{
    "id": "{game['id']}-고유영문식별자",
    "gameId": "{game['id']}",
    "type": "character",
    "title": "픽업 배너 공식 명칭 · 버전 정보",
    "featured": "픽업 캐릭터 이름 (한국어)",
    "rarity": "5★ 신규 한정 또는 S급 복각 등",
    "isRerun": false,
    "start": "YYYY-MM-DDTHH:MM:00+09:00",
    "end": "YYYY-MM-DDTHH:MM:00+09:00",
    "imageUrl": "",
    "themeColors": ["{game['accent']}", "#0f172a", "#6366f1"],
    "tag": "속성/직업 또는 간단한 특징",
    "signatureWeapon": {{
      "label": "{game['weapon_label']}",
      "name": "전용 무기 이름",
      "rarity": "5★ 전용",
      "note": "간단한 설명"
    }}
  }}
]
""".strip()

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        # Google Search 실시간 그라운딩 활성화
        "tools": [{"google_search": {}}],
        "generationConfig": {
            "temperature": 0.1,
        },
    }

    try:
        resp = requests.post(endpoint, json=payload, timeout=45)
        resp.raise_for_status()
        body = resp.json()

        candidates = body.get("candidates", [])
        if not candidates:
            return None

        parts = candidates[0].get("content", {}).get("parts", [])
        full_text = "\n".join(p.get("text", "") for p in parts if "text" in p)
        parsed = extract_json_block(full_text)

        if not isinstance(parsed, list):
            return None

        valid_items: List[Dict[str, Any]] = []
        for idx, item in enumerate(parsed):
            if not isinstance(item, dict):
                continue
            featured = str(item.get("featured", "")).strip()
            start = str(item.get("start", "")).strip()
            end = str(item.get("end", "")).strip()

            if not featured or not is_valid_iso_datetime(start) or not is_valid_iso_datetime(end):
                continue

            # 이미 종료된 픽업 필터링
            end_dt = datetime.fromisoformat(end.replace("Z", "+09:00"))
            if end_dt <= now_kst:
                continue

            pickup_id = str(item.get("id") or f"{game['id']}-auto-{idx}").strip()
            raw_img = str(item.get("imageUrl", "")).strip()
            cached_img = cache_banner_image(raw_img, pickup_id)

            sig_weapon = item.get("signatureWeapon")
            if isinstance(sig_weapon, dict) and sig_weapon.get("name"):
                clean_weapon = {
                    "label": str(sig_weapon.get("label") or game["weapon_label"]),
                    "name": str(sig_weapon.get("name")).strip(),
                    "rarity": str(sig_weapon.get("rarity") or "5★ 전용"),
                    "note": str(sig_weapon.get("note") or ""),
                }
            else:
                clean_weapon = None

            theme_colors = item.get("themeColors")
            if not (isinstance(theme_colors, list) and len(theme_colors) == 3):
                theme_colors = [game["accent"], "#0f172a", "#6366f1"]

            valid_items.append(
                {
                    "id": pickup_id,
                    "gameId": game["id"],
                    "type": "character",
                    "title": str(item.get("title") or f"{game['name']} 한정 픽업").strip(),
                    "featured": featured,
                    "rarity": str(item.get("rarity") or "5★ 한정").strip(),
                    "isRerun": bool(item.get("isRerun", False)),
                    "start": start,
                    "end": end,
                    "imageUrl": cached_img,
                    "themeColors": theme_colors,
                    "tag": str(item.get("tag") or "").strip(),
                    "signatureWeapon": clean_weapon,
                }
            )

        return valid_items
    except Exception as e:
        print(f"[ERROR] {game['id']} 수집 실패: {e}")
        return None


# ==============================================================================
# 4. 메인 실행 파이프라인 (안전장치 병합 + data.json 저장)
# ==============================================================================
def main() -> None:
    now_kst = datetime.now(KST)
    print(f"=== GachaPulse 자동 수집 시작 ({now_kst.strftime('%Y-%m-%d %H:%M:%S KST')}) ===")

    existing = load_existing_data()
    existing_pickups: List[Dict[str, Any]] = existing.get("pickups", [])

    merged_pickups: List[Dict[str, Any]] = []
    updated_games: List[str] = []
    fallback_games: List[str] = []

    for game in TARGET_GAMES:
        gid = game["id"]
        print(f"-> [{gid}] {game['name']} 검색 중...")
        new_items = fetch_game_pickups_via_gemini(game, now_kst)

        if new_items and len(new_items) > 0:
            merged_pickups.extend(new_items)
            updated_games.append(gid)
            print(f"   [OK] {len(new_items)}개 픽업 갱신 완료")
        else:
            # Fallback: 수집 실패 시 기존 data.json의 해당 게임 데이터 유지
            prev_items = [p for p in existing_pickups if p.get("gameId") == gid]
            merged_pickups.extend(prev_items)
            fallback_games.append(gid)
            print(f"   [FALLBACK] 기존 데이터 {len(prev_items)}개 유지")

    # 최종 data.json 구조 생성
    output_payload = {
        "lastAutoSync": now_kst.isoformat(),
        "source": "github-actions-gemini-search-bot",
        "updatedGames": updated_games,
        "fallbackGames": fallback_games,
        "pickups": merged_pickups,
    }

    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(output_payload, f, ensure_ascii=False, indent=2)

    print(f"=== 저장 완료: {DATA_FILE} (총 {len(merged_pickups)}개 픽업) ===")


if __name__ == "__main__":
    main()
