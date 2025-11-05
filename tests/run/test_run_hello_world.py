from unittest.mock import patch

from miniitagent.models.test_models import DeterministicModel
from miniitagent.run.hello_world import main
from tests.run.test_github_issue import assert_observations_match


def test_run_hello_world_end_to_end(local_test_data):
    """使用真实环境但确定性模型，测试从命令行到最终结果的完整流程"""

    model_responses = local_test_data["model_responses"]
    expected_observations = local_test_data["expected_observations"]

    with (
        patch("minisweagent.run.hello_world.LitellmModel") as mock_model_class,
        patch("os.environ", {"MITA_MODEL_NAME": "tardis"}),
    ):
        mock_model_class.return_value = DeterministicModel(outputs=model_responses)
        agent = main(task="Blah blah blah")

    assert agent is not None
    messages = agent.messages

    # 验证消息数量是否正确
    # 应包含：系统消息 + 用户初始消息 + (助手消息 + 用户反馈消息) * 步数
    expected_total_messages = 2 + (len(model_responses) * 2)
    assert len(messages) == expected_total_messages, f"期望 {expected_total_messages} 条消息，实际得到 {len(messages)} 条"

    assert_observations_match(expected_observations, messages)

    assert agent.model.n_calls == len(model_responses), (
        f"期望执行 {len(model_responses)} 步，实际调用 {agent.model.n_calls} 次"
    )