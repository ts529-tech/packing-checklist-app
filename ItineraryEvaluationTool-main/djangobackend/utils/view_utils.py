from ..dao.bigquery_client import get_num_of_itinerary_rating
from ..settings.app_config import TOTAL_NUM_OF_ITINERARIES_FOR_USER


def get_user_progress(prolific_id):
    if not prolific_id:
        return {
            "rating_completed": 0,
            "total_required": TOTAL_NUM_OF_ITINERARIES_FOR_USER,
            "progress_percentage": 0,
        }

    rating_completed = get_num_of_itinerary_rating(prolific_id)
    total_required = TOTAL_NUM_OF_ITINERARIES_FOR_USER
    progress_percentage = (
        min((rating_completed / total_required) * 100, 100) if total_required > 0 else 0
    )

    return {
        "rating_completed": rating_completed,
        "total_required": total_required,
        "progress_percentage": progress_percentage,
    }
