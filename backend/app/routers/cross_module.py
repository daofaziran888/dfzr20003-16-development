"""跨模块业务路由：传承链追溯、批量关联、引用设置。"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services import pipeline

router = APIRouter(prefix="/api/cross", tags=["跨模块业务"])


class SetRefPayload(BaseModel):
    module: str
    entry_id: int
    artisan_id: int | None = None
    craft_category_id: int | None = None
    skill_card_id: int | None = None
    creation_work_id: int | None = None
    creation_work_ids: list[int] | None = None
    artisan_ids: list[int] | None = None
    workshop_id: int | None = None

    class Config:
        extra = "allow"


class ReassignPayload(BaseModel):
    authorization_id: int
    new_substitute: str
    reason: str = "培训管理员改派"


class CorrectInstructorPayload(BaseModel):
    session_id: int
    corrected_instructor: str
    note: str = ""


class BindCredentialPayload(BaseModel):
    training_plan_id: int
    authorization_id: int


# ── 批量引导 ──

@router.post("/bootstrap")
def bootstrap_cross_references() -> dict[str, Any]:
    """为现有种子数据批量建立跨模块引用关系。"""
    return pipeline.bootstrap_cross_references()


# ── 单独设置引用 ──

@router.post("/artisan/category")
def set_artisan_category(artisan_id: int, craft_category_id: int) -> dict[str, Any]:
    """传承人关联技艺分类。"""
    result = pipeline.set_artisan_craft_category(artisan_id, craft_category_id)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/apprentice/artisan")
def set_apprentice_artisan(apprentice_id: int, artisan_id: int) -> dict[str, Any]:
    """学徒关联传承人。"""
    result = pipeline.set_apprentice_artisan(apprentice_id, artisan_id)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/skill_card/category")
def set_skill_card_category(skill_card_id: int, craft_category_id: int) -> dict[str, Any]:
    """技艺图谱关联技艺分类。"""
    result = pipeline.set_skill_card_category(skill_card_id, craft_category_id)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/raw_material/skill")
def set_raw_material_skill(raw_material_id: int, skill_card_id: int) -> dict[str, Any]:
    """原材料关联技艺图谱。"""
    result = pipeline.set_raw_material_skill(raw_material_id, skill_card_id)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/tooling/skill")
def set_tooling_skill(tooling_id: int, skill_card_id: int) -> dict[str, Any]:
    """工具器械关联技艺图谱。"""
    result = pipeline.set_tooling_skill(tooling_id, skill_card_id)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/creation_work/relations")
def set_creation_work_relations(creation_work_id: int, skill_card_id: int, artisan_id: int) -> dict[str, Any]:
    """作品创作关联技艺图谱和传承人。"""
    result = pipeline.set_creation_work_relations(creation_work_id, skill_card_id, artisan_id)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/authentication/work")
def set_authentication_work(authentication_id: int, creation_work_id: int) -> dict[str, Any]:
    """作品认证关联作品。"""
    result = pipeline.set_authentication_work(authentication_id, creation_work_id)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/exhibition/relations")
def set_exhibition_relations(
    exhibition_id: int,
    creation_work_ids: str = "",
    artisan_ids: str = "",
) -> dict[str, Any]:
    """展览策划关联作品和传承人。参数用逗号分隔。"""
    cw_ids = [int(x.strip()) for x in creation_work_ids.split(",") if x.strip()]
    a_ids = [int(x.strip()) for x in artisan_ids.split(",") if x.strip()]
    result = pipeline.set_exhibition_relations(exhibition_id, cw_ids, a_ids)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/training_plan/relations")
def set_training_plan_relations(training_plan_id: int, workshop_id: int, artisan_id: int) -> dict[str, Any]:
    """培训方案关联传习所和传承人。"""
    result = pipeline.set_training_plan_relations(training_plan_id, workshop_id, artisan_id)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/field_survey/category")
def set_field_survey_category(field_survey_id: int, craft_category_id: int) -> dict[str, Any]:
    """田野调查关联技艺分类。"""
    result = pipeline.set_field_survey_category(field_survey_id, craft_category_id)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/digitization/skill")
def set_digitization_skill(digitization_id: int, skill_card_id: int) -> dict[str, Any]:
    """数字化采集关联技艺图谱。"""
    result = pipeline.set_digitization_skill(digitization_id, skill_card_id)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/ip_right/relations")
def set_ip_right_relations(ip_right_id: int, creation_work_id: int | None = None, skill_card_id: int | None = None) -> dict[str, Any]:
    """知识产权关联作品或技艺。"""
    result = pipeline.set_ip_right_relations(ip_right_id, creation_work_id, skill_card_id)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/evaluation/relations")
def set_evaluation_relations(evaluation_id: int, artisan_id: int | None = None, craft_category_id: int | None = None) -> dict[str, Any]:
    """传承评估关联传承人或技艺分类。"""
    result = pipeline.set_evaluation_relations(evaluation_id, artisan_id, craft_category_id)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/emer_rescue/category")
def set_emer_rescue_category(emer_rescue_id: int, craft_category_id: int) -> dict[str, Any]:
    """濒危抢救关联技艺分类。"""
    result = pipeline.set_emer_rescue_category(emer_rescue_id, craft_category_id)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


# ── 课程代授流水线 ──

def _raise_if_failed(result: dict[str, Any]) -> dict[str, Any]:
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/substitute/credential/issue")
def issue_substitute_credential(authorization_id: int) -> dict[str, Any]:
    """凭代授权限登记签发课程代授凭证，发出代课通知与签到许可。"""
    return _raise_if_failed(pipeline.issue_substitute_credential(authorization_id))


@router.post("/substitute/request/submit")
def submit_substitute_request(authorization_id: int) -> dict[str, Any]:
    """代课人提交接课请求（待确认，不改变签到权限）。"""
    return _raise_if_failed(pipeline.submit_substitute_request(authorization_id))


@router.post("/substitute/request/confirm")
def confirm_substitute_request(authorization_id: int) -> dict[str, Any]:
    """确认接课请求；无可用签到权限者确认会被驳回。"""
    return _raise_if_failed(pipeline.confirm_substitute_request(authorization_id))


@router.post("/substitute/reassign")
def reassign_substitute(payload: ReassignPayload) -> dict[str, Any]:
    """培训管理员改派代课人：停用原凭证并为新代课人签发新凭证。"""
    return _raise_if_failed(
        pipeline.reassign_substitute(payload.authorization_id, payload.new_substitute, payload.reason)
    )


@router.post("/substitute/session/correct-instructor")
def correct_session_instructor(payload: CorrectInstructorPayload) -> dict[str, Any]:
    """登记授课人更正；已签到场次的实际授课者冻结，更正不生效。"""
    return _raise_if_failed(
        pipeline.correct_session_instructor(payload.session_id, payload.corrected_instructor, payload.note)
    )


@router.post("/substitute/session/signin")
def signin_substitute_session(authorization_id: int) -> dict[str, Any]:
    """代课人凭有效凭证完成签到，并冻结场次实际授课者。"""
    return _raise_if_failed(pipeline.signin_substitute_session(authorization_id))


@router.post("/substitute/credential/bind-plan")
def bind_substitute_credential(payload: BindCredentialPayload) -> dict[str, Any]:
    """培训方案绑定课程代授凭证。"""
    return _raise_if_failed(
        pipeline.bind_substitute_credential(payload.training_plan_id, payload.authorization_id)
    )


@router.get("/substitute/signin-permission")
def check_signin_permission(craft_category: str, session_name: str, time_slot: str) -> dict[str, Any]:
    """核对某实操场次当前谁拥有可用的签到权限。"""
    return pipeline.check_signin_permission(craft_category, session_name, time_slot)


@router.get("/substitute/previous-period-teaching")
def previous_period_teaching(artisan_name: str) -> dict[str, Any]:
    """回查代课人上一期的实际授课记录与委托归属（授权人）。"""
    return pipeline.previous_period_teaching(artisan_name)


# ── 跨模块读操作 ──

@router.get("/heritage-chain")
def get_heritage_chain(skill_card_id: int | None = None, artisan_id: int | None = None) -> dict[str, Any]:
    """技艺传承链追溯。"""
    result = pipeline.heritage_chain(skill_card_id=skill_card_id, artisan_id=artisan_id)
    if not result.get("ok", True):
        raise HTTPException(status_code=400, detail=result.get("message", "查询失败"))
    return result


@router.get("/overview-refs")
def get_overview_with_refs() -> dict[str, Any]:
    """返回带跨模块引用信息的总览。"""
    return pipeline.module_overview_with_refs()