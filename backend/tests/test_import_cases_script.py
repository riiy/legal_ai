import json
import os
import sys
import tempfile
from unittest.mock import AsyncMock, patch

import pytest

# Add parent to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from import_cases import get_parser, run_import


def test_arg_parsing_requires_file():
    with patch.object(sys, "argv", ["import_cases.py"]):
        with pytest.raises(SystemExit):
            get_parser().parse_args()


@pytest.mark.asyncio
async def test_run_import_calls_service_sequentially():
    test_cases = [{"title": "Case A"}, {"title": "Case B"}]

    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
        json.dump(test_cases, f)
        temp_file_path = f.name

    try:
        # We will mock the service and the SessionLocal
        with patch("import_cases.case_search_service.import_case", new_callable=AsyncMock) as mock_import:
            with patch("import_cases.SessionLocal") as mock_session_maker:
                mock_session = mock_session_maker.return_value.__aenter__.return_value

                # Await the function we will build
                await run_import(temp_file_path, False)

                assert mock_import.call_count == 2

                # Check args of the first call
                mock_import.assert_any_call(db=mock_session, case_data={"title": "Case A"}, generate_embedding=True)
    finally:
        os.unlink(temp_file_path)
