
from app.ingestion.code_parser import parse_code

code = """
import React from "react";

const Greeting = ({ name }) => {
    return (
        <div className="greeting">
            Hello {name}
        </div>
    );
};

export default Greeting;
"""

tree = parse_code(code, language="javascript")

print(tree.root_node)

