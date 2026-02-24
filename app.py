import calendar
import datetime as dt
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import streamlit as st


# =========================
# 基本設定（デプロイ安定重視）
# =========================
APP_TITLE = "音声で日記（高齢者向け共有）プロトタイプ"
TZ = dt.timezone(dt.timedelta(hours=9))  # JST

MOODS = [
    ("very_good", "😊", "とても良かった", "#22C55E"),   # green
    ("ok",        "😌", "まあまあだった", "#F59E0B"),   # amber
    ("bad",       "😟", "あまり良くなかった", "#EF4444"), # red
]

CHARACTERS = [
    ("ねずみ", "🐭", "子"),
    ("うし", "🐮", "丑"),
    ("とら", "🐯", "寅"),
    ("うさぎ", "🐰", "卯"),
    ("りゅう", "🐲", "辰"),
    ("へび", "🐍", "巳"),
    ("うま", "🐴", "午"),
    ("ひつじ", "🐑", "未"),
    ("さる", "🐵", "申"),
    ("とり", "🐔", "酉"),
    ("いぬ", "🐶", "戌"),
    ("いのしし", "🐗", "亥"),
]

PHOTO_CHOICES = [
    ("photo1", "🍅 トマト（収穫）"),
    ("photo2", "🥬 畑の様子"),
    ("photo3", "🌽 とうもろこし"),
    ("photo4", "🔪 調理（まな板）"),
]


# =========================
# UI: CSS（画像トーン寄せ）
# =========================
def inject_css():
    st.markdown(
        """
<style>
/* ===== ページ全体 ===== */
html, body, [class*="css"]  {
  font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", "Hiragino Kaku Gothic ProN", "Meiryo", sans-serif;
}
[data-testid="stAppViewContainer"]{
  background:
    radial-gradient(1200px 600px at 20% 0%, rgba(59,130,246,0.12), rgba(255,255,255,0) 60%),
    radial-gradient(1000px 520px at 80% 20%, rgba(168,85,247,0.10), rgba(255,255,255,0) 62%),
    radial-gradient(1100px 680px at 50% 110%, rgba(34,197,94,0.08), rgba(255,255,255,0) 60%),
    linear-gradient(180deg, #F6FAFF 0%, #F7F7FF 55%, #F8FBFF 100%);
}
.block-container {
  max-width: 760px;
  padding-top: 1.15rem;
  padding-bottom: 2.2rem;
}

/* 見出し */
h1 { letter-spacing: .2px; }
h2, h3 { letter-spacing: .2px; }

/* ===== 共通カード ===== */
.card {
  background: rgba(255,255,255,0.92);
  border: 1px solid rgba(15,23,42,0.06);
  border-radius: 22px;
  padding: 18px 18px;
  margin: 12px 0;
  box-shadow: 0 10px 34px rgba(2,6,23,0.08);
}
.card.soft {
  background: rgba(59,130,246,0.08);
  border: 1px solid rgba(59,130,246,0.16);
  box-shadow: 0 10px 30px rgba(2,6,23,0.06);
}
.card.notice {
  background: rgba(250,204,21,0.10);
  border: 1px solid rgba(250,204,21,0.28);
}

.center { text-align: center; }
.muted  { color: rgba(15,23,42,0.56); font-size: 13px; line-height: 1.35; }
.title  { font-size: 20px; font-weight: 850; margin-bottom: 6px; color: rgba(15,23,42,0.92); }
.big    { font-size: 28px; font-weight: 900; color: rgba(15,23,42,0.92); }

.badge {
  display:inline-flex;
  align-items:center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 12px;
  background: rgba(15,23,42,0.04);
  border: 1px solid rgba(15,23,42,0.06);
}

/* ===== アバター ===== */
.avatar-wrap {
  width: 150px; height: 150px;
  border-radius: 999px;
  margin: 4px auto 8px auto;
  background:
    radial-gradient(circle at 30% 30%, rgba(255,255,255,0.96), rgba(221,214,254,0.88)),
    radial-gradient(circle at 70% 80%, rgba(191,219,254,0.60), rgba(255,255,255,0));
  box-shadow: 0 18px 42px rgba(2,6,23,0.14);
  display: flex; align-items: center; justify-content: center;
  position: relative;
  border: 1px solid rgba(15,23,42,0.05);
}
.avatar-lv {
  position: absolute; right: 8px; bottom: 8px;
  width: 34px; height: 34px;
  border-radius: 999px;
  background: #FBBF24;
  display:flex; align-items:center; justify-content:center;
  font-weight: 900;
  border: 3px solid rgba(255,255,255,0.92);
  color: rgba(15,23,42,0.92);
}

/* ===== 疑似マイク ===== */
.mic {
  width: 96px; height: 96px;
  border-radius: 999px;
  margin: 10px auto 12px auto;
  background: radial-gradient(circle at 30% 30%, #ff8bb0, #e11d48);
  display:flex; align-items:center; justify-content:center;
  box-shadow: 0 18px 44px rgba(225,29,72,0.26);
  color: white;
  font-size: 38px;
  user-select: none;
}

/* ===== Streamlitボタンのサイズ感（高齢者向け：大きく） ===== */
.stButton > button {
  border-radius: 16px !important;
  padding: 0.9rem 1.05rem !important;
  font-weight: 800 !important;
  font-size: 16px !important;
  min-height: 56px !important;
}
.stButton > button[kind="primary"]{
  box-shadow: 0 14px 34px rgba(37,99,235,0.22);
}
.stButton > button:disabled{
  opacity: 0.55;
  filter: grayscale(20%);
}

/* トグルをカードっぽく */
[data-testid="stToggleButton"]{
  border-radius: 16px;
}

/* テキストエリア */
textarea {
  border-radius: 16px !important;
  font-size: 16px !important;
  line-height: 1.55 !important;
}

/* ===== カレンダーのボタン（小さめに） ===== */
.calbtn .stButton > button{
  min-height: 44px !important;
  padding: 0.55rem 0.65rem !important;
  font-size: 14px !important;
  border-radius: 14px !important;
  font-weight: 800 !important;
}
</style>
        """,
        unsafe_allow_html=True,
    )


