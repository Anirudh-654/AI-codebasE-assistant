
from app.ingestion.import_extractor import extract_python_imports

source_code = """
import os
import pandas as pd
from pathlib import Path
from app.ingestion.chunking import chunk_documents
from collections import defaultdict as dd
"""

imports = extract_python_imports(
    source_code,
    file_path="app.py"
)

print("Total imports:", len(imports))

for item in imports:
    print(item)
