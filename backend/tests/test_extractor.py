from app.ingestion.code_parser import extract_functions

code = """
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
"""

functions = extract_functions(code)

print("Total functions:", len(functions))

for index, function in enumerate(functions, start=1):

    print(f"\nChunk {index}")
    print("Type:", function["type"])
    print("Start:", function["start_byte"])
    print("End:", function["end_byte"])
    print("Code:")
    print(function["code"])