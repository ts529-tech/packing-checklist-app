from google.cloud import storage

GCP_PROJECT_ID = "flyenjoy-1052d"
GCS_BUCKET_NAME = "planning-data-collection"
APP_CONFIG_GCS_LOCATION = "configs/config.json"
POIS_GCS_LOCATION = "poi/rtdb-pois-export.json"

GCS_CLIENT = storage.Client(project=GCP_PROJECT_ID)
DATA_COLLECTION_BUCKET = GCS_CLIENT.bucket(GCS_BUCKET_NAME)


def get_app_config() -> str:
    blob = DATA_COLLECTION_BUCKET.blob(APP_CONFIG_GCS_LOCATION)
    return blob.download_as_text()


def get_pois_file() -> str:
    blob = DATA_COLLECTION_BUCKET.blob(POIS_GCS_LOCATION)
    return blob.download_as_text()
