from typing import List


def get_id_from_city_name(city_name: str) -> str:
    return city_name.replace(", ", "|").replace(" ", "_")


def get_ids_from_city_names(city_names: List[str]) -> List[str]:
    return [get_id_from_city_name(city_name) for city_name in city_names]


def get_city_name_from_id(city_id: str) -> str:
    return city_id.replace("_", " ").replace("|", ", ")
