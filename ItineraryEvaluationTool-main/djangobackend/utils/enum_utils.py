from enum import Enum
from typing import List, Tuple


def get_enum_value_pairs(_enum: Enum) -> List[Tuple[str, str]]:
    return [(member.value, member.value) for member in _enum]


def get_enums_from_str_list(enum_str_list: List[str], enum_class: Enum) -> List[Enum]:
    return [enum_class(enum_value) for enum_value in enum_str_list]


def get_all_values_for_enum(_enum: Enum) -> List[str]:
    return [member.value for member in _enum]
