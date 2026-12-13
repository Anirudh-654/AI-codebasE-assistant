from app.rag.prompt import build_messages


def test_flow_question_requests_numbered_end_to_end_trace() -> None:
    messages = build_messages(
        "Explain Google auth in the project",
        [
            {
                "file_path": "backend/SecurityConfig.java",
                "start_line": 1,
                "end_line": 20,
                "name": "SecurityConfig",
                "code": "oauth2Login(...)",
            }
        ],
    )

    system_prompt = messages[0]["content"]

    assert "numbered end-to-end trace" in system_prompt
    assert "entry point" in system_prompt
    assert "not shown rather than guessing" in system_prompt


def test_overview_question_does_not_add_flow_instruction() -> None:
    messages = build_messages(
        "What is the authentication package?",
        [],
    )

    assert "numbered end-to-end trace" not in messages[0]["content"]
