# app.py
# Run: streamlit run app.py
#
# Questionnaire / Quest style:
# ✅ NO sidebar
# ✅ Page 1: Fill details (name)
# ✅ Then each challenge is its own page with a locked Next button
# ✅ Final page: "Will you be my Valentine?" with teleporting NO
# ✅ Celebration page with certificate + date plan

import streamlit as st
import random
from datetime import date

st.set_page_config(page_title="Valentine Quest 💘", page_icon="💘", layout="centered")

# -------------------------
# ✅ CUSTOMIZE HERE
# -------------------------
YOUR_NAME = "Luke"
HER_NAME_DEFAULT = "Baby"

INTRO_TEXT = (
    "I made a tiny questionnaire quest just for you 😄💗\n\n"
    "Fill up your details first, then you’ll unlock the challenges.\n"
    "After you finish each challenge, click **Next** to go to the next page."
)

QUIZ = [
    {
        "q": "What’s my favorite way to spend time with you?",
        "choices": ["Watching movies", "Eating together", "Talking for hours", "All of the above"],
        "answer": "All of the above",
    },
    {
        "q": "Pick the most correct statement 😌",
        "choices": ["You’re cute", "You’re gorgeous", "You’re my peace", "All of them (obviously)"],
        "answer": "All of them (obviously)",
    },
    {
        "q": "What do I want to do with you this Valentine’s?",
        "choices": ["Date", "Food", "Photos", "Everything + make memories"],
        "answer": "Everything + make memories",
    },
]

DARES = [
    "Type 3 things you love about us 💗",
    "Describe your best memory with me in 1–2 sentences 🥺",
    "Give me a cute nickname for me right now 😄",
    "Type one thing you’re excited to do together soon ✨",
]

SECRET_MESSAGE = (
    "Secret unlocked 🔐✨\n\n"
    "You’re genuinely my favorite person. You make everything feel lighter, calmer, and better. 💗"
)

DATE_IDEAS = ["Dinner date 🍝", "Movie night 🎬", "Coffee + long talk ☕", "Walk + photos 📸", "Cozy stay-in 🧸"]

# Teleport placements for "NO" button
NO_POSITIONS = [
    (1, 5, 1),
    (2, 4, 1),
    (4, 2, 1),
    (5, 1, 1),
    (1, 1, 5),
    (5, 1, 1),
]

# Steps: first page = details, then 1 challenge per page
STEPS = [
    "details",
    "quiz_1",
    "quiz_2",
    "quiz_3",
    "love_meter",
    "dare",
    "secret",
    "big_question",
    "celebration",
]


