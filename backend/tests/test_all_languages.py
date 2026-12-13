
from app.ingestion.chunking import chunk_documents

documents = [
    {
        "file_path": "calculator.py",
        "content": """
def add(a, b):
    return a + b
"""
    },
    {
        "file_path": "calculator.js",
        "content": """
const multiply = (a, b) => a * b;
"""
    },
    {
        "file_path": "User.ts",
        "content": """
interface User {
    name: string;
    age: number;
}

function getUser(): User {
    return { name: "Anirudh", age: 24 };
}
"""
    },
    {
        "file_path": "UserCard.tsx",
        "content": """
interface Props {
    name: string;
}

const UserCard = ({ name }: Props) => {
    return <h1>Hello {name}</h1>;
};
"""
    },
    {
        "file_path": "README.md",
        "content": "# My Project"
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
    print("Parent:", chunk["parent_id"])
    print("Lines:", chunk["start_line"], "-", chunk["end_line"])
    print("Code:")
    print(chunk["code"])
