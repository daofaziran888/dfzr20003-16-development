"""代课授课记录领域服务：记录每个实操场次的实际授课者、授权人与签到情况。

回查记录时同时保留实际授课者与授权人（委托归属）；已签到场次的实际
授课者冻结，后续改派或授课人更正都不能覆盖。
"""
from __future__ import annotations

from typing import Any

from app.services.base import BaseModuleService


class SubstituteTeachingSessionService(BaseModuleService):
    MODULE = "substitute_teaching_session"
    ENTITY = "代课授课记录"
    OPERATION_TERM = "确认记录"
    LIST_FIELDS = ["记录编号", "课程名称", "班次名称", "授课时段", "技艺门类", "实际授课者", "授权人", "期次"]
    REQUIRED_FIELDS = ["记录编号", "课程名称", "班次名称", "授课时段", "技艺门类", "实际授课者", "授权人"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"确认记录": "已确认", "提交确认": "待确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = []

    def create_entry(self, values: dict[str, Any]) -> tuple[dict[str, Any] | None, list[str]]:
        entry, missing = super().create_entry(values)
        if entry is None:
            return entry, missing
        entry.update({
            "签到状态": "未签到",
            "签到时间": None,
            "凭证ID": None,
            "凭证编号": None,
            "更正记录": [],
            "冻结": False,
        })
        return entry, []
