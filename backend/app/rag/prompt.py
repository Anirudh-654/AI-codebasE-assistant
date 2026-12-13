def build_messages(question: str, chunks: list[dict], max_context_chars: int = 24_000) -> list[dict]:
    """Build a citation-oriented prompt from retrieved repository chunks."""

    sections = []
    remaining = max_context_chars
    for index, chunk in enumerate(chunks, start=1):
        header = "[Source {index}: {path}:{start}-{end} | {name}]\n".format(
            index=index, path=chunk["file_path"], start=chunk["start_line"],
            end=chunk["end_line"], name=chunk.get("name") or "file",
        )
        if remaining <= len(header):
            break
        code = chunk["code"][: remaining - len(header)]
        sections.append(header + code)
        remaining -= len(header) + len(code) + 2
    context = "\n\n".join(sections)

    system = (
        "You are an expert software engineer answering questions about one indexed "
        "repository. Use only the supplied source context. If the context is insufficient, "
        "say so plainly. Do not invent files, functions, APIs, or behavior. Explain the "
        "answer concisely and cite sources inline as [path:start-end]."
    )
    flow_keywords = ("how", "flow", "works", "explain", "walkthrough", "step")
    if any(keyword in question.lower() for keyword in flow_keywords):
        system += (
            " For flow or 'how it works' questions, give a numbered end-to-end trace "
            "from the user's action to the final result. Name the entry point, request "
            "or redirect, backend processing, persisted/session state, authorization "
            "decision, and final UI or API outcome when those details are in the source "
            "context. Do not replace the trace with a generic component summary. If a "
            "required step is not supported by the supplied context, say that it is not "
            "shown rather than guessing."
        )
    user = f"Question:\n{question}\n\nRepository context:\n{context}"
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]
