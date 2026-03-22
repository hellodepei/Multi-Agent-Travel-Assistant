from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from app.tools.providers.poi_provider import AmapPOIProvider


FALLBACK_POIS = {
    "东京": {
        "动漫": ["秋叶原", "池袋 Sunshine City", "三鹰之森吉卜力美术馆"],
        "美食": ["筑地场外市场", "新宿居酒屋街", "浅草雷门周边小吃"],
        "亲子": ["东京迪士尼乐园", "上野动物园", "teamLab Planets"],
        "博物馆": ["东京国立博物馆", "森美术馆", "江户东京博物馆"],
        "室内": ["teamLab Planets", "三鹰之森吉卜力美术馆", "东京国立博物馆"],
        "酒店": ["东京站酒店群", "上野酒店群", "新宿酒店群"],
        "交通": ["东京站", "上野站", "新宿站"],
    },
    "京都": {
        "美食": ["锦市场", "祗园甜品店", "先斗町料理"],
        "历史": ["清水寺", "伏见稻荷大社", "二条城"],
        "室内": ["京都国际漫画博物馆", "京都铁道博物馆", "京都水族馆"],
        "酒店": ["京都站酒店群", "四条河原町酒店群"],
        "交通": ["京都站", "四条站"],
    },
    "大阪": {
        "美食": ["道顿堀", "黑门市场", "新世界串店"],
        "亲子": ["环球影城", "海游馆", "天保山摩天轮"],
        "室内": ["海游馆", "大阪生活今昔馆", "国立国际美术馆"],
        "酒店": ["难波酒店群", "梅田酒店群"],
        "交通": ["难波站", "梅田站", "新大阪站"],
    },
}


@dataclass
class POISearchInput:
    city: str
    category: str


@dataclass
class POISearchOutput:
    city: str
    category: str
    pois: List[Dict[str, object]]
    source: str
    warning: Optional[str] = None
    fallback_used: bool = False


def poi_search_tool(city: str, category: str) -> POISearchOutput:
    provider = AmapPOIProvider()
    try:
        result = provider.search_pois(city, category)
    except Exception as exc:  # pragma: no cover - network error fallback
        result = None
        warning = "POI API error: {}. Fallback POI data used.".format(exc)
    else:
        warning = result.warning

    if not result or not result.success:
        fallback_names = FALLBACK_POIS.get(city, {}).get(category, FALLBACK_POIS.get(city, {}).get("室内", []))
        fallback_pois = [{"name": name, "address": city, "categories": [category]} for name in fallback_names]
        return POISearchOutput(
            city=city,
            category=category,
            pois=fallback_pois,
            source="fallback",
            warning=warning or (result.warning if result else None),
            fallback_used=True,
        )

    return POISearchOutput(
        city=str(result.data.get("resolved_city", city)),
        category=category,
        pois=list(result.data.get("pois", [])),
        source=result.source,
        warning=result.warning,
        fallback_used=result.fallback_used,
    )

