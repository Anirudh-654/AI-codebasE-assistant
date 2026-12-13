
def build_parent_lookup(chunks: list[dict]) -> dict[str, dict]:
    """
    Build a lookup that maps each child chunk ID
    to its parent chunk.
    """

    # Step 1: Create a lookup of all chunks by ID.
    chunks_by_id = {
        chunk["chunk_id"]: chunk
        for chunk in chunks
    }

    # Step 2: Map child chunks to their parent chunks.
    parent_lookup = {}

    for chunk in chunks:

        parent_id = chunk.get("parent_id")

        if parent_id and parent_id in chunks_by_id:

            parent_lookup[chunk["chunk_id"]] = (
                chunks_by_id[parent_id]
            )

    return parent_lookup


def expand_with_parent_context(
    retrieved_chunks: list[dict],
    parent_lookup: dict[str, dict]
) -> list[dict]:
    """
    Add parent chunks to retrieved child chunks.
    Avoid duplicate chunks.
    """

    expanded_chunks = []
    added_chunk_ids = set()

    for chunk in retrieved_chunks:

        chunk_id = chunk["chunk_id"]

        # Add the retrieved chunk.
        if chunk_id not in added_chunk_ids:
            expanded_chunks.append(chunk)
            added_chunk_ids.add(chunk_id)

        # Find and add its parent.
        parent = parent_lookup.get(chunk_id)

        if parent:
            parent_id = parent["chunk_id"]

            if parent_id not in added_chunk_ids:
                expanded_chunks.append(parent)
                added_chunk_ids.add(parent_id)

    return expanded_chunks
