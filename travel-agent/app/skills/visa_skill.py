from __future__ import annotations

from app.state import TravelAgentState


class VisaPreparationSkill:
    name = "visa_preparation_skill"
    description = "预留签证准备能力，MVP 中返回伪实现提示。"

    def apply(self, state: TravelAgentState) -> TravelAgentState:
        state.selected_skill = self.name
        state.skill_context["visa_stub"] = {
            "status": "placeholder",
            "message": "MVP 仅预留签证资料收集与清单生成接口，后续可接入签证国家规则库。",
        }
        state.add_log("[Skill] Activated visa preparation placeholder skill")
        return state
