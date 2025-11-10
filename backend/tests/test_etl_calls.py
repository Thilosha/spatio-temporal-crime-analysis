import io
import pandas as pd
from routers.ingest import parse_payload_to_df

def test_parse_payload_csv():
    csv = """timestamp,lon,lat,call_type,source
2025-01-01T00:00:00Z,-71.06,42.36,helpline,988
2025-01-01T01:00:00Z,-71.05,42.37,911,911
"""
    df = parse_payload_to_df(file_storage=io.BytesIO(csv.encode("utf-8")))
    assert len
