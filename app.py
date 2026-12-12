import streamlit as st
import random
import time
import re
import requests
from collections import Counter

st.set_page_config(page_title="ExamBuddy AI by MindLoop", page_icon="📚")
st.title("ExamBuddy AI 📚")
st.markdown("### by MindLoop | Made by a Class 10 Student for Every Student")
st.write("**80-20 Rule:** 80% Questions come from 20% Topics.")
st.markdown("---")

try:
    import fitz
    HAS_PDF = True
except:
    HAS_PDF = False

ALL_TOPICS_DB = [
    "Light", "Reflection", "Electricity", "Chemical Reactions", "Human Eye", "Metals", "Non-Metals",
    "Life Processes", "Motion", "Carbon Compounds", "Real Numbers", "Quadratic Equations",
    "Trigonometry", "Circles", "Probability", "Statistics", "Polynomials", "Triangles",
    "Journal Entries", "Ledger", "Trial Balance", "Final Accounts", "Partnership", "Cash Flow",
    "Depreciation", "Demand", "Supply", "National Income", "Money", "Banking", "Inflation",
    "Photosynthesis", "Reproduction", "Heredity", "Environment", "Cell", "Gravitation",
    "Magnetism", "Sound", "Work Energy", "Acids", "Bases", "Salts", "Periodic Table",
    "Freedom Movement", "Democracy", "Geography", "Resources", "Maps", "Nationalism",
    "Gadya", "Padya", "Vyakaran", "Nibandh", "Patra Lekhan", "Grammar", "Tenses",
    "Prose", "Poetry", "Vocabulary", "Comprehension"
]

def convert_drive_link(url):
    m = re.search(r"/d/([a-zA-Z0-9_-]+)", url)
    if m and "drive.google.com" in url:
        return f"https://drive.google.com/uc?export=download&id={m.group(1)}"
    if "docs.google.com/document" in url:
        m2 = re.search(r"/d/([a-zA-Z0-9_-]+)", url)
        if m2:
            return f"https://docs.google.com/document/d/{m2.group(1)}/export?format=txt"
    return url

def extract_text_from_link(url):
    try:
        direct_url = convert_drive_link(url)
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(direct_url, headers=headers, timeout=20)
        if res.status_code != 200:
            return "", "Could not open link. Make it Public - Anyone with link can view."
        content_type = res.headers.get("Content-Type", "")
        if "pdf" in content_type.lower() or res.content[:4] == b"%PDF":
            if not HAS_PDF:
                return "", "PDF found but PyMuPDF not installed."
            doc = fitz.open(stream=res.content, filetype="pdf")
            text = ""
            for page in doc:
                text += page.get_text() + "\n"
            return text, "PDF read successfully"
        text = re.sub(r"<[^>]+>", " ", res.text)
        return text, "Link read successfully"
    except Exception as e:
        return "", f"Error: {str(e)}"

def find_topics_in_text(text, subject_topics):
    found = []
    text_lower = text.lower()
    all_to_check = list(set(subject_topics + ALL_TOPICS_DB))
    for topic in all_to_check:
        words = topic.lower().split()
        if len(words) == 1:
            if re.search(r"\b" + re.escape(words[0]) + r"\b", text_lower):
                found.append(topic)
        else:
            if all(w in text_lower for w in words):
                found.append(topic)
            elif words[0] in text_lower and words[-1] in text_lower:
                found.append(topic)
    return found

if "auto_pyq" not in st.session_state:
    st.session_state.auto_pyq = []
if "pyq_links" not in st.session_state:
    st.session_state.pyq_links = []

