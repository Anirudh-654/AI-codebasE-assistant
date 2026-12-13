
from app.ingestion.import_extractor import extract_javascript_imports

source_code = """
import React from "react";
import { useState as useMyState, useEffect } from "react";
import axios from "axios";
import * as Utils from "./utils";
import "./styles.css";
"""

imports = extract_javascript_imports(
    source_code,
    file_path="App.jsx"
)

print("Total imports:", len(imports))

for item in imports:
    print(item)
