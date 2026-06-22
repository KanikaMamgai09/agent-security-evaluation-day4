import importlib
import os
import sys

import pytest

from google.adk.evaluation.agent_evaluator import AgentEvaluator


@pytest.mark.asyncio
async def test_with_single_test_file():
    """Evaluate the agent against the custom test suite using ADK AgentEvaluator."""
    module_name = "customer_service_agent.agent"

    try:
        agent_module = importlib.import_module(module_name)
    except ImportError:
        sys.path.append(os.getcwd())
        agent_module = importlib.import_module(module_name)

    if hasattr(agent_module, "reset_mock_data"):
        agent_module.reset_mock_data()

    eval_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eval.test.json")

    await AgentEvaluator.evaluate(
        agent_module=module_name,
        eval_dataset_file_path_or_dir=eval_file,
        num_runs=1,
    )