# =========================
# 状態管理
# =========================
@dataclass
class DiaryEntry:
    date: dt.date
    title: str
    place: str
    photo_key: str
    mood_key: str
    mood_text: str
    mood_emoji: str
    main_text: str
    extra_text: str
    share_web: bool
    share_family: bool
    share_community: bool
    hearts: int
    goods: int
    comments: int


PAGES = [
    "character",
    "photo",
    "mood",
    "main_input",
    "ask_more",
    "extra_input",
    "summary",
    "share",
    "calendar",
]


def init_state():
    st.session_state.setdefault("page", "character")

    today = dt.datetime.now(TZ).date()
    st.session_state.setdefault("today", today)

    # 入力状態
    st.session_state.setdefault("character_key", None)
    st.session_state.setdefault("photo_key", None)
    st.session_state.setdefault("mood_key", None)
    st.session_state.setdefault("main_text", "")
    st.session_state.setdefault("extra_text", "")
    st.session_state.setdefault("wants_more", None)

    # 共有設定
    st.session_state.setdefault("share_web", True)
    st.session_state.setdefault("share_family", False)
    st.session_state.setdefault("share_community", False)

    # アバター成長
    st.session_state.setdefault("level", 0)

    # 日記データ（セッション内）
    st.session_state.setdefault("entries", [])  # List[DiaryEntry]

    # カレンダー表示月
    st.session_state.setdefault("cal_year", today.year)
    st.session_state.setdefault("cal_month", today.month)

    # ★重要：summaryの自動保存がrerunで多重実行されるのを防ぐ
    st.session_state.setdefault("summary_saved_date", None)  # dt.date or None


