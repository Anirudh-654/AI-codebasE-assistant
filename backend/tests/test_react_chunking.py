
from app.ingestion.chunking import chunk_documents

documents = [
    {
        "file_path": "Greeting.jsx",
        "content": """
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
    }
]

chunks = chunk_documents(documents)

print("Total chunks:", len(chunks))

for chunk in chunks:

    print("\n------------------------")

    print("ID:", chunk["chunk_id"])
    print("File:", chunk["file_path"])
    print("Language:", chunk["language"])
    print("Type:", chunk["type"])
    print("Name:", chunk["name"])
    print("Lines:", chunk["start_line"], "-", chunk["end_line"])

    print("\nExtracted code:")
    print(chunk["code"])