# -------------------------
# Session State
# -------------------------
def init_state():
    defaults = {
        "step": "details",
        "her_name": HER_NAME_DEFAULT,

        # quiz state
        "quiz_answers": {},            # {1: "...", 2: "...", 3: "..."}
        "quiz_submitted": {1: False, 2: False, 3: False},
        "quiz_score": 0,

        # love meter state
        "love_value": 100,
        "love_locked": False,

        # dare state
        "dare_prompt": random.choice(DARES),
        "dare_response": "",
        "dare_done": False,

        # secret
        "secret_unlocked": False,

        # NO button behavior
        "no_clicks": 0,
        "no_position": 0,

        # celebration
        "picked_plan": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()

# -------------------------
# Styling
# -------------------------
st.markdown(
    """
<style>
.card {
  padding: 18px;
  border-radius: 18px;
  border: 1px solid rgba(255,255,255,0.12);
  background: rgba(255,255,255,0.04);
}
.big-title {
  font-size: 44px;
  font-weight: 900;
  line-height: 1.05;
}
.small {
  font-size: 14px;
  opacity: 0.85;
}
.progress {
  font-size: 13px;
  opacity: 0.75;
}
hr { opacity: 0.25; }
</style>
""",
    unsafe_allow_html=True,
)

# -------------------------
# Helpers
# -------------------------
def set_step(step: str):
    st.session_state.step = step
    st.rerun()


def step_index(step: str) -> int:
    try:
        return STEPS.index(step)
    except ValueError:
        return 0


def next_step():
    i = step_index(st.session_state.step)
    if i < len(STEPS) - 1:
        set_step(STEPS[i + 1])


def prev_step():
    i = step_index(st.session_state.step)
    if i > 0:
        set_step(STEPS[i - 1])


def card(text: str):
    st.markdown(f'<div class="card">{text}</div>', unsafe_allow_html=True)


def recompute_quiz_score():
    score = 0
    for i, item in enumerate(QUIZ, start=1):
        ans = st.session_state.quiz_answers.get(i)
        if ans == item["answer"]:
            score += 1
    st.session_state.quiz_score = score
    st.session_state.secret_unlocked = score >= 2


def header():
    st.markdown(f'<div class="big-title">Hi {st.session_state.her_name} 💗</div>', unsafe_allow_html=True)
    st.markdown('<div class="small">💘 💞 💖 💝 💗</div>', unsafe_allow_html=True)

    # progress: exclude celebration from count so it's not "spoiled"
    total = len(STEPS) - 1
    current = min(step_index(st.session_state.step) + 1, total)
    st.markdown(f'<div class="progress">Progress: Step {current} / {total}</div>', unsafe_allow_html=True)
    st.write("")


def nav_buttons(show_back=True, can_next=True, next_label="Next ➡️", back_label="⬅️ Back"):
    cols = st.columns([1, 1, 2])
    with cols[0]:
        if show_back and st.button(back_label, use_container_width=True):
            prev_step()
    with cols[2]:
        if st.button(next_label, use_container_width=True, disabled=not can_next):
            next_step()


def no_button_behavior():
    st.session_state.no_clicks += 1
    st.session_state.no_position = random.randint(0, len(NO_POSITIONS) - 1)

    if st.session_state.no_clicks == 1:
        st.toast("Are you sure? 🤨", icon="🤨")
    elif st.session_state.no_clicks == 2:
        st.toast("Okay… I’ll ask nicer 😅💗", icon="💗")
    else:
        st.toast("I’m taking that as a YES 😌💘", icon="💘")
        set_step("celebration")

    st.rerun()


# -------------------------
# Render current "page"
# -------------------------
header()
recompute_quiz_score()

step = st.session_state.step

# 1) DETAILS PAGE (first page)
if step == "details":
    card(
        f"🎀 <b>Welcome!</b><br/>"
        f"<span class='small'>{INTRO_TEXT.replace(chr(10), '<br/>')}</span>"
    )
    st.write("")

    st.markdown("### Fill up your details ✍️")
    name = st.text_input("Your name (or nickname)", value=st.session_state.her_name, key="details_name")
    st.session_state.her_name = name.strip() if name.strip() else HER_NAME_DEFAULT

    st.write("")
    card("<b>Ready?</b><br/><span class='small'>Click Next to start the first challenge 😄</span>")
    st.write("")
    nav_buttons(show_back=False, can_next=True, next_label="Next ➡️")

# 2-4) QUIZ PAGES (one question per page, Next locked until Submit)
elif step in ["quiz_1", "quiz_2", "quiz_3"]:
    q_idx = int(step.split("_")[1])
    item = QUIZ[q_idx - 1]

    card(f"🧠 <b>Challenge: Quiz {q_idx} / 3</b><br/><span class='small'>{item['q']}</span>")
    st.write("")

    # Answer selection
    existing = st.session_state.quiz_answers.get(q_idx)
    default_choice = existing if existing in item["choices"] else item["choices"][0]
    ans = st.radio(
        "Pick one:",
        item["choices"],
        index=item["choices"].index(default_choice),
        key=f"quiz_radio_{q_idx}",
    )
    st.session_state.quiz_answers[q_idx] = ans

    st.write("")
    submitted = st.session_state.quiz_submitted.get(q_idx, False)

    # Submit button - locks in and enables Next
    if not submitted:
        if st.button("Submit ✅", use_container_width=True):
            st.session_state.quiz_submitted[q_idx] = True
            recompute_quiz_score()
            st.rerun()
        st.caption("Submit first to unlock Next 🙂")
    else:
        # Feedback after submit
        if ans == item["answer"]:
            st.success("Correct 😄💗")
        else:
            st.info("No worries 😄 (still cute)")

    st.write("")
    nav_buttons(show_back=True, can_next=submitted)

# 5) LOVE METER (Next locked until Lock it in)
elif step == "love_meter":
    card("💘 <b>Challenge: Love Meter</b><br/><span class='small'>Lock your answer to continue 😌</span>")
    st.write("")

    st.session_state.love_value = st.slider("How much do you love me?", 0, 100, st.session_state.love_value, key="love_slider")

    st.write("")
    if not st.session_state.love_locked:
        if st.button("Lock it in 🔒", use_container_width=True):
            st.session_state.love_locked = True
            st.rerun()
        st.caption("Lock it in to unlock Next 🙂")
    else:
        v = st.session_state.love_value
        if v < 50:
            st.warning("Hmm… suspicious 🤨 But okay I still choose you 😄")
        elif v < 90:
            st.info("That’s cute… but I know it’s actually 100 😌💗")
        else:
            st.success("Correct answer 😌💘")

    st.write("")
    nav_buttons(show_back=True, can_next=st.session_state.love_locked)

# 6) DARE (Next locked until Done)
elif step == "dare":
    card("🎯 <b>Challenge: Tiny Dare</b><br/><span class='small'>Complete it to continue 😄</span>")
    st.write("")

    st.markdown(f"**Dare:** {st.session_state.dare_prompt}")
    st.session_state.dare_response = st.text_area(
        "Your response",
        value=st.session_state.dare_response,
        placeholder="Type here…",
        height=120,
        key="dare_textarea",
    )

    cols = st.columns([1, 1])
    with cols[0]:
        if st.button("New dare 🔄", use_container_width=True):
            st.session_state.dare_prompt = random.choice(DARES)
            st.rerun()
    with cols[1]:
        if not st.session_state.dare_done:
            if st.button("Done ✅", use_container_width=True):
                if st.session_state.dare_response.strip():
                    st.session_state.dare_done = True
                    st.rerun()
                else:
                    st.warning("Type something first 😄")

    if st.session_state.dare_done:
        st.success("Completed! 😄💗")
    else:
        st.caption("Finish the dare to unlock Next 🙂")

    st.write("")
    nav_buttons(show_back=True, can_next=st.session_state.dare_done)

# 7) SECRET (always can Next)
elif step == "secret":
    recompute_quiz_score()

    if st.session_state.secret_unlocked:
        card(f"🔐 <b>Secret Unlocked</b><br/><span class='small'>{SECRET_MESSAGE.replace(chr(10), '<br/>')}</span>")
    else:
        card(
            "🔒 <b>Secret Locked</b><br/>"
            "<span class='small'>Get at least 2/3 quiz answers correct to unlock 😄</span>"
        )
        st.info(f"Current score: {st.session_state.quiz_score}/3")

    st.write("")
    nav_buttons(show_back=True, can_next=True, next_label="Next ➡️")

# 8) BIG QUESTION (No Next, only Yes/No)
elif step == "big_question":
    card("💌 <b>The Big Question</b><br/><span class='small'>No pressure… (okay maybe tiny pressure 😄)</span>")
    st.write("")
    st.markdown("## Will you be my Valentine? 💘")
    st.write("")

    if st.button("YES 💘", use_container_width=True):
        set_step("celebration")

    st.write("")

    left, mid, right = NO_POSITIONS[st.session_state.no_position]
    cols = st.columns([left, mid, right])
    with cols[1]:
        if st.button("NO 😅", use_container_width=True):
            no_button_behavior()

    if st.session_state.no_clicks == 0:
        st.caption("If you click NO… it might get shy and move 🙈")
    elif st.session_state.no_clicks == 1:
        st.caption("Wait… you really tried 😭")
    elif st.session_state.no_clicks == 2:
        st.caption("Okay okay… last chance 😅💗")

    st.write("")
    nav_buttons(show_back=True, can_next=False, next_label="Next ➡️")

# 9) CELEBRATION
elif step == "celebration":
    st.balloons()
    card(
        f"✅ <b>Valentine Certificate</b><br/>"
        f"<span class='small'>This certifies that <b>{st.session_state.her_name}</b> has officially agreed to be "
        f"<b>{YOUR_NAME}</b>'s Valentine 💗</span><br/><br/>"
        f"<span class='small'><b>Date:</b> {date.today().isoformat()}</span>"
    )

    st.write("")
    if st.session_state.dare_response.strip():
        st.markdown("### A little note 🥺")
        card(
            "I read what you wrote and it made me smile. 💗<br/>"
            "Thank you for being you. I’m so excited to make more memories with you.</br>"
            "I love you. 😘"
        )

    st.write("")
    st.markdown("### Pick our Valentine plan 🗓️")
    picked = st.radio("Choose one:", DATE_IDEAS, index=0, key="plan_pick")
    if st.button("Lock the plan 💝", use_container_width=True):
        st.session_state.picked_plan = picked
        st.toast("Locked! 😄💗", icon="💗")

    if st.session_state.picked_plan:
        st.success(f"Locked plan: **{st.session_state.picked_plan}**")

    st.write("")
    cols = st.columns([1, 1])
    with cols[0]:
        if st.button("Back to question 💌", use_container_width=True):
            set_step("big_question")
    with cols[1]:
        if st.button("Restart 🔁", use_container_width=True):
            her = st.session_state.her_name
            st.session_state.clear()
            init_state()
            st.session_state.her_name = her
            set_step("details")

else:
    set_step("details")
