from datetime import timedelta, time
from typing import Iterable, Set, Dict, Optional


class POI:
    def __init__(
        self,
        id: str,
        name: str,
        zone: int,  # now int
        popularity: float,
        categories: Iterable[str],
        transportations: Iterable[str],
        holidays: Iterable[str],
        opening_time: time,
        closing_time: time,
        duration_min: int,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        cost_category: Optional[str] = None,
        hourly_visit_suitability: Optional[Dict[str, float]] = None,
    ) -> None:
        # private attributes
        self._id: str = id
        self._name: str = name
        self._zone: int = int(zone)  # enforce int
        self._popularity: float = float(popularity)
        self._categories: Set[str] = set(categories or [])
        self._transportations: Set[str] = set(transportations or [])
        self._holidays: Set[str] = set(holidays or [])
        self._opening_time: time = opening_time
        self._closing_time: time = closing_time
        self._duration: timedelta = timedelta(minutes=int(duration_min))
        self._lat: Optional[float] = float(lat) if lat is not None else None
        self._lon: Optional[float] = float(lon) if lon is not None else None
        self._cost_category: Optional[str] = cost_category
        self._hourly_visit_suitability: Dict[str, float] = dict(hourly_visit_suitability or {})

    @property
    def id(self) -> str:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def zone(self) -> int:  # int return
        return self._zone

    @property
    def popularity(self) -> float:
        return self._popularity

    @property
    def categories(self) -> Set[str]:
        return self._categories

    @property
    def transportations(self) -> Set[str]:
        return self._transportations

    @property
    def holidays(self) -> Set[str]:
        return self._holidays

    @property
    def opening_time(self) -> time:
        return self._opening_time

    @property
    def closing_time(self) -> time:
        return self._closing_time

    @property
    def duration(self) -> timedelta:
        return self._duration

    @property
    def duration_min(self) -> int:
        return int(self._duration.total_seconds() // 60)

    @property
    def lat(self) -> Optional[float]:
        return self._lat

    @property
    def lon(self) -> Optional[float]:
        return self._lon

    @property
    def cost_category(self) -> Optional[str]:
        return self._cost_category

    @property
    def hourly_visit_suitability(self) -> Dict[str, float]:
        return self._hourly_visit_suitability

    def __repr__(self) -> str:
        return (
            "POI("
            f"id={self._id!r}, name={self._name!r}, zone={self._zone}, "
            f"popularity={self._popularity}, "
            f"categories={sorted(self._categories)!r}, "
            f"transportations={sorted(self._transportations)!r}, "
            f"holidays={sorted(self._holidays)!r}, "
            f"opening_time={self._opening_time}, closing_time={self._closing_time}, "
            f"duration_min={self.duration_min}, "
            f"lat={self._lat}, lon={self._lon}, cost_category={self._cost_category!r}"
            ")"
        )
