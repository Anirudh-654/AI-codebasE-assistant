
from app.ingestion.import_extractor import (
    extract_python_imports,
    extract_javascript_imports
)

python_code = """
import os
import pandas as pd
from pathlib import Path
"""

javascript_code = """
import React from "react";
import { useState } from "react";
import "./styles.css";
"""

python_imports = extract_python_imports(
    python_code,
    file_path="app.py"
)

javascript_imports = extract_javascript_imports(
    javascript_code,
    language="javascript",
    file_path="App.jsx"
)

all_imports = python_imports + javascript_imports

print("Total imports:", len(all_imports))

for item in all_imports:
    print(item)
