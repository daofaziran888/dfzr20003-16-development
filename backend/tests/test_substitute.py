"""课程代授流水线测试。

用“老师确认乙代周末漆艺课 → 乙接课待确认 → 同班次授课人更正 →
培训管理员改派丙 → 两名代课人同时提交接课 → 核对签到权限 →
回查上一期授课与委托归属”的完整场景，验证代授权限登记、课程代授
凭证、签到权限与授课记录之间的领域不变量。
"""
from __future__ import annotations

import copy

import pytest

from app.seed import SEED_ROWS
from app.services import service_for, pipeline
from app.store import store

CRAFT = "漆艺"
SESSION = "周末漆艺班"
SLOT = "周六09:00-12:00"

_RESET_TABLES = (
    pipeline.AUTH_MODULE,
    pipeline.SESSION_MODULE,
    pipeline.QUALIFICATION_MODULE,
)


@pytest.fixture(autouse=True)
def reset_substitute_tables():
    """每个用例前后都把代授相关三张表恢复成种子快照，避免状态串扰。"""
    snapshot = {name: copy.deepcopy(SEED_ROWS[name]) for name in _RESET_TABLES}
    for name in _RESET_TABLES:
        store.rows(name)[:] = copy.deepcopy(snapshot[name])
    yield
    for name in _RESET_TABLES:
        store.rows(name)[:] = copy.deepcopy(snapshot[name])


def _new_authorization(substitute: str, *, slot: str = SLOT, status: str = "已确认") -> dict:
    """造一条与种子隔离的代授权限登记，避免测试间状态相互干扰。"""
    rows = store.rows(pipeline.AUTH_MODULE)
    entry = {
        "id": pipeline._next_id(pipeline.AUTH_MODULE),
        "status": status,
        "pending": status != "已确认",
        "abnormal": False,
        "授权编号": f"DAIS-T-{len(rows) + 1}",
        "授权人": "秦师傅",
        "代课人": substitute,
        "技艺门类": CRAFT,
        "班次名称": SESSION,
        "授课时段": slot,
        "负责人": "培训管理员",
        "生效版本": "v2026.2",
        "备注说明": "测试用代授权限",
        "课程名称": "周末漆艺实训课",
        "培训方案ID": 4,
        "凭证状态": "未签发",
        "签到权限": False,
        "凭证编号": None,
        "授课记录ID": None,
        "接课状态": None,
        "事件记录": [],
    }
    rows.append(entry)
    return entry


class TestCredentialIssuance:
    """凭证签发：教学资格、场次独占、范围约定。"""

    def test_issue_credential_after_qualification_check(self):
        auth = _new_authorization("乙")
        result = pipeline.issue_substitute_credential(auth["id"])
        assert result["ok"] is True
        stored = store.find(pipeline.AUTH_MODULE, auth["id"])
        assert stored["凭证状态"] == "有效"
        assert stored["签到权限"] is True
        assert stored["凭证编号"].startswith("DC-")
        # 凭证范围只覆盖约定的门类/班次/时段
        assert stored["技艺门类"] == CRAFT
        assert stored["班次名称"] == SESSION
        assert stored["授课时段"] == SLOT

    def test_issue_requires_confirmed_registration(self):
        auth = _new_authorization("乙", status="待确认")
        result = pipeline.issue_substitute_credential(auth["id"])
        assert result["ok"] is False
        assert "尚未确认" in result["message"]

    def test_issue_blocked_without_qualification(self):
        # 丁的漆艺教学资格是“待确认”，不算有效资格
        auth = _new_authorization("丁")
        result = pipeline.issue_substitute_credential(auth["id"])
        assert result["ok"] is False
        assert "教学资格" in result["message"]

    def test_unknown_substitute_without_qualification(self):
        auth = _new_authorization("赵六")
        result = pipeline.issue_substitute_credential(auth["id"])
        assert result["ok"] is False

    def test_no_two_valid_signin_permissions_for_one_session(self):
        first = _new_authorization("乙")
        assert pipeline.issue_substitute_credential(first["id"])["ok"] is True
        second = _new_authorization("丙")
        result = pipeline.issue_substitute_credential(second["id"])
        assert result["ok"] is False
        assert "不能同时发放两张有效签到权限" in result["message"]
        # 第二条登记保持未签发，没有拿到签到权限
        assert store.find(pipeline.AUTH_MODULE, second["id"])["签到权限"] is False

    def test_credential_scope_does_not_leak_across_slots(self):
        auth = _new_authorization("乙", slot=SLOT)
        assert pipeline.issue_substitute_credential(auth["id"])["ok"] is True
        # 另一时段的场次查不到这张凭证的签到权限
        other = pipeline.check_signin_permission(CRAFT, SESSION, "周日14:00-17:00")
        assert other["has_permission"] is False