# ===== SIDEBAR - AUTO PYQ =====
st.sidebar.header("🔗 AUTO PYQ Reader")
st.sidebar.write("Just paste link. App will READ it automatically.")
st.sidebar.info("Drive -> Share -> Anyone with link can view")
link_title = st.sidebar.text_input("Paper Name", placeholder="Example: GSEB 2024 Science")
link_url = st.sidebar.text_input("Paste Last Year Paper Link", placeholder="https://drive.google.com/...")
if st.sidebar.button("🔍 ANALYZE THIS LINK AUTOMATICALLY"):
    if not link_title or not link_url:
        st.sidebar.warning("Add Title + Link")
    else:
        with st.spinner("Reading your link..."):
            text, msg = extract_text_from_link(link_url)
            st.sidebar.write(msg)
            if text and len(text) > 100:
                st.session_state.auto_pyq.append({"title": link_title, "link": link_url, "text": text})
                st.session_state.pyq_links.append((link_title, link_url))
                st.sidebar.success(f"Done! Read {len(text)} characters!")
                st.sidebar.write(f"Preview: {text[:250]}...")
            else:
                st.sidebar.error("Could not read. Check: Link Public? Is it PDF / Doc?")
if st.session_state.auto_pyq:
    st.sidebar.markdown("### Saved Auto Papers:")
    for d in st.session_state.auto_pyq:
        st.sidebar.markdown(f"- [{d['title']}]({d['link']})")
    if st.sidebar.button("🗑️ Clear Auto Papers"):
        st.session_state.auto_pyq = []
        st.session_state.pyq_links = []
        st.rerun()

# ===== MODE =====
mode = st.radio("Select Mode", ["📚 Practice - 1 Subject", "📦 All Subjects - Separate 80 Marks Papers", "⏱️ Mock Test - Custom", "🎯 Auto PYQ - Most Accurate Paper"], horizontal=True)
st.markdown("---")

def get_all_subjects(board, std, stream):
    if std in ["6","7","8","9"]:
        if board == "GSEB - Gujarat":
            return ["Gujarati", "English", "Hindi", "Sanskrit", "Maths", "Science", "Social Science", "Computer"]
        elif board == "CBSE":
            return ["English", "Hindi", "Maths", "Science", "Social Science", "Sanskrit", "Computer", "Artificial Intelligence"]
        else:
            return ["English", "Hindi", "Maths", "Science", "Social Science", "Computer", "Sanskrit"]
    if std == "10":
        if board == "GSEB - Gujarat":
            return ["Gujarati", "English", "Hindi", "Sanskrit", "Maths - Standard", "Maths - Basic", "Science & Technology", "Social Science", "Computer", "Physical Education"]
        elif board == "CBSE":
            return ["English", "Hindi", "Maths", "Science", "Social Science", "Sanskrit", "Computer", "Artificial Intelligence"]
        else:
            return ["English", "Hindi", "Maths", "Science", "Social Science", "Computer", "Sanskrit"]
    if stream == "Science":
        return ["Physics", "Chemistry", "Biology", "Maths", "English", "Gujarati", "Computer"] if board == "GSEB - Gujarat" else ["Physics", "Chemistry", "Biology", "Maths", "English", "Computer Science", "Physical Education"]
    if stream == "Commerce":
        if board == "GSEB - Gujarat":
            return ["Accountancy", "Business Administration", "Economics", "Statistics", "English", "Gujarati", "Secretarial Practice", "Commercial Correspondence", "Computer"]
        elif board == "CBSE":
            return ["Accountancy", "Business Studies", "Economics", "Applied Mathematics", "English", "Informatics Practices", "Entrepreneurship", "Financial Markets Management"]
        else:
            return ["Accountancy", "Business Studies", "Economics", "Statistics", "English", "Secretarial Practice", "Entrepreneurship", "Computer"]
    return ["History", "Geography", "Political Science", "Economics", "Psychology", "Sociology", "English", "Gujarati", "Philosophy"] if board == "GSEB - Gujarat" else ["History", "Geography", "Political Science", "Economics", "Psychology", "Sociology", "English", "Philosophy", "Home Science"]

