"""Field types shared by the response schemas."""

from datetime import datetime, timezone
from typing import Annotated

from pydantic import AfterValidator

# The database stores naive UTC. Without an offset in the JSON, browsers would
# read these times as local time.
UTCDatetime = Annotated[
    datetime,
    AfterValidator(lambda d: d.replace(tzinfo=timezone.utc) if d.tzinfo is None else d),
]