class TestSubstituteRequestFlow:
    """接课请求：提交待确认不发权限，确认时核对凭证。"""

    def test_submit_request_stays_pending_without_credential(self):
        auth = _new_authorization("乙")
        result = pipeline.submit_substitute_request(auth["id"])
        assert result["ok"] is True
        stored = store.find(pipeline.AUTH_MODULE, auth["id"])
        assert stored["接课状态"] == "待确认"
        assert stored["凭证状态"] == "未签发"
        assert stored["签到权限"] is False

    def test_confirm_request_without_permission_rejected(self):
        auth = _new_authorization("乙")
        pipeline.submit_substitute_request(auth["id"])
        result = pipeline.confirm_substitute_request(auth["id"])
        assert result["ok"] is False
        assert "签到权限" in result["message"]
        assert store.find(pipeline.AUTH_MODULE, auth["id"])["接课状态"] == "待确认"

    def test_confirm_request_after_credential_issued(self):
        auth = _new_authorization("乙")
        pipeline.issue_substitute_credential(auth["id"])
        pipeline.submit_substitute_request(auth["id"])
        result = pipeline.confirm_substitute_request(auth["id"])
        assert result["ok"] is True
        assert store.find(pipeline.AUTH_MODULE, auth["id"])["接课状态"] == "已确认"


class TestInstructorCorrection:
    """授课人更正：未签到可改并留痕，已签到冻结。"""

    def test_correction_registered_before_signin(self):
        result = pipeline.correct_session_instructor(2, "丙", "同班次改由丙授课")
        assert result["ok"] is True
        session = store.find(pipeline.SESSION_MODULE, 2)
        assert session["实际授课者"] == "丙"
        assert session["授权人"] == "秦师傅"
        latest = session["更正记录"][-1]
        assert latest["更正前"] == "乙"
        assert latest["更正后"] == "丙"

    def test_correction_blocked_after_signin(self):
        # 种子记录 1 已签到，实际授课者是乙
        before = store.find(pipeline.SESSION_MODULE, 1)["实际授课者"]
        result = pipeline.correct_session_instructor(1, "丙", "改派后试图覆盖")
        assert result["ok"] is False
        assert "冻结" in result["message"]
        session = store.find(pipeline.SESSION_MODULE, 1)
        assert session["实际授课者"] == before == "乙"
        # 驳回的更正仍要留痕，便于回查
        assert session["更正记录"][-1]["状态"] == "已驳回"


class TestReassign:
    """培训管理员改派：停用原凭证、新代课人须有资格、已签到场次拒改。"""

    def test_reassign_revokes_old_and_issues_new(self):
        old = _new_authorization("乙", slot="周三19:00-21:00")
        pipeline.issue_substitute_credential(old["id"])
        result = pipeline.reassign_substitute(old["id"], "丙", "乙临时调课")
        assert result["ok"] is True
        old_stored = store.find(pipeline.AUTH_MODULE, old["id"])
        assert old_stored["凭证状态"] == "已停用"
        assert old_stored["签到权限"] is False
        new_auth = result["entry"]
        assert new_auth["代课人"] == "丙"
        assert new_auth["凭证状态"] == "有效"
        assert new_auth["签到权限"] is True
        # 同一场次只有丙一张有效签到凭证
        check = pipeline.check_signin_permission(CRAFT, SESSION, "周三19:00-21:00")
        assert check["has_permission"] is True
        assert check["holder"]["代课人"] == "丙"

    def test_reassign_blocked_for_signed_in_session(self):
        # 先让乙在独立时段拿凭证并签到，再尝试改派
        slot = "周六14:00-17:00"
        auth = _new_authorization("乙", slot=slot)
        pipeline.issue_substitute_credential(auth["id"])
        sign = pipeline.signin_substitute_session(auth["id"])
        assert sign["ok"] is True
        result = pipeline.reassign_substitute(auth["id"], "丙")
        assert result["ok"] is False
        assert "已签到" in result["message"]
        # 已签到的实际授课者保持为乙
        session = pipeline._find_session(CRAFT, SESSION, slot)
        assert session["实际授课者"] == "乙"

    def test_reassign_requires_new_substitute_qualification(self):
        old = _new_authorization("乙", slot="周三19:00-21:00")
        pipeline.issue_substitute_credential(old["id"])
        # 丁在传承人档案中，但其漆艺教学资格为“待确认”，不构成有效资格
        result = pipeline.reassign_substitute(old["id"], "丁")
        assert result["ok"] is False
        assert "教学资格" in result["message"]
        # 原凭证不因为失败的改派被停用
        assert store.find(pipeline.AUTH_MODULE, old["id"])["凭证状态"] == "有效"

    def test_reassign_unknown_substitute_rejected(self):
        old = _new_authorization("乙", slot="周三19:00-21:00")
        pipeline.issue_substitute_credential(old["id"])
        result = pipeline.reassign_substitute(old["id"], "档案外人员")
        assert result["ok"] is False
        assert "不在传承人档案" in result["message"]


