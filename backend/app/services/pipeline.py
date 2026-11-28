"""跨模块业务流水线：技艺传承链追溯、作品认证链、模块关联查询和写入。
所有操作基于内存 store，无外部依赖。
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from app.store import store


# ── 单模块引用字段读取 ──────────────────────────────────────────

def _ref_field(module: str, entry_id: int, field: str) -> Any | None:
    """读取某个模块中某条记录的指定字段值（用于跨模块引用查找）。"""
    entry = store.find(module, entry_id)
    if entry is None:
        return None
    return entry.get(field)


def _find_by_field(module: str, field: str, value: Any) -> dict[str, Any] | None:
    """在某个模块中按字段值查找第一条匹配记录。"""
    for row in store.rows(module):
        if str(row.get(field, "")) == str(value):
            return row
    return None


def _all_by_field(module: str, field: str, value: Any) -> list[dict[str, Any]]:
    """在某个模块中按字段值查找所有匹配记录。"""
    return [row for row in store.rows(module) if str(row.get(field, "")) == str(value)]


# ── 跨模块引用字段写入 ──────────────────────────────────────────

def _set_ref(module: str, entry_id: int, field: str, value: Any) -> bool:
    """为某个模块的某条记录设置引用字段。"""
    entry = store.find(module, entry_id)
    if entry is None:
        return False
    entry[field] = value
    return True


# ── 跨模块业务操作 ───────────────────────────────────────────────

def set_artisan_craft_category(artisan_id: int, craft_category_id: int) -> dict[str, Any]:
    """传承人关联技艺分类：每位传承人属于特定技艺门类。"""
    artisan = store.find("artisan", artisan_id)
    if artisan is None:
        return {"ok": False, "message": f"传承人 {artisan_id} 不存在"}
    category = store.find("craft_category", craft_category_id)
    if category is None:
        return {"ok": False, "message": f"技艺分类 {craft_category_id} 不存在"}
    artisan["所属门类"] = category.get("门类名称", "")
    artisan["门类ID"] = craft_category_id
    return {"ok": True, "message": f"传承人 {artisan.get('姓名')} 已关联技艺门类 {category.get('门类名称')}", "entry": artisan}


def set_apprentice_artisan(apprentice_id: int, artisan_id: int) -> dict[str, Any]:
    """学徒关联传承人：学徒拜在某传承人门下。"""
    apprentice = store.find("apprentice", apprentice_id)
    if apprentice is None:
        return {"ok": False, "message": f"学徒 {apprentice_id} 不存在"}
    artisan = store.find("artisan", artisan_id)
    if artisan is None:
        return {"ok": False, "message": f"传承人 {artisan_id} 不存在"}
    apprentice["师傅ID"] = artisan_id
    apprentice["师傅姓名"] = artisan.get("姓名", "")
    return {"ok": True, "message": f"学徒 {apprentice.get('学徒姓名')} 已拜师 {artisan.get('姓名')}", "entry": apprentice}


def set_skill_card_category(skill_card_id: int, craft_category_id: int) -> dict[str, Any]:
    """技艺图谱引用技艺分类：每个技艺卡片归入特定门类。"""
    card = store.find("skill_card", skill_card_id)
    if card is None:
        return {"ok": False, "message": f"技艺卡片 {skill_card_id} 不存在"}
    category = store.find("craft_category", craft_category_id)
    if category is None:
        return {"ok": False, "message": f"技艺分类 {craft_category_id} 不存在"}
    card["所属门类"] = category.get("门类名称", "")
    card["门类ID"] = craft_category_id
    return {"ok": True, "message": f"技艺 {card.get('技艺名称')} 已归入门类 {category.get('门类名称')}", "entry": card}


def set_raw_material_skill(raw_material_id: int, skill_card_id: int) -> dict[str, Any]:
    """原材料关联技艺图谱：原料服务于特定技艺。"""
    material = store.find("raw_material", raw_material_id)
    if material is None:
        return {"ok": False, "message": f"原料 {raw_material_id} 不存在"}
    card = store.find("skill_card", skill_card_id)
    if card is None:
        return {"ok": False, "message": f"技艺卡片 {skill_card_id} 不存在"}
    material["服务技艺ID"] = skill_card_id
    material["服务技艺名称"] = card.get("技艺名称", "")
    return {"ok": True, "message": f"原料 {material.get('原料名称')} 已关联技艺 {card.get('技艺名称')}", "entry": material}


def set_tooling_skill(tooling_id: int, skill_card_id: int) -> dict[str, Any]:
    """工具器械关联技艺图谱。"""
    tool = store.find("tooling", tooling_id)
    if tool is None:
        return {"ok": False, "message": f"工具 {tooling_id} 不存在"}
    card = store.find("skill_card", skill_card_id)
    if card is None:
        return {"ok": False, "message": f"技艺卡片 {skill_card_id} 不存在"}
    tool["关联技艺ID"] = skill_card_id
    tool["关联技艺名称"] = card.get("技艺名称", "")
    return {"ok": True, "message": f"工具 {tool.get('工具名称')} 已关联技艺 {card.get('技艺名称')}", "entry": tool}


def set_creation_work_relations(creation_work_id: int, skill_card_id: int, artisan_id: int) -> dict[str, Any]:
    """作品创作关联技艺图谱和传承人：谁用什么技艺创作了什么。"""
    work = store.find("creation_work", creation_work_id)
    if work is None:
        return {"ok": False, "message": f"作品 {creation_work_id} 不存在"}
    card = store.find("skill_card", skill_card_id)
    if card is None:
        return {"ok": False, "message": f"技艺卡片 {skill_card_id} 不存在"}
    artisan = store.find("artisan", artisan_id)
    if artisan is None:
        return {"ok": False, "message": f"传承人 {artisan_id} 不存在"}
    work["技艺ID"] = skill_card_id
    work["技艺名称"] = card.get("技艺名称", "")
    work["创作者ID"] = artisan_id
    work["创作者姓名"] = artisan.get("姓名", "")
    return {"ok": True, "message": f"作品 {work.get('作品名称')} 已关联技艺 {card.get('技艺名称')} 与传承人 {artisan.get('姓名')}", "entry": work}


def set_authentication_work(authentication_id: int, creation_work_id: int) -> dict[str, Any]:
    """作品认证关联作品：认证针对特定作品。"""
    auth = store.find("authentication", authentication_id)
    if auth is None:
        return {"ok": False, "message": f"认证 {authentication_id} 不存在"}
    work = store.find("creation_work", creation_work_id)
    if work is None:
        return {"ok": False, "message": f"作品 {creation_work_id} 不存在"}
    auth["作品ID"] = creation_work_id
    auth["作品名称"] = work.get("作品名称", "")
    return {"ok": True, "message": f"认证 {auth.get('认证类型')} 已关联作品 {work.get('作品名称')}", "entry": auth}


def set_exhibition_relations(exhibition_id: int, creation_work_ids: list[int], artisan_ids: list[int]) -> dict[str, Any]:
    """展览策划关联作品和传承人。"""
    exh = store.find("exhibition", exhibition_id)
    if exh is None:
        return {"ok": False, "message": f"展览 {exhibition_id} 不存在"}
    exh["展品ID列表"] = creation_work_ids
    exh["传承人ID列表"] = artisan_ids
    works = [store.find("creation_work", wid) for wid in creation_work_ids]
    artisans = [store.find("artisan", aid) for aid in artisan_ids]
    exh["展品名称"] = [w.get("作品名称") if w else "?" for w in works]
    exh["参展传承人"] = [a.get("姓名") if a else "?" for a in artisans]
    return {"ok": True, "message": f"展览 {exh.get('展览主题')} 已关联 {len(creation_work_ids)} 件作品与 {len(artisan_ids)} 位传承人", "entry": exh}


def set_training_plan_relations(training_plan_id: int, workshop_id: int, artisan_id: int) -> dict[str, Any]:
    """培训方案关联传习所和传承人。"""
    plan = store.find("training_plan", training_plan_id)
    if plan is None:
        return {"ok": False, "message": f"培训方案 {training_plan_id} 不存在"}
    ws = store.find("workshop", workshop_id)
    if ws is None:
        return {"ok": False, "message": f"传习所 {workshop_id} 不存在"}
    artisan = store.find("artisan", artisan_id)
    if artisan is None:
        return {"ok": False, "message": f"传承人 {artisan_id} 不存在"}
    plan["传习所ID"] = workshop_id
    plan["传习所名称"] = ws.get("场所名称", "")
    plan["师傅ID"] = artisan_id
    plan["师傅姓名"] = artisan.get("姓名", "")
    return {"ok": True, "message": f"培训方案 {plan.get('课程名称')} 已关联传习所与传承人", "entry": plan}


def set_field_survey_category(field_survey_id: int, craft_category_id: int) -> dict[str, Any]:
    """田野调查关联技艺分类。"""
    survey = store.find("field_survey", field_survey_id)
    if survey is None:
        return {"ok": False, "message": f"田野调查 {field_survey_id} 不存在"}
    category = store.find("craft_category", craft_category_id)
    if category is None:
        return {"ok": False, "message": f"技艺分类 {craft_category_id} 不存在"}
    survey["技艺门类ID"] = craft_category_id
    survey["技艺门类名称"] = category.get("门类名称", "")
    return {"ok": True, "message": f"田野调查 {survey.get('调查地点')} 已关联门类 {category.get('门类名称')}", "entry": survey}


def set_digitization_skill(digitization_id: int, skill_card_id: int) -> dict[str, Any]:
    """数字化采集关联技艺图谱。"""
    digi = store.find("digitization", digitization_id)
    if digi is None:
        return {"ok": False, "message": f"数字化采集 {digitization_id} 不存在"}
    card = store.find("skill_card", skill_card_id)
    if card is None:
        return {"ok": False, "message": f"技艺卡片 {skill_card_id} 不存在"}
    digi["技艺ID"] = skill_card_id
    digi["技艺名称"] = card.get("技艺名称", "")
    return {"ok": True, "message": f"数字化采集 {digi.get('资源类型')} 已关联技艺 {card.get('技艺名称')}", "entry": digi}


def set_ip_right_relations(ip_right_id: int, creation_work_id: int | None = None, skill_card_id: int | None = None) -> dict[str, Any]:
    """知识产权关联作品或技艺。"""
    ipr = store.find("ip_right", ip_right_id)
    if ipr is None:
        return {"ok": False, "message": f"知识产权 {ip_right_id} 不存在"}
    if creation_work_id:
        work = store.find("creation_work", creation_work_id)
        if work is None:
            return {"ok": False, "message": f"作品 {creation_work_id} 不存在"}
        ipr["作品ID"] = creation_work_id
        ipr["作品名称"] = work.get("作品名称", "")
    if skill_card_id:
        card = store.find("skill_card", skill_card_id)
        if card is None:
            return {"ok": False, "message": f"技艺卡片 {skill_card_id} 不存在"}
        ipr["技艺ID"] = skill_card_id
        ipr["技艺名称"] = card.get("技艺名称", "")
    return {"ok": True, "message": f"知识产权 {ipr.get('权利类型')} 已关联相应实体", "entry": ipr}


def set_evaluation_relations(evaluation_id: int, artisan_id: int | None = None, craft_category_id: int | None = None) -> dict[str, Any]:
    """传承评估关联传承人或技艺分类。"""
    ev = store.find("evaluation", evaluation_id)
    if ev is None:
        return {"ok": False, "message": f"评估 {evaluation_id} 不存在"}
    if artisan_id:
        artisan = store.find("artisan", artisan_id)
        if artisan is None:
            return {"ok": False, "message": f"传承人 {artisan_id} 不存在"}
        ev["传承人ID"] = artisan_id
        ev["传承人姓名"] = artisan.get("姓名", "")
    if craft_category_id:
        category = store.find("craft_category", craft_category_id)
        if category is None:
            return {"ok": False, "message": f"技艺分类 {craft_category_id} 不存在"}
        ev["门类ID"] = craft_category_id
        ev["门类名称"] = category.get("门类名称", "")
    return {"ok": True, "message": f"评估 {ev.get('评估对象')} 已关联相应实体", "entry": ev}


def set_emer_rescue_category(emer_rescue_id: int, craft_category_id: int) -> dict[str, Any]:
    """濒危抢救关联技艺分类。"""
    rescue = store.find("emer_rescue", emer_rescue_id)
    if rescue is None:
        return {"ok": False, "message": f"濒危抢救 {emer_rescue_id} 不存在"}
    category = store.find("craft_category", craft_category_id)
    if category is None:
        return {"ok": False, "message": f"技艺分类 {craft_category_id} 不存在"}
    rescue["门类ID"] = craft_category_id
    rescue["门类名称"] = category.get("门类名称", "")
    return {"ok": True, "message": f"濒危抢救 {rescue.get('濒危等级')} 已关联门类 {category.get('门类名称')}", "entry": rescue}


# ── 跨模块读操作：传承链追溯 ──────────────────────────────────────

def heritage_chain(skill_card_id: int | None = None, artisan_id: int | None = None) -> dict[str, Any]:
    """技艺传承链追溯：从技艺或传承人出发，追溯完整的传承链路。
    
    返回：技艺门类 → 传承人 → 学徒 → 作品 → 认证 的完整链条信息。
    """
    chain: dict[str, Any] = {"nodes": [], "edges": []}
    nodes = chain["nodes"]
    edges = chain["edges"]

    # 从 skill_card 出发
    if skill_card_id:
        card = store.find("skill_card", skill_card_id)
        if card is None:
            return {"ok": False, "message": f"技艺卡片 {skill_card_id} 不存在"}
        nodes.append({"type": "skill_card", "id": card["id"], "label": card.get("技艺名称", ""), "data": card})

        # 查找技艺门类
        category_id = card.get("门类ID")
        if category_id:
            category = store.find("craft_category", int(category_id))
            if category:
                nodes.append({"type": "craft_category", "id": category["id"], "label": category.get("门类名称", ""), "data": category})
                edges.append({"from": f"craft_category_{category['id']}", "to": f"skill_card_{card['id']}", "label": "归入门类"})

        # 查找关联的传承人（通过作品和原材料反向查）
        works = [row for row in store.rows("creation_work") if str(row.get("技艺ID", "")) == str(skill_card_id)]

    # 从 artisan 出发
    if artisan_id:
        artisan = store.find("artisan", artisan_id)
        if artisan is None:
            return {"ok": False, "message": f"传承人 {artisan_id} 不存在"}
        nodes.append({"type": "artisan", "id": artisan["id"], "label": artisan.get("姓名", ""), "data": artisan})

        # 查找门类
        category_id = artisan.get("门类ID")
        if category_id:
            category = store.find("craft_category", int(category_id))
            if category:
                existing = any(n.get("id") == category["id"] and n.get("type") == "craft_category" for n in nodes)
                if not existing:
                    nodes.append({"type": "craft_category", "id": category["id"], "label": category.get("门类名称", ""), "data": category})
                edges.append({"from": f"craft_category_{category['id']}", "to": f"artisan_{artisan['id']}", "label": "所属门类"})

        # 查找学徒
        apprentices = _all_by_field("apprentice", "师傅ID", artisan_id)
        for app in apprentices:
            nodes.append({"type": "apprentice", "id": app["id"], "label": app.get("学徒姓名", ""), "data": app})
            edges.append({"from": f"artisan_{artisan['id']}", "to": f"apprentice_{app['id']}", "label": "收徒"})

        # 查找作品
        works = _all_by_field("creation_work", "创作者ID", artisan_id)
        for w in works:
            existing_w = any(n.get("id") == w["id"] and n.get("type") == "creation_work" for n in nodes)
            if not existing_w:
                nodes.append({"type": "creation_work", "id": w["id"], "label": w.get("作品名称", ""), "data": w})
            edges.append({"from": f"artisan_{artisan['id']}", "to": f"creation_work_{w['id']}", "label": "创作"})

    return {"ok": True, "chain": chain}


def module_overview_with_refs() -> dict[str, Any]:
    """返回带跨模块引用信息的总览。"""
    overview = store.overview()
    cross_links = {
        "artisan_with_category": sum(1 for r in store.rows("artisan") if r.get("门类ID")),
        "apprentice_with_artisan": sum(1 for r in store.rows("apprentice") if r.get("师傅ID")),
        "skill_card_with_category": sum(1 for r in store.rows("skill_card") if r.get("门类ID")),
        "raw_material_with_skill": sum(1 for r in store.rows("raw_material") if r.get("服务技艺ID")),
        "tooling_with_skill": sum(1 for r in store.rows("tooling") if r.get("关联技艺ID")),
        "creation_work_with_relations": sum(1 for r in store.rows("creation_work") if r.get("技艺ID") and r.get("创作者ID")),
        "authentication_with_work": sum(1 for r in store.rows("authentication") if r.get("作品ID")),
    }
    overview["cross_links"] = cross_links
    return overview


# ── 批量关联预置数据（一次调用建立所有种子数据间的引用）─────────

def bootstrap_cross_references() -> dict[str, Any]:
    """为种子数据批量建立跨模块引用关系。"""
    results = []

    # artisan[1-3] → craft_category[1-3]
    for i in (1, 2, 3):
        r = set_artisan_craft_category(i, i)
        results.append(r)

    # apprentice[1-3] → artisan[1-3]
    for i in (1, 2, 3):
        r = set_apprentice_artisan(i, i)
        results.append(r)

    # skill_card[1-3] → craft_category[1-3]
    for i in (1, 2, 3):
        r = set_skill_card_category(i, i)
        results.append(r)

    # raw_material[1-3] → skill_card[1-3]
    for i in (1, 2, 3):
        r = set_raw_material_skill(i, i)
        results.append(r)

    # tooling[1-3] → skill_card[1-3]
    for i in (1, 2, 3):
        r = set_tooling_skill(i, i)
        results.append(r)

    # creation_work[1-3] → skill_card[1-3] + artisan[1-3]
    for i in (1, 2, 3):
        r = set_creation_work_relations(i, i, i)
        results.append(r)

    # authentication[1-3] → creation_work[1-3]
    for i in (1, 2, 3):
        r = set_authentication_work(i, i)
        results.append(r)

    # exhibition[1] → creation_work[1,2] + artisan[1,2]
    r = set_exhibition_relations(1, [1, 2], [1, 2])
    results.append(r)

    # training_plan[1] → workshop[1] + artisan[1]
    r = set_training_plan_relations(1, 1, 1)
    results.append(r)

    # field_survey[1] → craft_category[1]
    r = set_field_survey_category(1, 1)
    results.append(r)

    # digitization[1] → skill_card[1]
    r = set_digitization_skill(1, 1)
    results.append(r)

    # ip_right[1] → creation_work[1] + skill_card[1]
    r = set_ip_right_relations(1, 1, 1)
    results.append(r)

    # evaluation[1] → artisan[1] + craft_category[1]
    r = set_evaluation_relations(1, 1, 1)
    results.append(r)

    # emer_rescue[1] → craft_category[1]
    r = set_emer_rescue_category(1, 1)
    results.append(r)

    ok_count = sum(1 for r in results if r["ok"])
    return {"ok": True, "total": len(results), "success": ok_count, "details": results}


# ── 课程代授流水线 ────────────────────────────────────────────────
#
# 涉及三个模块：
#   substitute_authorization      代授权限登记/课程代授凭证（授权人→代课人，约定门类/班次/时段）
#   substitute_teaching_session   代课授课记录（实操场次，实际授课者与授权人分开保留）
#   teaching_qualification        教学资格（代课人在某门类的任教资格，凭证签发前核对）
#
# 关键不变量：
#   1. 凭证只对登记的技艺门类、班次名称、授课时段有效；
#   2. 同一实操场次同一时段最多存在一张“有效+有签到权限”的凭证；
#   3. 已签到的场次实际授课者冻结，改派与授课人更正都不能覆盖。

AUTH_MODULE = "substitute_authorization"
SESSION_MODULE = "substitute_teaching_session"
QUALIFICATION_MODULE = "teaching_qualification"

CREDENTIAL_PREFIX = "DC"
AUTH_STATUS_ACTIVE = "已确认"


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _fail(message: str) -> dict[str, Any]:
    return {"ok": False, "message": message}


def _add_event(auth: dict[str, Any], event: str) -> None:
    auth.setdefault("事件记录", []).append({"时间": _now(), "事件": event})


def _next_id(module: str) -> int:
    return max((int(row.get("id", 0)) for row in store.rows(module)), default=0) + 1


def _next_credential_no() -> str:
    used = [
        str(row.get("凭证编号", ""))
        for row in store.rows(AUTH_MODULE)
        if row.get("凭证编号")
    ]
    seq = 1
    while f"{CREDENTIAL_PREFIX}-{seq:04d}" in used:
        seq += 1
    return f"{CREDENTIAL_PREFIX}-{seq:04d}"


def _find_artisan_by_name(name: str) -> dict[str, Any] | None:
    for row in store.rows("artisan"):
        if row.get("姓名") == name:
            return row
    return None


def _has_valid_qualification(person: str, craft_category: str) -> bool:
    """教学资格必须已确认，且持有人与技艺门类同时匹配。"""
    for row in store.rows(QUALIFICATION_MODULE):
        if (
            row.get("持有人") == person
            and str(row.get("技艺门类", "")) == str(craft_category)
            and row.get("status") == "已确认"
        ):
            return True
    return False


def _scope_matches(auth: dict[str, Any], craft_category: str, session_name: str, time_slot: str) -> bool:
    """凭证只对约定的技艺门类、班次、时段有效。"""
    return (
        str(auth.get("技艺门类", "")) == str(craft_category)
        and str(auth.get("班次名称", "")) == str(session_name)
        and str(auth.get("授课时段", "")) == str(time_slot)
    )


def _find_session(craft_category: str, session_name: str, time_slot: str) -> dict[str, Any] | None:
    for row in store.rows(SESSION_MODULE):
        if (
            str(row.get("技艺门类", "")) == str(craft_category)
            and str(row.get("班次名称", "")) == str(session_name)
            and str(row.get("授课时段", "")) == str(time_slot)
        ):
            return row
    return None


def _find_open_session(craft_category: str, session_name: str, time_slot: str) -> dict[str, Any] | None:
    """同范围场次中当前可签到（未签到）的那一场；历史已签到场次跳过。"""
    for row in store.rows(SESSION_MODULE):
        if (
            row.get("签到状态") != "已签到"
            and str(row.get("技艺门类", "")) == str(craft_category)
            and str(row.get("班次名称", "")) == str(session_name)
            and str(row.get("授课时段", "")) == str(time_slot)
        ):
            return row
    return None


def _active_signin_credential(
    craft_category: str, session_name: str, time_slot: str
) -> dict[str, Any] | None:
    """该场次当前可用（有效凭证且开放签到权限）的代授凭证。"""
    for row in store.rows(AUTH_MODULE):
        if (
            row.get("凭证状态") == "有效"
            and row.get("签到权限") is True
            and _scope_matches(row, craft_category, session_name, time_slot)
        ):
            return row
    return None


def _ensure_session(auth: dict[str, Any]) -> dict[str, Any]:
    """按凭证约定范围找到当前可签到的实操场次；没有则由培训方案新建一条记录。

    同一班次时段会跨期次重复开课：已签到的历史场次不能再挂新凭证，
    因此优先选择未签到场次；只有已签到记录时新开当期场次。
    """
    matches = [
        row for row in store.rows(SESSION_MODULE)
        if str(row.get("技艺门类", "")) == str(auth["技艺门类"])
        and str(row.get("班次名称", "")) == str(auth["班次名称"])
        and str(row.get("授课时段", "")) == str(auth["授课时段"])
    ]
    open_session = next((row for row in matches if row.get("签到状态") != "已签到"), None)
    if open_session is not None:
        return open_session

    new_id = _next_id(SESSION_MODULE)
    session = {
        "id": new_id,
        "status": "待确认",
        "pending": True,
        "abnormal": False,
        "记录编号": f"STS-{new_id:04d}",
        "课程名称": auth.get("课程名称", ""),
        "班次名称": auth["班次名称"],
        "授课时段": auth["授课时段"],
        "技艺门类": auth["技艺门类"],
        "实际授课者": auth["代课人"],
        "授权人": auth["授权人"],
        "期次": "2026年第二期",
        "签到状态": "未签到",
        "签到时间": None,
        "凭证ID": None,
        "凭证编号": None,
        "更正记录": [],
        "冻结": False,
    }
    store.rows(SESSION_MODULE).append(session)
    return session


def issue_substitute_credential(authorization_id: int) -> dict[str, Any]:
    """凭已确认的代授权限登记签发课程代授凭证，并开放该场次的签到权限。

    培训方案据此发出代课通知与签到许可；同一场次只允许一张有效签到凭证。
    """
    auth = store.find(AUTH_MODULE, authorization_id)
    if auth is None:
        return _fail(f"代授权限登记 {authorization_id} 不存在")
    if auth.get("status") != AUTH_STATUS_ACTIVE:
        return _fail(f"代授权限登记尚未确认，当前状态：{auth.get('status')}，不能签发凭证")
    if auth.get("凭证状态") == "有效":
        return _fail("课程代授凭证已在有效期内，不能重复签发")

    # 代课人必须在约定门类取得已认定的教学资格。
    if not _has_valid_qualification(auth["代课人"], auth["技艺门类"]):
        return _fail(
            f"代课人{auth['代课人']}未在{auth['技艺门类']}取得有效教学资格，不能签发代授凭证"
        )

    occupied = _active_signin_credential(
        auth["技艺门类"], auth["班次名称"], auth["授课时段"]
    )
    if occupied is not None:
        return _fail(
            f"该实操场次已有有效签到凭证（{occupied.get('凭证编号')}，代课人{occupied.get('代课人')}），"
            "同一场次不能同时发放两张有效签到权限"
        )

    credential_no = _next_credential_no()
    session = _ensure_session(auth)
    auth["凭证编号"] = credential_no
    auth["凭证状态"] = "有效"
    auth["签到权限"] = True
    auth["授课记录ID"] = session["id"]
    session["凭证ID"] = auth["id"]
    session["凭证编号"] = credential_no
    _add_event(auth, f"签发课程代授凭证 {credential_no}，向{auth['代课人']}发出代课通知与签到许可")
    return {
        "ok": True,
        "message": (
            f"已向{auth['代课人']}发出{auth['技艺门类']}{auth['班次名称']}"
            f"{auth['授课时段']}的代课通知与签到许可（凭证 {credential_no}）"
        ),
        "entry": auth,
        "session": session,
    }


def submit_substitute_request(authorization_id: int) -> dict[str, Any]:
    """代课人提交接课请求；请求只是待确认登记，不改变签到权限。"""
    auth = store.find(AUTH_MODULE, authorization_id)
    if auth is None:
        return _fail(f"代授权限登记 {authorization_id} 不存在")
    if auth.get("status") != AUTH_STATUS_ACTIVE:
        return _fail(f"代授权限登记尚未确认，当前状态：{auth.get('status')}，不能提交接课")
    if auth.get("接课状态") == "已确认":
        return _fail("该代课人的接课请求已确认，无需重复提交")

    warning = ""
    if auth.get("凭证状态") != "有效":
        warning = "凭证尚未有效，接课请求待确认期间不发放签到权限"
    auth["接课状态"] = "待确认"
    _add_event(auth, f"{auth['代课人']}提交接课请求，等待确认")
    message = f"代课人{auth['代课人']}的接课请求已提交，等待确认"
    if warning:
        message = f"{message}；{warning}"
    return {"ok": True, "message": message, "entry": auth}


def confirm_substitute_request(authorization_id: int) -> dict[str, Any]:
    """确认代课人的接课请求；只有持有效凭证者确认后才真正取得签到权限。"""
    auth = store.find(AUTH_MODULE, authorization_id)
    if auth is None:
        return _fail(f"代授权限登记 {authorization_id} 不存在")
    if auth.get("接课状态") != "待确认":
        return _fail("没有待确认的接课请求")
    if auth.get("凭证状态") != "有效" or auth.get("签到权限") is not True:
        _add_event(auth, "接课请求确认被驳回：无可用签到权限")
        return _fail("该代课人没有可用的课程代授凭证/签到权限，不能确认接课")

    auth["接课状态"] = "已确认"
    _add_event(auth, f"{auth['代课人']}的接课请求已确认，可凭签到权限到场签到")
    return {"ok": True, "message": f"代课人{auth['代课人']}的接课请求已确认", "entry": auth}


def reassign_substitute(
    authorization_id: int, new_substitute: str, reason: str = "培训管理员改派"
) -> dict[str, Any]:
    """培训管理员改派：停用原凭证，为新代课人签发新凭证。

    已签到的场次冻结，改派被拒绝；同一场次任何时刻最多一张有效签到凭证。
    """
    old = store.find(AUTH_MODULE, authorization_id)
    if old is None:
        return _fail(f"代授权限登记 {authorization_id} 不存在")

    bound_session = (
        store.find(SESSION_MODULE, old["授课记录ID"])
        if old.get("授课记录ID")
        else None
    )
    if bound_session is not None and bound_session.get("签到状态") == "已签到":
        return _fail(
            "该实操场次已签到，实际授课者已冻结，不能改派；请另开新场次登记"
        )
    if not _find_artisan_by_name(new_substitute):
        return _fail(f"新指派代课人{new_substitute}不在传承人档案中")
    if not _has_valid_qualification(new_substitute, old["技艺门类"]):
        return _fail(
            f"代课人{new_substitute}未在{old['技艺门类']}取得有效教学资格，不能改派"
        )

    # 停用原凭证并收回签到权限（场次未签到，原授权仍保留以便回查委托归属）。
    old["凭证状态"] = "已停用"
    old["签到权限"] = False
    old["接课状态"] = "已驳回"
    _add_event(old, f"培训管理员改派给{new_substitute}，原凭证停用：{reason}")
    session = _find_open_session(old["技艺门类"], old["班次名称"], old["授课时段"])
    if session is not None and session.get("凭证ID") == old["id"]:
        session["凭证ID"] = None
        session["凭证编号"] = None

    new_auth = {
        "id": _next_id(AUTH_MODULE),
        "status": AUTH_STATUS_ACTIVE,
        "pending": False,
        "abnormal": False,
        "授权编号": f"DAIS-{_next_id(AUTH_MODULE):04d}",
        "授权人": old["授权人"],
        "代课人": new_substitute,
        "技艺门类": old["技艺门类"],
        "班次名称": old["班次名称"],
        "授课时段": old["授课时段"],
        "负责人": old.get("负责人", "培训管理员"),
        "生效版本": old.get("生效版本", ""),
        "备注说明": f"由{old['授权编号']}改派而来：{reason}",
        "课程名称": old.get("课程名称", ""),
        "培训方案ID": old.get("培训方案ID"),
        "凭证状态": "未签发",
        "签到权限": False,
        "凭证编号": None,
        "授课记录ID": None,
        "接课状态": None,
        "事件记录": [],
    }
    store.rows(AUTH_MODULE).append(new_auth)
    issued = issue_substitute_credential(new_auth["id"])
    if not issued["ok"]:
        new_auth["凭证状态"] = "未签发"
        return issued
    _add_event(new_auth, f"改派登记：原授权{old['授权编号']}停用，{reason}")
    return {
        "ok": True,
        "message": (
            f"已改派：{old['代课人']}的原凭证停用，新代课人{new_substitute}"
            f"取得凭证{new_auth['凭证编号']}的签到权限"
        ),
        "entry": new_auth,
        "old_entry": old,
        "session": issued["session"],
    }


def correct_session_instructor(
    session_id: int, corrected_instructor: str, note: str = ""
) -> dict[str, Any]:
    """老师在同一班次登记授课人更正。

    未签到：更正可登记并更新实际授课者，原授课者与授权人留痕；
    已签到：拒绝，实际授课者不可被后来的改派/更正覆盖。
    """
    session = store.find(SESSION_MODULE, session_id)
    if session is None:
        return _fail(f"代课授课记录 {session_id} 不存在")
    if session.get("签到状态") == "已签到":
        record = {
            "更正前": session.get("实际授课者"),
            "更正后": corrected_instructor,
            "状态": "已驳回",
            "说明": f"场次已签到，实际授课者冻结，更正不生效：{note}",
            "时间": _now(),
        }
        session.setdefault("更正记录", []).append(record)
        return _fail("该实操场次已签到，实际授课者已冻结，不能被后来的更正覆盖")
    if not _find_artisan_by_name(corrected_instructor):
        return _fail(f"更正后的授课人{corrected_instructor}不在传承人档案中")

    before = session.get("实际授课者")
    record = {
        "更正前": before,
        "更正后": corrected_instructor,
        "状态": "待确认",
        "说明": note or "授课人更正登记",
        "时间": _now(),
    }
    session.setdefault("更正记录", []).append(record)
    session["实际授课者"] = corrected_instructor
    return {
        "ok": True,
        "message": f"授课人更正已登记：{before} → {corrected_instructor}，授权人仍为{session.get('授权人')}",
        "entry": session,
    }


def signin_substitute_session(authorization_id: int) -> dict[str, Any]:
    """代课人凭有效凭证签到：校验凭证范围与签到权限，签到后冻结实际授课者。"""
    auth = store.find(AUTH_MODULE, authorization_id)
    if auth is None:
        return _fail(f"代授权限登记 {authorization_id} 不存在")
    if auth.get("凭证状态") != "有效" or auth.get("签到权限") is not True:
        return _fail("没有可用的课程代授凭证/签到权限，不能签到")

    session = _find_open_session(auth["技艺门类"], auth["班次名称"], auth["授课时段"])
    if session is None:
        return _fail("没有与凭证约定门类、班次、时段匹配的可签到实操场次")
    if session.get("签到状态") == "已签到":
        return _fail("该实操场次已完成签到，不能重复签到")

    session["签到状态"] = "已签到"
    session["签到时间"] = _now()
    session["实际授课者"] = auth["代课人"]
    session["授权人"] = auth["授权人"]
    session["凭证ID"] = auth["id"]
    session["凭证编号"] = auth["凭证编号"]
    session["冻结"] = True
    auth["签到权限"] = False
    _add_event(auth, f"{auth['代课人']}完成签到，凭证签到权限随即收回，场次实际授课者冻结")
    return {
        "ok": True,
        "message": f"{auth['代课人']}已签到，实际授课者与授权人{auth['授权人']}均已留痕",
        "entry": auth,
        "session": session,
    }


def check_signin_permission(
    craft_category: str, session_name: str, time_slot: str
) -> dict[str, Any]:
    """培训方案核对某场次当前谁拥有可用的签到权限。"""
    active = _active_signin_credential(craft_category, session_name, time_slot)
    candidates = [
        {
            "授权编号": row.get("授权编号"),
            "代课人": row.get("代课人"),
            "授权人": row.get("授权人"),
            "凭证编号": row.get("凭证编号"),
            "凭证状态": row.get("凭证状态"),
            "签到权限": row.get("签到权限"),
            "接课状态": row.get("接课状态"),
        }
        for row in store.rows(AUTH_MODULE)
        if _scope_matches(row, craft_category, session_name, time_slot)
    ]
    if active is None:
        return {
            "ok": True,
            "has_permission": False,
            "message": "该场次当前没有可用的签到权限",
            "holder": None,
            "candidates": candidates,
        }
    return {
        "ok": True,
        "has_permission": True,
        "message": f"当前仅{active['代课人']}持有{active['凭证编号']}的有效签到权限",
        "holder": {
            "代课人": active["代课人"],
            "授权人": active["授权人"],
            "凭证编号": active["凭证编号"],
            "授权编号": active["授权编号"],
            "接课状态": active.get("接课状态"),
        },
        "candidates": candidates,
    }


def previous_period_teaching(artisan_name: str) -> dict[str, Any]:
    """回查传承人档案中某代课人上一期的实际授课记录与委托归属（授权人）。"""
    records = [
        {
            "记录编号": row.get("记录编号"),
            "期次": row.get("期次"),
            "课程名称": row.get("课程名称"),
            "班次名称": row.get("班次名称"),
            "授课时段": row.get("授课时段"),
            "技艺门类": row.get("技艺门类"),
            "实际授课者": row.get("实际授课者"),
            "授权人": row.get("授权人"),
            "签到状态": row.get("签到状态"),
            "凭证编号": row.get("凭证编号"),
        }
        for row in store.rows(SESSION_MODULE)
        if row.get("实际授课者") == artisan_name
    ]
    previous = [row for row in records if row.get("期次") != "2026年第二期"]
    latest_previous = previous[0] if previous else None
    return {
        "ok": True,
        "代课人": artisan_name,
        "总授课场次": len(records),
        "上一期记录": latest_previous,
        "全部记录": records,
    }


def bind_substitute_credential(
    training_plan_id: int, authorization_id: int
) -> dict[str, Any]:
    """培训方案绑定课程代授凭证，作为发代课通知与签到许可的依据。"""
    plan = store.find("training_plan", training_plan_id)
    if plan is None:
        return _fail(f"培训方案 {training_plan_id} 不存在")
    auth = store.find(AUTH_MODULE, authorization_id)
    if auth is None:
        return _fail(f"代授权限登记 {authorization_id} 不存在")
    auth["培训方案ID"] = training_plan_id
    auth["课程名称"] = plan.get("课程名称", auth.get("课程名称", ""))
    plan["代授凭证ID"] = authorization_id
    plan["代授凭证编号"] = auth.get("凭证编号")
    _add_event(auth, f"绑定培训方案{plan.get('登记编号')}（{plan.get('课程名称')}）")
    return {
        "ok": True,
        "message": f"培训方案{plan.get('课程名称')}已绑定代授权限{auth.get('授权编号')}",
        "entry": auth,
    }