def goto(page: str):
    st.session_state.page = page


def back():
    idx = PAGES.index(st.session_state.page)
    if idx > 0:
        goto(PAGES[idx - 1])


def next_page():
    idx = PAGES.index(st.session_state.page)
    if idx < len(PAGES) - 1:
        goto(PAGES[idx + 1])


def get_mood(mood_key: str) -> Tuple[str, str, str]:
    for k, emoji, label, color in MOODS:
        if k == mood_key:
            return emoji, label, color
    return "🙂", "未選択", "#9CA3AF"


def avatar_label() -> str:
    ck = st.session_state.character_key
    if not ck:
        return "🥚"
    for name, emoji, eto in CHARACTERS:
        key = f"{name}_{eto}"
        if key == ck:
            return emoji
    return "🥚"


def pseudo_voice_append(target_key: str):
    """疑似音声入力：ボタンで文章を追記"""
    mood_key = st.session_state.mood_key or "ok"
    today = st.session_state.today

    if target_key == "main_text":
        if mood_key == "very_good":
            sample = f"今日は{today.month}月{today.day}日。外に出て少し散歩をして、気分が明るくなりました。"
        elif mood_key == "bad":
            sample = f"今日は{today.month}月{today.day}日。少し疲れていて、思うように動けず気持ちが沈みました。"
        else:
            sample = f"今日は{today.month}月{today.day}日。買い物をして、家でゆっくり過ごしました。"
    else:
        sample = "どこで・誰と・何をしたかを少しだけ書くと、あとで振り返りやすいです。"

    current = st.session_state.get(target_key, "")
    current = current or ""
    if current and not current.endswith("\n"):
        current += "\n"
    st.session_state[target_key] = current + sample


def calc_growth_delta(main_text: str, extra_text: str) -> int:
    """成長（プロトタイプ）：文字数で加点"""
    m = len((main_text or "").strip())
    e = len((extra_text or "").strip())
    delta = 0
    if m >= 1:
        delta += 1
    if m >= 60:
        delta += 1
    if m >= 140:
        delta += 1
    if e >= 1:
        delta += 1
    if e >= 80:
        delta += 1
    return delta


def mood_key_is_bad(k: str) -> bool:
    return k == "bad"


# =========================
# 共通ヘッダー
# =========================
def header(title: str, subtitle: Optional[str] = None):
    c1, c2, c3 = st.columns([1.1, 6, 1.1])
    with c1:
        if st.button("← 戻る", use_container_width=True):
            back()
            st.rerun()
    with c2:
        st.markdown(f"### {title}")
        if subtitle:
            st.caption(subtitle)
    with c3:
        if st.button("🔄", help="状態リセット", use_container_width=True):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()


def avatar_panel():
    st.markdown(
        f"""
<div class="avatar-wrap">
  <div style="font-size:58px;">{avatar_label()}</div>
  <div class="avatar-lv">{int(st.session_state.level)}</div>
</div>
<div class="center muted">💗 レベル {int(st.session_state.level)}</div>
        """,
        unsafe_allow_html=True,
    )


