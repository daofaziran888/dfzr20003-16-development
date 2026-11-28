"""代授权限登记领域服务：传承人登记“谁可以代我上哪门课”。

登记本身走通用资源接口；凭证签发、接课、改派等领域流转在
app.services.pipeline 的课程代授流水线中实现，路由层不做业务判断。
凭证只对登记的技艺门类、班次名称与授课时段有效。
"""
from __future__ import annotations

from typing import Any

from app.services.base import BaseModuleService


class SubstituteAuthorizationService(BaseModuleService):
    MODULE = "substitute_authorization"
    ENTITY = "代授权限"
    OPERATION_TERM = "确认代授"
    LIST_FIELDS = ["授权编号", "授权人", "代课人", "技艺门类", "班次名称", "授课时段", "负责人", "备注说明"]
    REQUIRED_FIELDS = ["授权编号", "授权人", "代课人", "技艺门类", "班次名称", "授课时段"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"确认代授": "已确认", "提交确认": "待确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = []

    def create_entry(self, values: dict[str, Any]) -> tuple[dict[str, Any] | None, list[str]]:
        entry, missing = super().create_entry(values)
        if entry is None:
            return entry, missing
        # 通用登记入口也要初始化代授凭证领域字段，后续流水线才能直接流转。
        entry.update({
            "课程名称": values.get("课程名称", ""),
            "培训方案ID": values.get("培训方案ID"),
            "凭证状态": "未签发",
            "签到权限": False,
            "凭证编号": None,
            "授课记录ID": None,
            "接课状态": None,
            "事件记录": [],
        })
        return entry, []
