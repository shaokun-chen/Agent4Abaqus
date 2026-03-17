#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pytest 配置文件 - openai mock
"""

import sys
from unittest.mock import MagicMock

openai_mock = MagicMock()
sys.modules['openai'] = openai_mock
sys.modules['openai.lib'] = MagicMock()
sys.modules['openai.lib._streaming'] = MagicMock()
sys.modules['openai.lib._sync'] = MagicMock()
sys.modules['openai.lib._sync._httpx'] = MagicMock()