col1, col2 = st.columns(2)
with col1:
    board = st.selectbox("Board", ["GSEB - Gujarat", "CBSE", "ICSE", "Maharashtra Board", "UP Board", "MP Board", "Rajasthan Board", "Other Board"])
with col2:
    std = st.selectbox("Std", ["6","7","8","9","10","11","12"])
stream = "Science"
if std in ["11","12"]:
    stream = st.selectbox("Select Stream", ["Science", "Commerce", "Arts"])
all_subjects = get_all_subjects(board, std, stream)
subject = st.selectbox("Subject", all_subjects)
st.success(f"Selected: {board} | Std {std} | {subject}")
if st.session_state.pyq_links:
    st.markdown("### 📚 Last Year Papers:")
    for title, url in st.session_state.pyq_links:
        st.markdown(f"- [{title}]({url})")

def get_topics(subject):
    base = {
        "Gujarati": ["Gadya Paath", "Padya Kavita", "Vyakaran", "Nibandh", "Patra Lekhan", "Apathit", "Samas", "Lekhan"],
        "English": ["Reading Comprehension", "Letter Writing", "Grammar - Tenses & Voice", "Prose Lesson", "Poetry", "Supplementary Reader", "Vocabulary", "Notice & Story Writing"],
        "Hindi": ["Gadya Paath", "Padya Kavita", "Vyakaran", "Nibandh", "Patra Lekhan", "Vigyapan", "Muhavare", "Apathit"],
        "Sanskrit": ["Gadya Paath", "Padya Paath", "Vyakaran - Sandhi", "Anuvad", "Patra Lekhan", "Shloka", "Dhatu Roop", "Shabd Roop"],
        "Maths": ["Number System", "Algebra", "Geometry", "Trigonometry", "Statistics & Probability", "Mensuration", "Polynomials", "Coordinate Geometry"],
        "Maths - Standard": ["Real Numbers", "Quadratic Equations", "Trigonometry", "Circles", "Probability", "Statistics", "Polynomials", "Triangles"],
        "Maths - Basic": ["Real Numbers", "Polynomials", "Linear Equations", "Triangles", "Statistics", "Mensuration", "Probability", "Coordinate Geometry"],
        "Science": ["Light & Reflection", "Electricity", "Chemical Reactions", "Life Processes", "Motion & Force", "Atoms", "Environment", "Human Body"],
        "Science & Technology": ["Light - Reflection", "Electricity", "Chemical Reactions", "Human Eye", "Metals & Non-Metals", "Life Processes", "Motion", "Carbon Compounds"],
        "Social Science": ["History - Freedom Movement", "Geography - Resources", "Civics - Democracy", "Economics - Money", "Maps", "Nationalism", "People & Economy", "Contemporary Issues"],
        "Computer": ["Basics", "Programming", "Internet", "HTML / Python", "Database", "Cyber Safety", "Number System", "Practical"],
        "Physics": ["Motion", "Light", "Electricity", "Magnetism", "Gravitation", "Work Energy", "Sound", "Modern Physics"],
        "Chemistry": ["Chemical Reactions", "Acids Bases Salts", "Metals", "Carbon Compounds", "Periodic Table", "Mole Concept", "Atomic Structure", "Organic Chemistry"],
        "Biology": ["Life Processes", "Control & Coordination", "Reproduction", "Heredity", "Environment", "Cell & Tissues", "Health", "Photosynthesis"],
        "Accountancy": ["Journal Entries", "Ledger & Trial Balance", "Final Accounts", "Partnership", "Cash Flow", "Depreciation", "Bills of Exchange", "Rectification"],
        "Business Administration": ["Business Nature", "Management Functions", "Marketing", "Finance", "Human Resources", "Business Environment", "Planning & Organising", "Case Studies"],
        "Economics": ["Demand & Supply", "National Income", "Money & Banking", "Inflation", "Development", "Statistics", "Consumer Behaviour", "Budget"],
        "Statistics": ["Collection of Data", "Presentation of Data", "Measures of Central Tendency", "Correlation", "Index Numbers", "Probability", "Time Series", "Diagrams"],
        "History": ["Ancient History", "Medieval History", "Freedom Movement", "Nationalism", "World History", "Maps", "Personalities", "Source Based"],
        "Geography": ["Physical Geography", "Climate", "Resources", "Industries", "Maps", "Population", "Water", "Transport"],
    }
    return base.get(subject, [f"{subject} - Chapter 1 Important", f"{subject} - Chapter 2 Key Theory", f"{subject} - Chapter 3 Most Asked", f"{subject} - Chapter 4 Diagram Based", f"{subject} - Chapter 5 Case Study", f"{subject} - Chapter 6 Definitions", f"{subject} - Chapter 7 Numericals", f"{subject} - Chapter 8 Previous Year"])

