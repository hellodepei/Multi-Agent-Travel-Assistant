from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence

from app.tools.poi_tool import POISearchOutput, poi_search_tool


CITY_AREA_PROFILES: Dict[str, List[Dict[str, object]]] = {
    "东京": [
        {
            "area": "上野",
            "strengths": ["交通", "亲子", "慢节奏", "首访"],
            "station_keywords": ["上野", "御徒町"],
            "poi_keywords": ["上野", "浅草", "博物馆"],
            "summary": "交通效率高，酒店选择稳定，适合首访和慢节奏行程。",
        },
        {
            "area": "秋叶原",
            "strengths": ["动漫", "购物", "交通"],
            "station_keywords": ["秋叶原", "神田"],
            "poi_keywords": ["秋叶原", "动漫", "电器", "手办"],
            "summary": "二次元密度高，适合动漫主题和夜间逛街。",
        },
        {
            "area": "新宿",
            "strengths": ["美食", "夜生活", "交通"],
            "station_keywords": ["新宿", "代代木"],
            "poi_keywords": ["新宿", "歌舞伎町", "居酒屋"],
            "summary": "餐饮丰富、换乘方便，但住宿通常略贵。",
        },
        {
            "area": "浅草",
            "strengths": ["美食", "历史", "慢节奏"],
            "station_keywords": ["浅草"],
            "poi_keywords": ["浅草", "雷门", "传统"],
            "summary": "传统街区氛围更强，适合轻松逛吃。",
        },
    ],
    "京都": [
        {
            "area": "四条河原町",
            "strengths": ["美食", "购物", "交通"],
            "station_keywords": ["四条", "河原町", "祇园"],
            "poi_keywords": ["四条", "河原町", "祇园"],
            "summary": "吃住行都均衡，适合第一次住京都。",
        },
        {
            "area": "京都站",
            "strengths": ["交通", "亲子", "首访"],
            "station_keywords": ["京都站"],
            "poi_keywords": ["京都站"],
            "summary": "跨城交通最方便，适合行李较多或亲子出行。",
        },
    ],
    "大阪": [
        {
            "area": "难波",
            "strengths": ["美食", "购物", "交通"],
            "station_keywords": ["难波", "日本桥"],
            "poi_keywords": ["难波", "心斋桥", "道顿堀"],
            "summary": "吃喝购物集中，适合首次体验大阪城市活力。",
        },
        {
            "area": "梅田",
            "strengths": ["交通", "商务", "购物"],
            "station_keywords": ["梅田", "大阪站"],
            "poi_keywords": ["梅田", "大阪站"],
            "summary": "交通中枢，适合跨城联游和注重通勤效率的行程。",
        },
    ],
}


@dataclass
class HotelAreaInput:
    city: str
    preferences: List[str]


@dataclass
class HotelAreaOutput:
    city: str
    recommendation: str
    rationale: str
    supporting_pois: List[str]
    source: str
    warning: Optional[str] = None
    fallback_used: bool = False
    candidate_areas: List[Dict[str, object]] = field(default_factory=list)


def _normalize_preferences(preferences: Sequence[str]) -> List[str]:
    normalized: List[str] = []
    for item in preferences:
        if item == "不想太赶":
            normalized.append("慢节奏")
        else:
            normalized.append(item)
    return normalized


def _poi_text(poi: Dict[str, object]) -> str:
    return " ".join(
        [
            str(poi.get("name", "")),
            str(poi.get("address", "")),
            " ".join(str(x) for x in poi.get("categories", [])),
        ]
    )


