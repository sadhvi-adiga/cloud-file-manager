
from unittest.mock import MagicMock, patch

from app.services.s3_storage import delete_from_s3
from app.config import settings


@patch("app.services.s3_storage.get_s3_client")
def test_delete_from_s3(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    storage_key = "1/test-object"

    delete_from_s3(storage_key)

    mock_client.delete_object.assert_called_once_with(
        Bucket=settings.s3_bucket_name,
        Key=storage_key,
    )
