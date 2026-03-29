# Execution-layer boundary for draft generation and formatting.
# CEREBRO calls this adapter; the content tool lives behind it.
# Do not put business logic here.


def generate_draft(payload: dict) -> dict:
    raise NotImplementedError("Content tool adapter not implemented yet.")
