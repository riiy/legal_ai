import sys
from unittest.mock import patch

import pytest


@pytest.mark.skip(reason="Pending implementation")
def test_arg_parsing_requires_file():
    with patch.object(sys, "argv", ["import_cases.py"]):
        with pytest.raises(SystemExit):
            pass  # get_parser().parse_args()
