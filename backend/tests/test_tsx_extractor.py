
from app.ingestion.code_parser import extract_tsx_code_units

code = """
interface Props {
    name: string;
    age: number;
}

const UserCard = ({ name, age }: Props) => {
    return (
        <div>
            <h2>{name}</h2>
            <p>{age}</p>
        </div>
    );
};

export default UserCard;
"""

chunks = extract_tsx_code_units(
    source_code=code,
    language="tsx",
    file_path="UserCard.tsx"
)

print("Total chunks:", len(chunks))

for chunk in chunks:

    print("\n------------------------")

    print("ID:", chunk["chunk_id"])
    print("Type:", chunk["type"])
    print("Name:", chunk["name"])
    print("File:", chunk["file_path"])
    print("Lines:", chunk["start_line"], "-", chunk["end_line"])

    print("\nCode:")
    print(chunk["code"])