def make_80_marks_paper(topics, gold):
    lines = []
    lines.append("Section A - MCQ (5 Questions):")
    for i in range(1, 6):
        lines.append(f"{i}. Which is correct about {random.choice(gold)}?")
    lines.append("Section B - Short Answers (5 Questions):")
    for i in range(6, 11):
        t = random.choice(gold) if random.random() < 0.8 else random.choice(topics)
        lines.append(f"{i}. Define {t} in 2-3 lines.")
    lines.append("Section C - Long Answers (3 Questions):")
    for i in range(11, 14):
        lines.append(f"{i}. Explain {random.choice(gold)} with diagram and one example.")
    lines.append("Section D - Case Study (1 Question):")
    lines.append(f"14. Read case on {random.choice(gold)} and answer.")
    return lines

# ===== MODE 1 - PRACTICE =====
if mode == "📚 Practice - 1 Subject":
    topics = get_topics(subject)
    if st.button("Generate 5 Papers 🔥", type="primary"):
        full = f"ExamBuddy | {board} Std {std} {subject}\n"
        for p in range(1, 6):
            st.markdown(f"### PAPER {p} - {subject} - Marks: 80 | Time: 3 Hours")
            full += f"\nPAPER {p} - {subject} - 80 Marks\n"
            lines = make_80_marks_paper(topics, topics[:3])
            for l in lines:
                st.write(l); full += l + "\n"
            st.markdown("---")
        st.download_button("⬇️ Download 5 Papers", full, file_name=f"ExamBuddy_{std}_{subject}.txt")

# ===== MODE 2 - ALL SUBJECTS =====
if mode == "📦 All Subjects - Separate 80 Marks Papers":
    st.subheader(f"📦 All Subjects - Std {std} - Each = Separate 80 Marks Paper")
    for s in all_subjects:
        st.write(f"• {s} - 80 Marks Separate Paper")
    if st.button("Generate ALL Subjects - 80 Marks Each 🔥", type="primary"):
        full_all = f"ExamBuddy FULL SET | {board} Std {std}\n"
        for subj in all_subjects:
            topics2 = get_topics(subj)
            st.markdown(f"## 📘 {subj} - PAPER 1 - Marks: 80 | Time: 3 Hours")
            st.write(f"🔥 GOLD: {', '.join(topics2[:3])}")
            full_all += f"\n\n===== {subj} - 80 Marks =====\n"
            lines = make_80_marks_paper(topics2, topics2[:3])
            for l in lines:
                st.write(l); full_all += l + "\n"
            st.markdown("---")
        st.success(f"Done! {len(all_subjects)} Separate 80 Marks Papers Ready!")
        st.download_button("⬇️ Download ALL - Separate 80 Marks", full_all, file_name=f"ExamBuddy_ALL_Std{std}_80Marks.txt")

