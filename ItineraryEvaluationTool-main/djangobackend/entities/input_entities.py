from enum import Enum
from typing import List, Optional, Tuple
from datetime import time
from uuid import uuid4
import json


# Need to update the frontend when adding new algorithms
# See: djangobackend/templates/user_choice_input.html (algorithm dropdown)
class PlanningAlgo(Enum):
    ALGO_DUMMY = "DUMMY"
    ALGO_GREEDY = "GREEDY"
    ALGO_DP = "DP"


class Transportation(Enum):
    TRANSPORTATION_BUS = "BUS"
    TRANSPORTATION_CAR = "CAR"
    TRANSPORTATION_TRAIN = "TRAIN"
    TRANSPORTATION_BOAT = "BOAT"
    TRANSPORTATION_WALK = "WALK"


class TravelSchedule(Enum):
    SCHEDULE_RELAXED = "RELAXED"
    SCHEDULE_BALANCED = "BALANCED"
    SCHEDULE_PACKED = "PACKED"


class Budget(Enum):
    BUDGET_LOW = "$"
    BUDGET_MID = "$$"
    BUDGET_HIGH = "$$$"


class Experience(Enum):
    AMUSEMENT = "AMUSEMENT"
    BEACH = "BEACH"
    CULTURE = "CULTURE"
    HISTORY = "HISTORY"
    LANDMARK = "LANDMARK"
    MOUNTAIN = "MOUNTAIN"
    MUSEUM = "MUSEUM"
    OTHERS = "OTHERS"
    PARK = "PARK"


class ItineraryPlace:
    def __init__(
        self,
        place_id: str,
        place_name: str,
        from_timestamp_sec: int,
        to_timestamp_sec: int,
        place_category: set[str],
    ):
        self._place_id: str = place_id
        self._place_name: str = place_name
        self._from_timestamp_sec: int = from_timestamp_sec
        self._to_timestamp_sec: int = to_timestamp_sec
        self._place_category: set[str] = place_category or set()

    def __dict__(self):
        return {
            "place_id": self._place_id,
            "place_name": self._place_name,
            "from_timestamp_sec": self._from_timestamp_sec,
            "to_timestamp_sec": self._to_timestamp_sec,
            "place_category": list(self._place_category),  # sets → JSON-friendly
        }


class Itinerary:
    def __init__(
        self,
        places: List[ItineraryPlace],
        planning_algo: PlanningAlgo,
        algo_version: str,
    ):
        self._itinerary_id: str = str(uuid4())
        self._places: List[ItineraryPlace] = places
        self._planning_algo: PlanningAlgo = planning_algo
        self._algo_version: str = algo_version

    @property
    def itinerary_id(self):
        return self._itinerary_id

    @property
    def planning_algo(self):
        return self._planning_algo

    @property
    def review_sequence(self):
        return self._review_sequence

    def __dict__(self):
        return {
            "itinerary_id": self._itinerary_id,
            "places": [place.__dict__() for place in self._places],
            "planning_algo": self._planning_algo.value,
            "algo_version": self._algo_version,
        }

    def __str__(self):
        return json.dumps(self.__dict__(), indent=4)


class Itineraries:
    def __init__(self, itineraries: List[Itinerary]):
        self._itineraries_id: str = str(uuid4())
        self._itineraries: List[Itinerary] = itineraries

    def __dict__(self):
        _dict = {itn.planning_algo.value: itn.__dict__() for itn in self._itineraries}
        return {
            "itineraries_id": self._itineraries_id,
            "itineraries": _dict,
        }

    def __str__(self):
        return json.dumps(self.__dict__(), indent=4)


class AllInputArgs:
    def __init__(
        self,
        start_timestamp_sec: int,
        end_timestamp_sec: int,
        destination_id: str,
        experiences: List[Experience],
        schedule: TravelSchedule,
        algorithm: PlanningAlgo,
        budget: Budget,
        availability: Optional[List[Tuple[time, time]]] = None,
    ):
        self._start_timestamp_sec: int = start_timestamp_sec
        self._end_timestamp_sec: int = end_timestamp_sec
        self._destination_id: str = destination_id
        self._experiences: List[Experience] = experiences
        self._schedule: TravelSchedule = schedule
        self._algorithm: PlanningAlgo = algorithm
        self._budget: Budget = budget
        self._availability: Optional[List[Tuple[time, time]]] = availability

    @property
    def start_timestamp_sec(self):
        return self._start_timestamp_sec

    @property
    def end_timestamp_sec(self):
        return self._end_timestamp_sec

    @property
    def destination_id(self):
        return self._destination_id

    @property
    def experiences(self):
        return self._experiences

    @property
    def schedule(self):
        return self._schedule

    @property
    def algorithm(self):
        return self._algorithm

    @property
    def budget(self):
        return self._budget

    @property
    def availability(self):
        return self._availability

    def __dict__(self):
        result = {
            "start_timestamp_sec": self._start_timestamp_sec,
            "end_timestamp_sec": self._end_timestamp_sec,
            "destination_id": self._destination_id,
            "experiences": [experience.value for experience in self._experiences],
            "algorithm": self._algorithm.value,
            "schedule": self._schedule.value,
            "budget": self._budget.value,
        }
        if self._availability:
            result["availability"] = [
                {"start": start.strftime("%H:%M"), "end": end.strftime("%H:%M")}
                for start, end in self._availability
            ]
        return result

    def __str__(self):
        return json.dumps(self.__dict__(), indent=4)
