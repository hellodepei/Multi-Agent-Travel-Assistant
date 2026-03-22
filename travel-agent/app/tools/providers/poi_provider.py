from __future__ import annotations

from typing import Dict, List

import httpx

from app.config import get_settings
from app.tools.providers.common import ProviderResult, build_client


AMAP_CATEGORY_KEYWORDS = {
    "动漫": "动漫,二次元,手办,漫画",
    "美食": "美食,餐厅,小吃,居酒屋",
    "亲子": "亲子,主题乐园,动物园,博物馆",
    "博物馆": "博物馆,美术馆,展览馆",
    "历史": "古迹,历史景点,寺庙,神社",
    "室内": "室内景点,博物馆,购物中心,展馆",
    "自由活动": "商圈,购物中心,步行街",
    "城市漫游": "地标,街区,商圈,公园",
    "当地美食": "本地美食,餐厅,市场",
    "酒店": "酒店,住宿",
    "交通": "地铁站,车站,交通枢纽",
    "景点": "景点,地标,旅游",
}


class AmapPOIProvider:
    name = "amap"

    def __init__(self) -> None:
        self.settings = get_settings()

    def _search_via_amap(self, city: str, category: str, limit: int) -> List[Dict[str, object]]:
        keywords = AMAP_CATEGORY_KEYWORDS.get(category, category)
        queries = [
            {"keywords": keywords, "city": city, "citylimit": "true"},
            {"keywords": "{} {}".format(city, keywords), "citylimit": "false"},
        ]

        normalized: List[Dict[str, object]] = []
        with build_client() as client:
            for query in queries:
                response = client.get(
                    "{}/v3/place/text".format(self.settings.poi_base_url.rstrip("/")),
                    params={
                        **query,
                        "offset": limit,
                        "page": 1,
                        "extensions": "base",
                        "key": self.settings.poi_api_key,
                    },
                )
                response.raise_for_status()
                payload = response.json()
                pois = payload.get("pois", [])

                for item in pois:
                    name = item.get("name")
                    if not name:
                        continue
                    normalized.append(
                        {
                            "name": name,
                            "address": item.get("address") or item.get("pname") or city,
                            "categories": [item.get("type")] if item.get("type") else [category],
                            "location": item.get("location"),
                        }
                    )
                if normalized:
                    break
        return normalized[:limit]

    def _search_via_serpapi(self, city: str, category: str, limit: int) -> List[Dict[str, object]]:
        if not self.settings.search_api_key:
            return []

        query = "{} {} 推荐地点".format(city, category)
        with httpx.Client(timeout=self.settings.default_timeout_seconds) as client:
            response = client.get(
                self.settings.search_base_url,
                params={
                    "engine": "google",
                    "q": query,
                    "api_key": self.settings.search_api_key,
                    "hl": "zh-cn",
                    "gl": "cn",
                },
            )
            response.raise_for_status()
            payload = response.json()
            organic = payload.get("organic_results", [])

        results: List[Dict[str, object]] = []
        for item in organic[:limit]:
            title = (item.get("title") or "").strip()
            snippet = (item.get("snippet") or "").strip()
            if not title:
                continue
            clean_name = title.split("-")[0].split("|")[0].strip()
            results.append(
                {
                    "name": clean_name,
                    "address": city,
                    "categories": [category, "search"],
                    "snippet": snippet,
                    "url": item.get("link"),
                }
            )
        return results

    def search_pois(self, city: str, category: str, limit: int = 5) -> ProviderResult:
        if not self.settings.poi_api_key and not self.settings.search_api_key:
            return ProviderResult(
                success=False,
                source=self.name,
                warning="Missing POI_API_KEY/MAP_API_KEY and SEARCH_API_KEY, fallback POI data used.",
                fallback_used=True,
                data={},
            )

        amap_results: List[Dict[str, object]] = []
        if self.settings.poi_api_key:
            amap_results = self._search_via_amap(city, category, limit)
        if amap_results:
            return ProviderResult(
                success=True,
                source=self.name,
                data={"pois": amap_results, "resolved_city": city},
                raw={"count": len(amap_results), "category": category},
            )

        search_results = self._search_via_serpapi(city, category, limit)
        if search_results:
            return ProviderResult(
                success=True,
                source="serpapi",
                warning="AMap returned no direct POI results; search-based place suggestions were used.",
                data={"pois": search_results, "resolved_city": city},
                raw={"count": len(search_results), "category": category},
            )

        return ProviderResult(
            success=False,
            source=self.name,
            warning="No POI results found from AMap or search enrichment, fallback POI data used.",
            fallback_used=True,
            data={},
        )