# ===== MODE 3 - CUSTOM MOCK TEST =====
if mode == "⏱️ Mock Test - Custom":
    topics = get_topics(subject)
    st.subheader(f"⏱️ Mock Test - {subject} - You Choose Everything")
    st.info("Step 1: Choose questions + time. Step 2: Start. Step 3: Submit anytime, see mistakes + help.")
    if "test_started" not in st.session_state:
        st.session_state.test_started = False
    if "start_time" not in st.session_state:
        st.session_state.start_time = 0
    if "mock_qs" not in st.session_state:
        st.session_state.mock_qs = []
    if "test_result" not in st.session_state:
        st.session_state.test_result = None
    if "test_settings" not in st.session_state:
        st.session_state.test_settings = {}

    if not st.session_state.test_started and st.session_state.test_result is None:
        st.markdown("### ⚙️ Customize Your Test")
        num_q = st.selectbox("1. How many questions do you want?", [5, 10, 15, 20, 30, 50], index=3)
        st.write(f"You selected: **{num_q} Questions**")
        time_choice = st.radio("2. Do you want a Time Limit?", ["⏱️ Yes, I want Time Limit", "♾️ No, No Time Limit - I want to take my time"])
        minutes = 0
        if time_choice == "⏱️ Yes, I want Time Limit":
            minutes = st.selectbox("3. How much time do you want?", [5, 10, 15, 30, 45, 60, 90, 120], index=2, format_func=lambda x: f"{x} Minutes")
            st.write(f"Time Limit: **{minutes} Minutes** for {num_q} Questions")
            st.write(f"That is about **{minutes*60//num_q} seconds per question**")
        else:
            st.success("No Time Limit Mode: Take as much time as you want. No timer, no pressure.")
            minutes = 0
        st.markdown("---")
        st.write(f"**Your Test Summary:** {num_q} Questions | {'Time Limit: ' + str(minutes) + ' min' if minutes > 0 else 'No Time Limit'} | Subject: {subject}")
        if st.button("▶️ START TEST", type="primary"):
            st.session_state.test_started = True
            st.session_state.start_time = time.time()
            st.session_state.test_settings = {"num_q": num_q, "minutes": minutes, "has_timer": minutes > 0}
            qs = []
            for i in range(1, num_q + 1):
                topic = random.choice(topics)
                correct_text = f"Correct concept of {topic}"
                options = [f"Correct concept of {topic}", f"Wrong idea about {topic}", f"Opposite of {topic}", f"Unrelated to {topic}"]
                random.shuffle(options)
                qs.append({"q": f"Q{i}. What is the correct concept of {topic}?", "topic": topic, "options": options, "correct": correct_text, "explanation": f"{topic} is important. Remember: Focus on definition + 1 example + diagram of {topic}. This topic came in PYQ many times."})
            st.session_state.mock_qs = qs
            st.rerun()

    if st.session_state.test_started:
        settings = st.session_state.test_settings
        num_q = settings["num_q"]; minutes = settings["minutes"]; has_timer = settings["has_timer"]
        elapsed = int(time.time() - st.session_state.start_time)
        if has_timer:
            remaining = max(0, minutes*60 - elapsed)
            st.warning(f"⏰ Time Left: {remaining//60:02d}:{remaining%60:02d} | Elapsed: {elapsed//60}:{elapsed%60:02d} | Total: {minutes} min")
            st.progress(remaining / (minutes*60))
        else:
            st.success(f"♾️ No Time Limit Mode | Elapsed: {elapsed//60} min {elapsed%60} sec | Take your time, no pressure")
            remaining = 999999
        c1, c2, c3 = st.columns(3)
        with c1:
            end_now = st.button("🛑 END TEST NOW", type="primary")
        with c2:
            refresh = st.button("🔃 Refresh Timer")
        with c3:
            give_up = st.button("❌ Cancel Test")
        if give_up:
            st.session_state.test_started = False; st.session_state.mock_qs = []; st.rerun()
        if refresh:
            st.rerun()
        st.write(f"Total Questions: **{num_q}** | Subject: **{subject}**")
        answers = []
        for idx, item in enumerate(st.session_state.mock_qs):
            ans = st.radio(item["q"], item["options"], key=f"mq2_{idx}", index=None)
            answers.append(ans)
        submit_bottom = st.button("✅ SUBMIT & SEE MISTAKES", type="primary")
        auto_submit = has_timer and remaining == 0
        if end_now or submit_bottom or auto_submit:
            if auto_submit:
                st.error("⏰ Time Up! Auto Submitted.")
            score = 0; mistakes = []; topic_score = {}; topic_total = {}
            for idx, item in enumerate(st.session_state.mock_qs):
                user_ans = answers[idx]; topic = item["topic"]
                topic_total[topic] = topic_total.get(topic, 0) + 1
                if user_ans == item["correct"]:
                    score += 1; topic_score[topic] = topic_score.get(topic, 0) + 1
                else:
                    mistakes.append({"q": item["q"], "topic": topic, "your_ans": user_ans if user_ans else "Not Attempted", "correct": item["correct"], "explanation": item["explanation"]})
            attempted = sum(1 for a in answers if a is not None)
            st.session_state.test_result = {"score": score, "total": num_q, "attempted": attempted, "elapsed": elapsed, "mistakes": mistakes, "topic_score": topic_score, "topic_total": topic_total, "has_timer": has_timer, "minutes": minutes}
            st.session_state.test_started = False
            st.rerun()

    if st.session_state.test_result is not None:
        r = st.session_state.test_result
        score = r["score"]; total = r["total"]; attempted = r["attempted"]; elapsed = r["elapsed"]; mistakes = r["mistakes"]; topic_score = r["topic_score"]; topic_total = r["topic_total"]
        st.success("🎉 Test Finished!")
        st.markdown(f"## 📊 Your Result - {subject}")
        col_a, col_b, col_c, col_d = st.columns(4)
        with col_a:
            st.metric("Score", f"{score} / {total}")
        with col_b:
            st.metric("Attempted", f"{attempted} / {total}")
        with col_c:
            accuracy = int((score / attempted * 100)) if attempted > 0 else 0
            st.metric("Accuracy", f"{accuracy}%")
        with col_d:
            st.metric("Time Used", f"{elapsed//60} min {elapsed%60} sec")
        if r["has_timer"]:
            st.write(f"Time Limit was: {r['minutes']} min | You used: {elapsed//60} min {elapsed%60} sec")
        else:
            st.write(f"No Time Limit Mode | You used: {elapsed//60} min {elapsed%60} sec")
        if score == total:
            st.balloons(); st.write("🔥 Perfect! 100% - You are Exam Ready!")
        elif score >= total * 0.8:
            st.balloons(); st.write("🔥 Excellent! You are Exam Ready!")
        elif score >= total * 0.5:
            st.write("👍 Good! But you have some mistakes. See below.")
        else:
            st.write("📚 Don't worry. Your mistakes will make you strong. See below what to fix.")
        st.markdown("---")
        st.markdown(f"### ❌ Your Mistakes - {len(mistakes)} Questions Wrong")
        if len(mistakes) == 0:
            st.write("🎉 Wow! Zero mistakes! Perfect paper!")
        else:
            for i, m in enumerate(mistakes, 1):
                st.markdown(f"**{i}. {m['q']}**")
                st.write(f"Topic: {m['topic']}")
                st.write(f"❌ Your Answer: {m['your_ans']}")
                st.write(f"✅ Correct Answer: {m['correct']}")
                st.info(f"💡 Why: {m['explanation']}")
                st.markdown("---")
        st.markdown("### 📉 Your Weak Topics")
        weak = []
        for topic, tot in topic_total.items():
            got = topic_score.get(topic, 0)
            if got < tot:
                weak.append((topic, got, tot))
        if weak:
            for topic, got, tot in weak:
                st.write(f"⚠️ **{topic}** - You got {got}/{tot} correct - Revise this!")
        else:
            st.write("No weak topics! All strong!")
        st.markdown("### 🆘 Help - What To Do Next")
        if weak:
            st.write("**Your 3-Step Revision Plan:**")
            st.write(f"**Step 1 (Today):** Revise these {len(weak)} weak topics - " + ", ".join([w[0] for w in weak[:3]]))
            st.write(f"**Step 2 (Tomorrow):** Give 1 more Mock Test only on {weak[0][0]}")
            st.write(f"**Step 3:** Read GOLD Topics once: {', '.join(topics[:3])}")
            st.write("**Tip:** Don't revise everything. Only revise your mistakes. That is fastest.")
        else:
            st.write("**Next Step:** Try a harder test - More questions, or less time.")
        report = f"ExamBuddy Report | {board} Std {std} {subject}\nScore: {score}/{total} | Attempted: {attempted}/{total} | Accuracy: {accuracy}% | Time: {elapsed//60} min {elapsed%60} sec\n\nMISTAKES:\n"
        for m in mistakes:
            report += f"\n{m['q']}\nYour Ans: {m['your_ans']}\nCorrect: {m['correct']}\nWhy: {m['explanation']}\n"
        report += "\nWEAK TOPICS:\n"
        for topic, got, tot in weak:
            report += f"{topic} - {got}/{tot}\n"
        st.download_button("⬇️ Download My Mistake Report", report, file_name=f"Mistake_Report_{subject}.txt")
        if st.button("🔄 Take New Test"):
            st.session_state.test_result = None; st.session_state.test_started = False; st.session_state.mock_qs = []; st.rerun()

