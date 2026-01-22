from datetime import datetime


def get_epoch_second_from_iso_string(timestamp_str: str) -> int:
    dt = datetime.fromisoformat(timestamp_str)
    return int(dt.timestamp())
