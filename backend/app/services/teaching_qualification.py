"""教学资格领域服务：登记代课人在某技艺门类取得的任教资格。

代授权限签发课程代授凭证前，必须核对代课人在约定门类持有有效教学资格。
"""
from __future__ import annotations

from app.services.base import BaseModuleService


class TeachingQualificationService(BaseModuleService):
    MODULE = "teaching_qualification"
    ENTITY = "教学资格"
    OPERATION_TERM = "认定资格"
    LIST_FIELDS = ["资格编号", "持有人", "技艺门类", "资格类型", "取得日期", "负责人", "生效版本", "备注说明"]
    REQUIRED_FIELDS = ["资格编号", "持有人", "技艺门类", "资格类型", "取得日期"]
    STATUS_ORDER = ["草稿", "待确认", "已确认", "已撤回"]
    ACTION_RULES = {"认定资格": "已确认", "提交确认": "待确认", "撤回记录": "已撤回"}
    NEGATIVE_ACTIONS = []