# ===== MODE 4 - AUTO PYQ =====
if mode == "🎯 Auto PYQ - Most Accurate Paper":
    st.subheader("🎯 Auto PYQ - Most Accurate Paper")
    st.write("Paste links in sidebar. App reads them, finds repeated topics, makes paper.")
    if len(st.session_state.auto_pyq) == 0:
        st.warning("No links yet. Add 2-3 links in left sidebar and click ANALYZE.")
    else:
        topics = get_topics(subject)
        all_found = []
        for paper in st.session_state.auto_pyq:
            found = find_topics_in_text(paper["text"], topics)
            all_found.extend(found)
            st.markdown(f"**{paper['title']}** - Found: {', '.join(found) if found else 'No match'}")
        if len(all_found) == 0:
            st.error("Links read but no topics matched. Use text PDF, not photo PDF.")
        else:
            counts = Counter(all_found)
            total = len(st.session_state.auto_pyq)
            sorted_topics = counts.most_common()
            st.markdown("### 📊 Auto Analysis:")
            for topic, c in sorted_topics:
                st.write(f"🔥 **{topic}** - Came in {c}/{total} papers - {int((c/total)*100)}% Chance")
            gold = [t for t, c in sorted_topics[:5]]
            for t in topics:
                if len(gold) >= 5:
                    break
                if t not in gold:
                    gold.append(t)
            st.markdown(f"### 🎯 Predicted GOLD: {', '.join(gold)}")
            if st.button("Generate MOST ACCURATE 80 Marks Paper 🔥", type="primary"):
                st.markdown(f"## 📘 {subject} - MOST ACCURATE - Marks: 80 | Time: 3 Hours")
                full = f"ExamBuddy MOST ACCURATE | {board} Std {std} {subject} - 80 Marks\nGOLD: {', '.join(gold)}\n"
                for p in st.session_state.auto_pyq:
                    full += f"Source: {p['title']} - {p['link']}\n"
                lines = make_80_marks_paper(topics, gold)
                for l in lines:
                    st.write(l); full += l + "\n"
                st.success("Done! Made from YOUR links - highest chance!")
                st.download_button("⬇️ Download Most Accurate Paper", full, file_name=f"ExamBuddy_AUTO_{std}_{subject}.txt")
