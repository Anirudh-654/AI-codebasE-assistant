
from app.ingestion.import_extractor import extract_javascript_imports

source_code = """
import type { User } from "./types";
import { useState } from "react";
import type React from "react";
import * as API from "./api";
"""

imports = extract_javascript_imports(
    source_code,
    language="typescript",
    file_path="App.ts"
)

for item in imports:
    print(item)
