# myLibs/common.py
"""
Общие импорты для всех модулей библиотеки
@insLogger декоратор для логирования всех функций.
Вставил, проверил работу. Можно использовать для отладки далее.
"""

import os
import sys
import logging
import datetime
import random
import codecs
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
import json
import jsonschema
from jsonschema import validate, ValidationError, SchemaError
import chardet
import requests

import zipfile
import subprocess
from typing import Optional
import inspect
from dataclasses import dataclass, asdict


# Экспортируем всё
__all__ = [
    'os', 'sys', 'logging', 'datetime', 'random', 'codecs', 'Path',
    'Dict', 'List', 'Any', 'Optional', 'Union', 'json', 'jsonschema',
    'validate', 'ValidationError', 'SchemaError', 'chardet', 'requests',
    'zipfile', 'subprocess', 'Optional', 'inspect', 'dataclass', 'asdict'
]

DEBUG = False
VERSION = '1.0.0'
