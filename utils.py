import os
from typing import Tuple


def ensure_dirs(base: str) -> None:
    for sub in ['dataset', 'dataset/reference', 'dataset/test', 'results', 'screenshots', 'docs']:
        path = os.path.join(base, sub)
        os.makedirs(path, exist_ok=True)
