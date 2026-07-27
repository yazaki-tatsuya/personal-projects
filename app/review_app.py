"""Human review UI for prepared Workato recipe changes. No API calls."""

from __future__ import annotations

import html
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_data import load_review_data


st.set_page_config(page_title="Workato Recipe Change Review", page_icon="🔎", layout="wide")
st.markdown(
    """
    <style>
    .block-container {max-width:1180px;padding-top:2rem;padding-bottom:4rem}.eyebrow{color:#335cff;font-weight:800;font-size:.82rem;letter-spacing:.08em;text-transform:uppercase}.intro{font-size:1.08rem;color:#475569;max-width:850px;margin-bottom:1.4rem}.flow{display:grid;grid-template-columns:repeat(4,1fr);gap:.65rem;margin:1.2rem 0 1.8rem}.flow div{padding:.8rem;border-radius:10px;background:#f1f5f9;color:#64748b;text-align:center;font-weight:700}.flow .active{background:#e8efff;color:#2448c5;outline:2px solid #9bb0ff}.section-note{color:#64748b;margin-top:-.6rem;margin-bottom:1rem}.change-card{padding:1rem 1.15rem;border:2px solid #335cff;border-radius:14px;background:#f8faff;margin:.7rem 0 1.2rem}.change-card small{color:#64748b}.change-card strong{display:block;font-size:1.15rem;margin:.25rem 0}.decision{padding:1rem 1.2rem;border-radius:12px;color:#fff;font-size:1.25rem;font-weight:800;margin:.7rem 0}.ready{background:#166534}.blocked{background:#b42318}.applied{background:#1d4ed8}.nodata{background:#64748b}.summary{padding:1rem 1.1rem;border:1px solid #dbe3ee;border-radius:12px;background:#f8fafc;min-height:105px;margin-bottom:.8rem}.summary small{color:#64748b;display:block;margin-bottom:.35rem}.summary strong{font-size:1.06rem}.change-line{display:grid;grid-template-columns:1fr auto 1fr;gap:1rem;align-items:center;padding:1.25rem;border:1px solid #dbe3ee;border-radius:14px;background:#fff}.value-box{padding:1rem;border-radius:10px;background:#f1f5f9;text-align:center}.value-box.new{background:#e7f7ee;color:#08653d}.value-box small{display:block;color:#64748b}.value-box strong{font-size:1.7rem}.arrow{font-size:1.6rem;color:#475569}.check-card{padding:1rem;border:1px solid #dbe3ee;border-radius:12px;background:#fff;margin:.55rem 0}.check-card strong{display:block}.check-card span{color:#64748b;font-size:.9rem}.tag{display:inline-block;padding:.15rem .55rem;border-radius:999px;background:#e8efff;color:#2448c5;font-size:.75rem;font-weight:800;margin-bottom:.4rem}code{white-space:pre-wrap!important;overflow-wrap:anywhere}@media(max-width:760px){.flow,.change-line{grid-template-columns:1fr}.arrow{text-align:center;transform:rotate(90deg)}}
    .context{display:grid;grid-template-columns:1fr auto 1fr;gap:.8rem;align-items:center;margin:1rem 0}.context div{padding:1rem;border:1px solid #dbe3ee;border-radius:12px;background:#fff}.context strong{display:block}.context small{color:#64748b}.context .context-arrow{padding:0;border:0;background:transparent;color:#335cff;font-size:1.5rem}
    </style>
    """,
    unsafe_allow_html=True,
)

data = load_review_data()
decision_class = {"REVIEW READY":"ready","BLOCKED":"blocked","APPLIED AND VERIFIED":"applied","NO DATA":"nodata"}[data.decision]
decision_ja = {"REVIEW READY":"レビュー可能","BLOCKED":"適用不可","APPLIED AND VERIFIED":"適用・事後検証済み","NO DATA":"レビュー対象なし"}[data.decision]

st.markdown('<div class="eyebrow">Human review workspace</div>', unsafe_allow_html=True)
st.title("Workato Recipe Change Review")
st.markdown('<div class="intro">準備された変更の中からレビュー対象を選び、内容・安全性・適用後の確認作業を順番に判断する画面です。</div>', unsafe_allow_html=True)
st.markdown('<div class="context"><div><small>この画面の位置づけ</small><strong>B-003 · ブラウザレビューUI</strong><small>変更を人が理解・判断するための共通機能</small></div><div class="context-arrow">→</div><div><small>今回確認する変更</small><strong>B-005 · 単一設定変更</strong><small>CSV生成設定を1項目だけ変更した実例</small></div></div>', unsafe_allow_html=True)
st.markdown('<div class="flow"><div>1. 変更を準備</div><div class="active">2. 人がレビュー</div><div>3. Workatoへ適用</div><div>4. 適用後を確認</div></div>', unsafe_allow_html=True)

st.header("レビュー対象一覧")
st.markdown('<div class="section-note">ローカルに準備された変更です。現在のHarnessでは安全のため、同時に扱う変更は1件・設定は1項目に限定しています。</div>', unsafe_allow_html=True)
if data.decision == "NO DATA":
    st.info("準備済みの変更がありません。`prepare-basic` を実行すると、ここにレビュー対象が表示されます。")