def _score_area(
    profile: Dict[str, object],
    preferences: Sequence[str],
    hotel_pois: Sequence[Dict[str, object]],
    transit_pois: Sequence[Dict[str, object]],
) -> Dict[str, object]:
    area = str(profile["area"])
    score = 0.0
    reasons: List[str] = []
    matched_pois: List[str] = []

    strengths = {str(item) for item in profile.get("strengths", [])}
    matched_strengths = [pref for pref in preferences if pref in strengths]
    if matched_strengths:
        score += 2.2 * len(matched_strengths)
        reasons.append("匹配偏好：{}".format("、".join(matched_strengths)))

    station_keywords = [str(item) for item in profile.get("station_keywords", [])]
    poi_keywords = [str(item) for item in profile.get("poi_keywords", [])]

    for poi in list(hotel_pois)[:4]:
        text = _poi_text(poi)
        if area in text or any(keyword in text for keyword in poi_keywords):
            score += 1.8
            matched_pois.append(str(poi.get("name", area)))

    for poi in list(transit_pois)[:4]:
        text = _poi_text(poi)
        if area in text or any(keyword in text for keyword in station_keywords):
            score += 1.4
            matched_pois.append(str(poi.get("name", area)))

    if matched_pois:
        reasons.append("附近检索到酒店/交通点位：{}".format("、".join(dict.fromkeys(matched_pois[:3]))))

    return {
        "area": area,
        "score": round(score, 2),
        "summary": profile.get("summary"),
        "reasons": reasons,
        "matched_pois": list(dict.fromkeys(matched_pois)),
    }


def _default_profiles(city: str) -> List[Dict[str, object]]:
    return CITY_AREA_PROFILES.get(
        city,
        [
            {
                "area": "{}市中心".format(city),
                "strengths": ["交通", "首访"],
                "station_keywords": [],
                "poi_keywords": [city],
                "summary": "优先选择交通便利、回酒店方便的中心区域。",
            }
        ],
    )


def hotel_area_recommendation_tool(city: str, preferences: List[str]) -> HotelAreaOutput:
    normalized_preferences = _normalize_preferences(preferences)
    hotel_pois_output: POISearchOutput = poi_search_tool(city, "酒店")
    transit_pois_output: POISearchOutput = poi_search_tool(city, "交通")

    hotel_pois = list(hotel_pois_output.pois)
    transit_pois = list(transit_pois_output.pois)
    profiles = _default_profiles(city)

    scored_candidates = [
        _score_area(profile, normalized_preferences, hotel_pois, transit_pois)
        for profile in profiles
    ]
    scored_candidates.sort(key=lambda item: item["score"], reverse=True)
    best = scored_candidates[0]

    best_profile = next(profile for profile in profiles if str(profile["area"]) == str(best["area"]))
    summary = str(best_profile.get("summary", "兼顾交通与住宿便利性。"))
    matched_pois = list(best.get("matched_pois", []))

    recommendation = "{}，{}".format(best["area"], summary)
    rationale_parts = []
    if best["reasons"]:
        rationale_parts.extend(best["reasons"])
    else:
        rationale_parts.append("基于城市住宿区域画像，优先选择交通更稳妥的片区。")
    if hotel_pois or transit_pois:
        rationale_parts.append("已结合高德检索到的酒店与交通 POI 做区域打分。")

    warning_parts: List[str] = []
    for item in [hotel_pois_output.warning, transit_pois_output.warning]:
        if item and item not in warning_parts:
            warning_parts.append(item)

    source = (
        "amap_poi+rules"
        if not hotel_pois_output.fallback_used or not transit_pois_output.fallback_used
        else "rules"
    )

    return HotelAreaOutput(
        city=city,
        recommendation=recommendation,
        rationale=" ".join(rationale_parts),
        supporting_pois=matched_pois[:4] or [poi.get("name", city) for poi in (hotel_pois[:2] + transit_pois[:2]) if poi.get("name")],
        source=source,
        warning="; ".join(warning_parts) if warning_parts else None,
        fallback_used=hotel_pois_output.fallback_used and transit_pois_output.fallback_used,
        candidate_areas=[
            {
                "area": item["area"],
                "score": item["score"],
                "summary": item["summary"],
            }
            for item in scored_candidates[:3]
        ],
    )

