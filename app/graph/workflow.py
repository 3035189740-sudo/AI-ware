from app.agents.coordinator import agent_coordinator


def run_workflow(message: str) -> dict:
    """Run the documented workflow through the local coordinator.

    The function is intentionally tiny: when LangGraph is introduced, this
    remains the import point used by API handlers.
    """

    return agent_coordinator.route(message)