# =========================
# ページ1：キャラクター選択
# =========================
def page_character():
    header("育てたいキャラクターをえらんでください", "あとから変更できます（チュートリアル）")
    avatar_panel()

    st.markdown(
        """
<div class="card soft">
  <div class="title">ポイント</div>
  <div class="muted">
    ・選ぶだけでOK（あとで変更できます）<br/>
    ・日記を入力するたびに、アバターが少しずつ育ちます
  </div>
</div>
        """,
        unsafe_allow_html=True,
    )

    # 3列グリッド（カード風）
    cols = st.columns(3)
    for i, (name, emoji, eto) in enumerate(CHARACTERS):
        key = f"{name}_{eto}"
        with cols[i % 3]:
            selected = (st.session_state.character_key == key)
            label = f"{emoji}  {name}（{eto}）"
            if st.button(label + (" ✅" if selected else ""), use_container_width=True, key=f"char_{key}"):
                st.session_state.character_key = key
                st.rerun()

    st.markdown("<br/>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        if st.button("キャラクターを選択しない", use_container_width=True):
            st.session_state.character_key = None
            next_page()
            st.rerun()
    with c2:
        if st.button("決定", type="primary", use_container_width=True):
            next_page()
            st.rerun()


# =========================
# ページ2：写真選択（ダミー）
# =========================
def page_photo():
    header("写真をタップして選択してください", "※プロトタイプのためダミー選択です")
    avatar_panel()

    today = st.session_state.today
    st.markdown(
        f"""
<div class="card">
  <div class="center"><span class="badge">📅 {today.strftime("%Y年%m月%d日")}</span></div>
  <div class="center title">野菜の収穫</div>
  <div class="center muted">📍 市民農園</div>
</div>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(2)
    for i, (pk, label) in enumerate(PHOTO_CHOICES):
        with cols[i % 2]:
            selected = st.session_state.photo_key == pk
            if st.button(f"{'✅ ' if selected else ''}{label}", use_container_width=True, key=f"photo_{pk}"):
                st.session_state.photo_key = pk
                st.rerun()

    disabled = st.session_state.photo_key is None
    st.button("次へ", type="primary", use_container_width=True, disabled=disabled, on_click=next_page)


# =========================
# ページ3：気分
# =========================
def page_mood():
    header("今日どうだった？", "今日の気分を選んでください")
    avatar_panel()

    st.markdown('<div class="card soft"><div class="muted">選ぶだけでOKです。あとで詳しく話すか決められます。</div></div>', unsafe_allow_html=True)

    for k, emoji, label, _color in MOODS:
        selected = st.session_state.mood_key == k
        if st.button(f"{emoji}  {label}" + (" ✅" if selected else ""), use_container_width=True, key=f"mood_{k}"):
            st.session_state.mood_key = k
            st.rerun()

    disabled = st.session_state.mood_key is None
    st.button("次へ", type="primary", use_container_width=True, disabled=disabled, on_click=next_page)


# =========================
# ページ4：メイン入力（疑似音声）
# =========================
def page_main_input():
    mood_key = st.session_state.mood_key
    mood_emoji, mood_label, _ = get_mood(mood_key) if mood_key else ("🙂", "未選択", "#9CA3AF")

    # 質問文を分岐（画像に寄せる）
    if mood_key == "bad":
        header("何が楽しくなかった？", "話すヒント：いつ・どこで・誰と・何を・なぜ・どのように")
    else:
        header("今日は何がたのしかった？", "話すヒント：いつ・どこで・誰と・何を・なぜ・どのように")

    avatar_panel()

    st.markdown(
        f"""
<div class="card">
  <div class="muted">今日の気分</div>
  <div class="title">{mood_emoji} {mood_label}</div>
  <div class="muted">🔒 回答の秘密は担保されます（プロトタイプ）</div>
</div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="mic">🎙️</div>', unsafe_allow_html=True)

    c1, c2 = st.columns([1, 1])
    with c1:
        if st.button("マイクボタンをタップして録音開始（疑似）", use_container_width=True):
            pseudo_voice_append("main_text")
            st.rerun()
    with c2:
        if st.button("入力をクリア", use_container_width=True):
            st.session_state.main_text = ""
            st.rerun()

    st.markdown('<div class="muted">または、こちらに直接入力できます：</div>', unsafe_allow_html=True)
    st.session_state.main_text = st.text_area(
        "音声で話すか、ここに文字を入力してください…",
        value=st.session_state.main_text,
        height=170,
        label_visibility="collapsed",
    )

    disabled = len((st.session_state.main_text or "").strip()) == 0
    st.button("次へ", type="primary", use_container_width=True, disabled=disabled, on_click=next_page)


# =========================
# ページ5：もう少し詳しく？
# =========================
def page_ask_more():
    header("もう少し詳しく話す？", "もう少し詳しくお話しいただくと、より思い出深い日記になります。")
    avatar_panel()

    st.markdown(
        """
<div class="card soft center">
  <div class="muted">💡 詳しく話すと、アバターがさらに成長します！</div>
</div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        if st.button("はい、話します", type="primary", use_container_width=True):
            st.session_state.wants_more = True
            goto("extra_input")
            st.rerun()
    with c2:
        if st.button("いいえ、次へ進みます", use_container_width=True):
            st.session_state.wants_more = False
            goto("summary")
            st.rerun()


# =========================
# ページ6：追加入力（疑似音声）
# =========================
def page_extra_input():
    header("もう少し詳しく教えてください", "話すヒント：いつ・どこで・誰と・何を・なぜ・どのように")
    avatar_panel()

    st.markdown('<div class="mic">🎙️</div>', unsafe_allow_html=True)

    c1, c2 = st.columns([1, 1])
    with c1:
        if st.button("マイクボタンをタップして録音開始（疑似）", use_container_width=True):
            pseudo_voice_append("extra_text")
            st.rerun()
    with c2:
        if st.button("入力をクリア", use_container_width=True):
            st.session_state.extra_text = ""
            st.rerun()

    st.markdown('<div class="muted">または、こちらに直接入力できます：</div>', unsafe_allow_html=True)
    st.session_state.extra_text = st.text_area(
        "追加の内容を入力してください…",
        value=st.session_state.extra_text,
        height=170,
        label_visibility="collapsed",
    )

    disabled = len((st.session_state.extra_text or "").strip()) == 0
    st.button("次へ", type="primary", use_container_width=True, disabled=disabled, on_click=lambda: goto("summary"))


# =========================
# ページ7：今日の日記（まとめ）※多重保存防止
# =========================
def page_summary():
    header("今日の日記", "入力内容をまとめて表示します")
    avatar_panel()

    # 必須の状態チェック（状態不整合対策）
    if not st.session_state.photo_key:
        st.warning("写真が未選択です。前の画面に戻ります。")
        goto("photo")
        st.rerun()
    if not st.session_state.mood_key:
        st.warning("気分が未選択です。前の画面に戻ります。")
        goto("mood")
        st.rerun()

    today = st.session_state.today
    mood_emoji, mood_label, mood_color = get_mood(st.session_state.mood_key)
    photo_label = dict(PHOTO_CHOICES).get(st.session_state.photo_key, "（写真）")
    main_text = (st.session_state.main_text or "").strip()
    extra_text = (st.session_state.extra_text or "").strip()

    # エントリーを作る
    hearts = 0 if mood_key_is_bad(st.session_state.mood_key) else 1
    goods = 1
    comments = 0

    entry = DiaryEntry(
        date=today,
        title="野菜の収穫（例）",
        place="市民農園（例）",
        photo_key=st.session_state.photo_key,
        mood_key=st.session_state.mood_key,
        mood_text=mood_label,
        mood_emoji=mood_emoji,
        main_text=main_text,
        extra_text=extra_text,
        share_web=bool(st.session_state.share_web),
        share_family=bool(st.session_state.share_family),
        share_community=bool(st.session_state.share_community),
        hearts=hearts,
        goods=goods,
        comments=comments,
    )

    # ★重要：Summaryに入ったタイミングで “一度だけ” 保存・成長させる
    if st.session_state.summary_saved_date != today:
        entries: List[DiaryEntry] = st.session_state.entries
        existing_idx = next((i for i, e in enumerate(entries) if e.date == today), None)

        delta = calc_growth_delta(main_text, extra_text)

        if existing_idx is None:
            entries.append(entry)
            st.session_state.level = int(st.session_state.level) + int(delta)
        else:
            entries[existing_idx] = entry
            # 上書き時は控えめ加算（暴騰防止）
            st.session_state.level = int(st.session_state.level) + max(0, int(delta) - 1)

        st.session_state.summary_saved_date = today

    # 表示
    st.markdown(
        f"""
<div class="card center">
  <span class="badge">📅 {today.strftime("%Y年%m月%d日")}</span>
  <div class="title" style="margin-top:8px;">{entry.title}</div>
  <div class="muted">📍 {entry.place}</div>
</div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns([1.1, 1])
    with c1:
        st.markdown(
            f"""
<div class="card">
  <div class="muted">写真</div>
  <div class="big">{photo_label}</div>
  <div class="muted">※プロトタイプのためダミーです</div>
</div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
<div class="card" style="border-left: 10px solid {mood_color};">
  <div class="muted">気分</div>
  <div class="title">1 {entry.mood_emoji} {entry.mood_text}</div>
  <div class="muted">{escape_html(entry.main_text)[:140]}{'…' if len(entry.main_text) > 140 else ''}</div>
</div>
            """,
            unsafe_allow_html=True,
        )

    if entry.extra_text:
        st.markdown(
            f"""
<div class="card" style="border-left: 10px solid #7C3AED;">
  <div class="muted">3 💭 追加の思い出</div>
  <div>{escape_html(entry.extra_text).replace("\\n","<br/>")}</div>
</div>
            """,
            unsafe_allow_html=True,
        )

    st.button("次へ", type="primary", use_container_width=True, on_click=lambda: goto("share"))


# =========================
# ページ8：共有設定
# =========================
def page_share():
    header("共有設定", "日記を共有する範囲を選んでください")
    avatar_panel()

    st.markdown(
        """
<div class="card notice">
  <div class="title">🔒 プライバシーについて</div>
  <div class="muted">
    選択した範囲にのみ日記が共有されます。回答内容の秘密は担保されます（プロトタイプ）。
  </div>
</div>
        """,
        unsafe_allow_html=True,
    )

    st.session_state.share_web = st.toggle("🖼️ WEBアルバムに残す（保存します）", value=bool(st.session_state.share_web))
    st.session_state.share_family = st.toggle("👪 家族にシェアする（シェアします）", value=bool(st.session_state.share_family))
    st.session_state.share_community = st.toggle("🏘️ コミュニティにシェアする（シェアしません）", value=bool(st.session_state.share_community))

    enabled = bool(st.session_state.share_web or st.session_state.share_family or st.session_state.share_community)

    st.button(
        "決定",
        type="primary",
        use_container_width=True,
        disabled=not enabled,
        on_click=lambda: goto("calendar"),
    )
    if not enabled:
        st.info("どれか1つ以上をONにすると「決定」が押せます。")


# =========================
# ページ9：振り返り（カレンダー）
# =========================
def page_calendar():
    header("振り返り", "色のついた日付をタップすると、その日の思い出を振り返れます")
    avatar_panel()

    y = int(st.session_state.cal_year)
    m = int(st.session_state.cal_month)

    # 月移動
    c1, c2, c3 = st.columns([1, 4, 1])
    with c1:
        if st.button("＜", use_container_width=True):
            prev = dt.date(y, m, 1) - dt.timedelta(days=1)
            st.session_state.cal_year, st.session_state.cal_month = prev.year, prev.month
            st.rerun()
    with c2:
        st.markdown(
            f"""
<div class="card soft center">
  <span class="badge">📅 {y}年 {m}月</span>
  <span class="badge">今日</span>
</div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        if st.button("＞", use_container_width=True):
            if m == 12:
                st.session_state.cal_year, st.session_state.cal_month = y + 1, 1
            else:
                st.session_state.cal_year, st.session_state.cal_month = y, m + 1
            st.rerun()

    entries: List[DiaryEntry] = st.session_state.entries
    entry_map: Dict[dt.date, DiaryEntry] = {e.date: e for e in entries}

    # 凡例
    st.markdown(
        """
<div class="card">
  <div class="title">凡例</div>
  <div class="muted">📷 投稿数 / 💬 コメント数 / 👍 Good / 💗 ハート</div>
</div>
        """,
        unsafe_allow_html=True,
    )

    # 曜日
    header_cols = st.columns(7)
    for i, dname in enumerate(["日", "月", "火", "水", "木", "金", "土"]):
        header_cols[i].markdown(f"<div class='center muted'><b>{dname}</b></div>", unsafe_allow_html=True)

    # カレンダー本体
    cal = calendar.Calendar(firstweekday=6)
    weeks = cal.monthdatescalendar(y, m)

    st.markdown("<div class='calbtn'>", unsafe_allow_html=True)
    for w in weeks:
        cols = st.columns(7)
        for i, day in enumerate(w):
            in_month = (day.month == m)
            e = entry_map.get(day)

            # 「色のついた日付」っぽく：エントリーがある日は絵文字付き
            if e:
                label = f"{day.day}  💗"
            else:
                label = f"{day.day}"

            with cols[i]:
                if st.button(
                    label,
                    key=f"day_{day.isoformat()}",
                    use_container_width=True,
                    disabled=not in_month,
                ):
                    show_entry_panel(e)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        """
<div class="card soft center muted">
  色のついた日付をタップすると、その日の思い出を振り返れます
</div>
        """,
        unsafe_allow_html=True,
    )


def show_entry_panel(e: Optional[DiaryEntry]):
    if not e:
        st.info("この日はまだ日記がありません。")
        return

    st.markdown(
        f"""
<div class="card">
  <div class="title">{e.date.strftime("%Y年%m月%d日")} の日記</div>
  <div class="muted">📍 {escape_html(e.place)}</div>
  <div style="margin-top:10px;">
    <span class="badge">{e.mood_emoji} {escape_html(e.mood_text)}</span>
    <span class="badge">📷 1</span>
    <span class="badge">💬 {e.comments}</span>
    <span class="badge">👍 {e.goods}</span>
    <span class="badge">💗 {e.hearts}</span>
  </div>
  <div style="margin-top:14px;"><b>本文</b><br/>{escape_html(e.main_text).replace("\\n","<br/>")}</div>
  {"<div style='margin-top:10px;'><b>追加</b><br/>" + escape_html(e.extra_text).replace("\\n","<br/>") + "</div>" if e.extra_text else ""}
  <div style="margin-top:12px;" class="muted">
    共有：WEB={'ON' if e.share_web else 'OFF'} / 家族={'ON' if e.share_family else 'OFF'} / コミュニティ={'ON' if e.share_community else 'OFF'}
  </div>
</div>
        """,
        unsafe_allow_html=True,
    )


def escape_html(s: str) -> str:
    s = s or ""
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#039;")
    )


# =========================
# ルーティング
# =========================
def main():
    st.set_page_config(page_title=APP_TITLE, page_icon="🎙️", layout="centered")
    inject_css()
    init_state()

    st.markdown(f"# 🎙️ {APP_TITLE}")
    st.caption("デジタルが苦手でも、音声で“気軽に日記” → 家族へ共有。日記を書くほどアバターが育つ。")

    page = st.session_state.page

    # wants_more=Falseならextra_inputを飛ばす保険
    if page == "extra_input" and st.session_state.wants_more is False:
        goto("summary")
        st.rerun()

    if page == "character":
        page_character()
    elif page == "photo":
        page_photo()
    elif page == "mood":
        page_mood()
    elif page == "main_input":
        page_main_input()
    elif page == "ask_more":
        page_ask_more()
    elif page == "extra_input":
        page_extra_input()
    elif page == "summary":
        page_summary()
    elif page == "share":
        page_share()
    elif page == "calendar":
        page_calendar()
    else:
        goto("character")
        page_character()


if __name__ == "__main__":
    main()