class TestConcurrentRequestsAfterReassign:
    """改派后两名代授人同时提交接课：只有持有效签到权限者能确认。"""

    def test_two_requests_only_one_usable_permission(self):
        old = _new_authorization("乙", slot="周四19:00-21:00")
        pipeline.issue_substitute_credential(old["id"])
        reassign = pipeline.reassign_substitute(old["id"], "丙", "管理员改派")
        assert reassign["ok"] is True
        new_id = reassign["entry"]["id"]

        # 乙、丙同时提交接课请求
        req_yi = pipeline.submit_substitute_request(old["id"])
        req_bing = pipeline.submit_substitute_request(new_id)
        assert req_yi["ok"] is True
        assert req_bing["ok"] is True

        # 培训方案核对：只有丙拥有可用签到权限
        check = pipeline.check_signin_permission(CRAFT, SESSION, "周四19:00-21:00")
        assert check["has_permission"] is True
        assert check["holder"]["代课人"] == "丙"
        assert len(check["candidates"]) == 2

        # 乙的请求确认被驳回，丙的请求确认通过
        assert pipeline.confirm_substitute_request(old["id"])["ok"] is False
        assert pipeline.confirm_substitute_request(new_id)["ok"] is True


class TestSignin:
    """签到：凭证范围校验、签到后冻结、权限一次性收回。"""

    def test_signin_freezes_actual_instructor(self):
        slot = "周日09:00-12:00"
        auth = _new_authorization("丙", slot=slot)
        pipeline.issue_substitute_credential(auth["id"])
        result = pipeline.signin_substitute_session(auth["id"])
        assert result["ok"] is True
        session = result["session"]
        assert session["签到状态"] == "已签到"
        assert session["实际授课者"] == "丙"
        assert session["授权人"] == "秦师傅"
        assert session["冻结"] is True
        # 签到权限随签到收回，同场次不再存在有效签到凭证
        assert store.find(pipeline.AUTH_MODULE, auth["id"])["签到权限"] is False
        assert pipeline.check_signin_permission(CRAFT, SESSION, slot)["has_permission"] is False

    def test_signin_without_permission_rejected(self):
        auth = _new_authorization("乙")
        result = pipeline.signin_substitute_session(auth["id"])
        assert result["ok"] is False

    def test_signed_in_session_survives_later_reassign_attempt(self):
        slot = "周日10:00-12:00"
        auth = _new_authorization("乙", slot=slot)
        pipeline.issue_substitute_credential(auth["id"])
        pipeline.signin_substitute_session(auth["id"])
        # 事后改派不能把实际授课者改成丙
        result = pipeline.reassign_substitute(auth["id"], "丙")
        assert result["ok"] is False
        session = pipeline._find_session(CRAFT, SESSION, slot)
        assert session["实际授课者"] == "乙"
        assert session["授权人"] == "秦师傅"


class TestHistoryLookup:
    """回查：实际授课者与委托归属（授权人）同时保留，可按上一期检索。"""

    def test_generic_create_initializes_credential_fields(self):
        service = service_for(pipeline.AUTH_MODULE)
        entry, missing = service.create_entry({
            "授权编号": "DAIS-NEW", "授权人": "秦师傅", "代课人": "乙",
            "技艺门类": CRAFT, "班次名称": SESSION, "授课时段": "周五09:00-12:00",
        })
        assert missing == [] and entry is not None
        assert entry["凭证状态"] == "未签发"
        assert entry["签到权限"] is False
        assert entry["事件记录"] == []

    def test_previous_period_keeps_instructor_and_authorizer(self):
        result = pipeline.previous_period_teaching("乙")
        assert result["ok"] is True
        prev = result["上一期记录"]
        assert prev is not None
        assert prev["期次"] == "2026年第一期"
        assert prev["实际授课者"] == "乙"
        assert prev["授权人"] == "秦师傅"

    def test_history_separates_actual_instructor_from_authorizer(self):
        records = pipeline.previous_period_teaching("乙")["全部记录"]
        assert records, "乙应有历史授课记录"
        for row in records:
            assert row["实际授课者"] == "乙"
            assert row["授权人"], "委托归属（授权人）不得为空"
