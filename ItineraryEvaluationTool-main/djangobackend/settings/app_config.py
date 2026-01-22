import json
import os
from . import is_production

KEY_TOTAL_NUM_OF_ITINERARIES_FOR_USER = "total_num_of_itineraries_for_user"
KEY_PROLIFIC_EXIT_CODE = "prolific_exit_code"


def load_config() -> str:
    """Load config from GCS in production, local file in development."""
    if is_production():
        from ..dao.gcs_client import get_app_config
        return get_app_config()
    else:
        # Load from local config.json file
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
        with open(config_path, "r", encoding="utf-8") as f:
            return f.read()


CONFIGS = json.loads(load_config())
TOTAL_NUM_OF_ITINERARIES_FOR_USER = CONFIGS[KEY_TOTAL_NUM_OF_ITINERARIES_FOR_USER]
PROLIFIC_EXIT_CODE = CONFIGS[KEY_PROLIFIC_EXIT_CODE]
