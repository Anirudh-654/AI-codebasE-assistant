
from app.ingestion.code_parser import parse_code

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

tree = parse_code(code, language="tsx")

print(tree.root_node)
