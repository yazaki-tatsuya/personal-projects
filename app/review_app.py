"""Human review UI for prepared Workato recipe changes. No API calls."""

from __future__ import annotations

import html
import sys
from pathlib import Path

import streamlit as st

# Streamlitの通常起動とテスト実行のどちらでも隣接モジュールを解決する。
sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_data import load_review_data


st.set_page_config(page_title="Workato Recipe Change Review", page_icon="🔎", layout="wide")

st.markdown(
    """
    <style>
    .block-container {max-width: 1180px; padding-top: 2rem;}
    .decision {padding: 1.3rem 1.5rem; border-radius: 14px; color: white; font-size: 1.7rem;
      font-weight: 800; letter-spacing: .04em; margin: 1rem 0 1.4rem;}
    .ready {background:#166534}.blocked {background:#b42318}.applied {background:#1d4ed8}.nodata {background:#64748b}
    .summary {padding: 1rem 1.1rem; border: 1px solid #dbe3ee; border-radius: 12px;
      background: #f8fafc; min-height: 108px; margin-bottom: .8rem;}
    .summary small {color:#64748b; display:block; margin-bottom:.35rem}.summary strong {font-size:1.08rem}
    .arrow {font-size:1.6rem; text-align:center; padding-top:1.5rem;color:#475569}
    .guide {padding: .8rem 1rem; border-left:4px solid #335cff; background:#f4f7ff; margin:.55rem 0}
    code {white-space: pre-wrap !important; overflow-wrap:anywhere;}
    </style>
    """,
    unsafe_allow_html=True,
)

data = load_review_data()
decision_class = {
    "REVIEW READY": "ready",
    "BLOCKED": "blocked",
    "APPLIED AND VERIFIED": "applied",
    "NO DATA": "nodata",
}[data.decision]

st.title("Workato Recipe Change Review")
st.caption("AIが生成した変更を、Workato反映前後で人間が確認するためのレビュー画面")
st.markdown(f'<div class="decision {decision_class}">{html.escape(data.decision)}</div>', unsafe_allow_html=True)
if data.decision == "BLOCKED":
    st.error("既存validationがPASSではありません。適用せず、validationを確認してください。")
elif data.decision == "NO DATA":
    st.info("レビュー可能な成果物がありません。prepare-basicを実行してください。")
else:
    st.caption("判定根拠: 既存validationとローカル成果物の状態。UIは安全判定を書き換えません。")

st.header("変更サマリー")
left, right = st.columns(2)
for column, label, value in (
    (left, "変更目的", data.purpose), (right, "ユーザー価値", data.user_value),
    (left, "対象step", data.target_step), (right, "対象設定", data.target_setting),
):
    column.markdown(f'<div class="summary"><small>{label}</small><strong>{html.escape(str(value))}</strong></div>', unsafe_allow_html=True)

before_col, arrow_col, after_col, count_col = st.columns([2, .5, 2, 1.3])
before_col.metric("変更前", data.before_value)
arrow_col.markdown('<div class="arrow">→</div>', unsafe_allow_html=True)
after_col.metric("変更後", data.after_value)
count_col.metric("差分件数", data.diff_count)
st.info(f"API実行状態: **{data.api_status}**")

st.header("安全性チェック")
status_icons = {"VERIFIED": "🟢", "CHANGED": "🟠", "NOT VERIFIED": "🔴", "NOT APPLICABLE": "⚪"}
st.dataframe(
    [{"確認項目": name, "判定": f"{status_icons[state]} {state}"} for name, state in data.safety_checks],
    width="stretch",
    hide_index=True,
)
st.caption("VERIFIEDはvalidationまたは事後成果物で確認済み。NOT APPLICABLEは現段階の成果物では検証対象外です。")

st.header("Workato画面での確認場所")
for number, item in enumerate((
    "対象レシピが停止状態",
    f"{data.target_step}の{data.target_setting}が{data.after_value}",
    "列mappingが不変",
    "delimiterが不変",
    "レシピ名、配置先、接続が不変",
), 1):
    st.markdown(f'<div class="guide"><strong>{number}.</strong> {html.escape(item)}</div>', unsafe_allow_html=True)

st.header("Rollback")
r1, r2, r3 = st.columns(3)
r1.metric("rollback可能か", "可能（手動prepare / apply）" if data.rollback_value != "—" else "未確認")
r2.metric("元の値", data.before_value)
r3.metric("戻す値", data.rollback_value)
st.warning("rollbackも必ず prepare / apply を通してください。自動rollbackは未実装です。")

st.header("証跡")
st.caption("画面表示前にID、URL、接続・ユーザー情報、絶対パスをマスクしています。原本はローカルに保持されます。")
for name, content in data.evidence.items():
    with st.expander(name):
        st.code(content, language="json" if name in {"before", "result", "after", "change profile"} else "markdown")

st.header("操作ガイド")
st.code(
    "\n".join((
        "pwsh scripts/workato-ai.ps1 status",
        "pwsh scripts/workato-ai.ps1 prepare-basic",
        "pwsh scripts/workato-ai.ps1 apply-basic",
        "streamlit run app/review_app.py",
    )),
    language="powershell",
)
st.caption("この画面はread-onlyです。API通信やWorkato操作は行いません。")