else:
    st.markdown(f'<div class="change-card"><span class="tag">B-005 · 単一設定変更</span><strong>{html.escape(data.purpose)}</strong><small>{html.escape(data.target_step)} / {html.escape(data.target_setting)} ・ 変更する設定 1件 ・ {html.escape(data.api_status)}</small></div>', unsafe_allow_html=True)

selected = st.selectbox("詳細を確認する変更", [f"B-005｜{data.target_step}の{data.target_setting}"], disabled=data.decision == "NO DATA", help="将来、複数の準備済み変更を扱う場合はここから選択します。現在は安全のため1件のみです。")

st.divider()
st.markdown('<div class="eyebrow">Selected change</div>', unsafe_allow_html=True)
st.header("選択した変更のレビュー")
st.caption(f"{selected} — B-003のブラウザレビュー機能で、B-005の具体的な変更を確認しています。")

st.subheader("1. 何を、なぜ変えるか")
left, right = st.columns(2)
for column, label, value in ((left,"変更の目的",data.purpose),(right,"利用者にとっての価値",data.user_value),(left,"変更する場所",data.target_step),(right,"変更する設定",data.target_setting)):
    column.markdown(f'<div class="summary"><small>{label}</small><strong>{html.escape(str(value))}</strong></div>', unsafe_allow_html=True)

st.subheader("2. 実際に変わる内容")
st.markdown('<div class="section-note">この変更内で値が変わる設定を示します。「変更する設定数 1」は、1つの設定だけを変更するという意味です。</div>', unsafe_allow_html=True)
st.markdown(f'<div class="change-line"><div class="value-box"><small>現在の値</small><strong>{html.escape(data.before_value)}</strong></div><div class="arrow">→</div><div class="value-box new"><small>変更後の値</small><strong>{html.escape(data.after_value)}</strong></div></div>', unsafe_allow_html=True)
st.caption(f"変更対象: {data.target_step} › {data.target_setting}　｜　変更する設定数: {data.diff_count}")

st.subheader("3. この変更を進めてよいか")
st.markdown(f'<div class="decision {decision_class}">{decision_ja}</div>', unsafe_allow_html=True)
if data.decision == "BLOCKED": st.error("機械検証がPASSではありません。Workatoへ適用しないでください。")
elif data.decision == "APPLIED AND VERIFIED": st.success("機械検証にPASSし、適用後の成果物でも主要な不変条件を確認済みです。")
elif data.decision == "REVIEW READY": st.success("機械検証にPASSしています。以下の内容を人が確認した後に適用できます。")
else: st.info("判断に必要な成果物がありません。")
st.caption("この判定は既存validationと成果物の状態を表示したものです。UI独自の判断ではありません。")

with st.expander("機械検証の内訳を見る"):
    icons={"VERIFIED":"🟢","CHANGED":"🟠","NOT VERIFIED":"🔴","NOT APPLICABLE":"⚪"}
    st.dataframe([{"検証したこと":n,"結果":f"{icons[s]} {s}"} for n,s in data.safety_checks],width="stretch",hide_index=True)
    st.caption("VERIFIEDは検証済み、NOT APPLICABLEは現在の工程ではまだ確認対象外です。")

st.subheader("4. 適用後に、人がWorkatoで確認すること")
st.markdown('<div class="section-note">変更内容そのものではなく、適用結果が意図どおりかをWorkato画面で最終確認するチェックリストです。</div>', unsafe_allow_html=True)
checks=(("レシピの概要画面","レシピが停止中のまま","意図しない実行を防ぐため"),(data.target_step,f"{data.target_setting} が {data.after_value}","依頼した変更が反映されたことを確認するため"),(data.target_step,"列mappingとdelimiterが変更前と同じ","対象外のCSV設定が変わっていないことを確認するため"),("レシピの概要・接続設定","名前、配置先、接続が変更前と同じ","レシピの管理情報と接続先を維持するため"))
for i,(where,what,why) in enumerate(checks,1):
    st.markdown(f'<div class="check-card"><span class="tag">確認 {i}</span><strong>{html.escape(what)}</strong><span>見る場所: {html.escape(where)}<br>理由: {html.escape(why)}</span></div>', unsafe_allow_html=True)

st.subheader("5. 問題があった場合の戻し方")
r1,r2=st.columns(2); r1.metric("変更後の値",data.after_value); r2.metric("戻す値",data.rollback_value)
st.warning("自動rollbackはありません。戻す場合も、この値を使って新しい変更として prepare → review → apply を通してください。")

with st.expander("技術証跡を見る（トラブルシュート向け）"):
    st.caption("ID、URL、接続・ユーザー情報、絶対パスはマスクします。安全に表示できない成果物は存在状態だけを表示します。")
    for name,content in data.evidence.items():
        with st.expander(name): st.code(content,language="json" if name in {"before","result","after","change profile"} else "markdown")

with st.expander("操作コマンドを見る"):
    st.code("\n".join(("pwsh scripts/workato-ai.ps1 status","pwsh scripts/workato-ai.ps1 prepare-basic","streamlit run app/review_app.py","pwsh scripts/workato-ai.ps1 apply-basic")),language="powershell")
    st.caption("この画面はread-onlyです。API通信やWorkato操作は行いません。")