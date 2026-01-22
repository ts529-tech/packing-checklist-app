import random
import time
from datetime import time as dt_time
from ..entities.input_entities import (
    AllInputArgs,
    Experience,
    TravelSchedule,
    PlanningAlgo,
    Budget,
)
from ..utils.enum_utils import get_all_values_for_enum, get_enums_from_str_list
from ..dao.poi_loader import ALL_CITY_IDS


def random_input_args() -> AllInputArgs:
    start_timestamp_sec = int(time.time())
    experiences = get_all_values_for_enum(Experience)
    algorithms = get_all_values_for_enum(PlanningAlgo)
    schedules = get_all_values_for_enum(TravelSchedule)
    budgets = get_all_values_for_enum(Budget)

    # Use default availability window: 9am-8pm (continuous)
    availability = [
        (dt_time(9, 0), dt_time(20, 0))   # 9:00 AM - 8:00 PM
    ]
    
    # Commented out: Randomly decide whether to include custom availability windows
    # # 50% chance: use default (None)
    # # 50% chance: create custom availability windows
    # availability = None
    # if random.choice([True, False]):
    #     # Create 1-2 time windows
    #     num_windows = random.randint(1, 2)
    #     if num_windows == 1:
    #         # Single window (e.g., 9am-8pm)
    #         start_hour = random.randint(8, 10)
    #         end_hour = random.randint(18, 21)
    #         availability = [(dt_time(start_hour, 0), dt_time(end_hour, 0))]
    #     else:
    #         # Two windows with a break (e.g., morning and afternoon)
    #         morning_start = random.randint(8, 9)
    #         morning_end = random.randint(11, 13)
    #         afternoon_start = random.randint(14, 15)
    #         afternoon_end = random.randint(18, 21)
    #         availability = [
    #             (dt_time(morning_start, 0), dt_time(morning_end, 0)),
    #             (dt_time(afternoon_start, 0), dt_time(afternoon_end, 0))
    #         ]

    return AllInputArgs(
        start_timestamp_sec=start_timestamp_sec,
        end_timestamp_sec=start_timestamp_sec + random.randint(0, 7 * 24 * 60 * 60),
        destination_id=random.choice(ALL_CITY_IDS),
        experiences=get_enums_from_str_list(
            random.sample(experiences, random.randint(1, len(experiences))), Experience
        ),
        schedule=TravelSchedule(random.choice(schedules)),
        algorithm=PlanningAlgo(random.choice(["GREEDY", "DP"])),
        budget=Budget(random.choice(budgets)),
        availability=availability,
    )
