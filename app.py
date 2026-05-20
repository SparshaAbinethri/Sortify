import streamlit as st
import sys, os, time
from dotenv import load_dotenv
load_dotenv()

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from tools.mock_apis import get_all_tickets, FAKE_EMAILS, get_customer_info
from tools.memory import get_customer_history, get_memory_stats, clear_memory
from graph.workflow import process_email

st.set_page_config(page_title="Email Triage Agent v2", page_icon="📧", layout="wide")

st.markdown("""<style>
.tag{display:inline-block;padding:2px 10px;border-radius:12px;font-size:12px;font-weight:600;margin-right:4px}
.tag-bug{background:#dbeafe;color:#1e40af}.tag-billing{background:#fef9c3;color:#854d0e}
.tag-inquiry{background:#dcfce7;color:#166534}.tag-complaint{background:#fee2e2;color:#991b1b}
.tag-spam{background:#f3f4f6;color:#6b7280}.tag-urgent{background:#fee2e2;color:#991b1b}
.tag-high{background:#ffedd5;color:#9a3412}.tag-medium{background:#fef9c3;color:#854d0e}
.tag-low{background:#dcfce7;color:#166534}
.result-card{border-left:4px solid #6366f1;background:#f8f7ff;border-radius:0 8px 8px 0;padding:12px 16px;margin-top:8px}
.memory-card{border-left:4px solid #10b981;background:#f0fdf4;border-radius:0 8px 8px 0;padding:10px 14px;margin:6px 0}
</style>""", unsafe_allow_html=True)

st.title("📬 Sortify")
st.caption("AI-powered email triage · Classify · Route · Reply")
st.divider()

with st.sidebar:
    st.header("⚙️ Controls")
    if os.getenv("OPENAI_API_KEY"):
        st.success("✅ OpenAI Key loaded")
    else:
        key = st.text_input("OpenAI API Key", type="password")
        if key:
            os.environ["OPENAI_API_KEY"] = key
            st.success("✅ Set!")

    st.divider()
    if "processed" not in st.session_state:
        st.session_state.processed = 0
    if "results" not in st.session_state:
        st.session_state.results = []

    stats = get_memory_stats()
    c1, c2 = st.columns(2)
    c1.metric("Processed", st.session_state.processed)
    c2.metric("Tickets", len(get_all_tickets()))
    st.metric("🧠 Memory", f"{stats['total_interactions']} interactions")
    st.divider()
    if st.button("🗑️ Clear Memory"):
        clear_memory()
        st.success("Cleared!")
    st.caption("v2 · Memory + Research Agent")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["📬 Inbox", "⚡ Process", "🎫 Tickets", "🧠 Memory", "✍️ Custom"])

with tab1:
    st.subheader("Inbox")
    unread = [e for e in FAKE_EMAILS if not e["read"]]
    st.markdown(f"**{len(unread)} unread** · {len(FAKE_EMAILS)-len(unread)} processed")
    for email in FAKE_EMAILS:
        icon = "🔵" if not email["read"] else "✅"
        with st.expander(f"{icon} {email['subject']} — *{email['from']}*"):
            st.markdown(f"**From:** {email['from']}\n\n**Body:** {email['body']}")
            c = get_customer_info(email["from"])
            if c["found"]:
                st.info(f"👤 {c['name']} · {c['plan']} · **{c['status']}**")

with tab2:
    st.subheader("Process Emails")
    unread_emails = [e for e in FAKE_EMAILS if not e["read"]]
    if not unread_emails:
        st.success("🎉 All done!")
    else:
        st.info(f"**{len(unread_emails)}** waiting")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("⚡ Process All", type="primary", use_container_width=True):
                if not os.getenv("OPENAI_API_KEY"):
                    st.error("❌ Add API key!")
                else:
                    prog = st.progress(0)
                    for i, email in enumerate(unread_emails):
                        prog.progress(i/len(unread_emails), text=f"Processing {email['subject'][:35]}...")
                        with st.spinner(f"🤖 {email['subject']}"):
                            result = process_email(email)
                            st.session_state.processed += 1
                        cls = result.get("classification", {})
                        cat = cls.get("category", "unknown")
                        pri = cls.get("priority", "medium")
                        ticket = result.get("ticket", {})
                        reply = result.get("draft_reply", "")
                        action = result.get("action_taken", "")
                        insights = result.get("research_insights", {})
                        cc = {"technical_bug":"tag-bug","billing":"tag-billing","general_inquiry":"tag-inquiry","complaint":"tag-complaint","spam":"tag-spam"}.get(cat,"tag-inquiry")
                        pc = {"urgent":"tag-urgent","high":"tag-high","medium":"tag-medium","low":"tag-low"}.get(pri,"tag-medium")
                        badges = ("🔁 Repeat · " if insights.get("repeat_issue") else "") + ("⬆️ Boosted · " if insights.get("recommended_priority_boost") else "")
                        st.markdown(f"""<div class="result-card"><b>📧 {email['subject']}</b><br>
<span class="tag {cc}">{cat}</span><span class="tag {pc}">{pri}</span><br>
<small>{badges}{"🎫 " + ticket.get("ticket_id","") if ticket else ""}</small></div>""", unsafe_allow_html=True)
                        if reply and reply != "NO_REPLY_NEEDED" and action != "spam_ignored":
                            with st.expander("📝 Reply"):
                                st.markdown(reply)
                    prog.progress(1.0, text="✅ Done!")
                    st.balloons()
        with c2:
            if st.button("Process 1 Email", use_container_width=True):
                if not os.getenv("OPENAI_API_KEY"):
                    st.error("❌ Add API key!")
                else:
                    with st.spinner("Processing..."):
                        result = process_email(unread_emails[0])
                        st.session_state.processed += 1
                    st.success(f"Done! → {result['classification'].get('category')}")
                    st.rerun()

with tab3:
    st.subheader("🎫 Tickets")
    tickets = get_all_tickets()
    if not tickets:
        st.info("No tickets yet!")
    else:
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Total", len(tickets))
        c2.metric("🔴 Urgent", sum(1 for t in tickets if t["priority"]=="urgent"))
        c3.metric("🟠 High",   sum(1 for t in tickets if t["priority"]=="high"))
        c4.metric("✅ Open",   len(tickets))
        st.divider()
        for t in tickets:
            icon = {"urgent":"🔴","high":"🟠","medium":"🟡","low":"🟢"}.get(t["priority"],"⚪")
            with st.expander(f"{icon} [{t['ticket_id']}] {t['summary']}"):
                c1,c2,c3 = st.columns(3)
                c1.markdown(f"**Category**\n\n{t['category']}")
                c2.markdown(f"**Team**\n\n{t['assigned_team']}")
                c3.markdown(f"**Priority**\n\n{t['priority']}")
                st.markdown(f"**Customer:** {t['customer_email']} · **Created:** {t['created_at'][:19]}")

with tab4:
    st.subheader("🧠 Memory Store")
    stats = get_memory_stats()
    st.metric("Total interactions stored", stats["total_interactions"])
    st.divider()
    st.subheader("🔍 Lookup Customer History")
    lookup = st.text_input("Customer email", placeholder="john.doe@gmail.com")
    if lookup:
        history = get_customer_history(lookup, limit=5)
        if history:
            st.success(f"Found {len(history)} interaction(s)")
            for h in history:
                st.markdown(f"""<div class="memory-card"><b>{h['subject']}</b><br>
<small>📅 {h['timestamp'][:10]} · 🏷️ {h['category']} · ⚡ {h['priority']} · 🎫 {h['ticket_id'] or 'No ticket'}</small>
</div>""", unsafe_allow_html=True)
        else:
            st.warning("No history found")
    st.divider()
    

with tab5:
    st.subheader("✍️ Test Custom Email")
    with st.form("custom"):
        fe = st.text_input("From", value="test@example.com")
        su = st.text_input("Subject", value="I need help with my account")
        bo = st.text_area("Body", height=120, value="Hi, I've been having trouble accessing my dashboard since yesterday.")
        sub = st.form_submit_button("🤖 Run Agent", type="primary")

    if sub:
        if not os.getenv("OPENAI_API_KEY"):
            st.error("❌ Add API key!")
        else:
            email = {"id": f"custom_{int(time.time())}", "from": fe, "subject": su, "body": bo, "read": False}
            with st.spinner("🤖 Processing..."):
                result = process_email(email)
            cls = result.get("classification", {})
            reply = result.get("draft_reply", "")
            ticket = result.get("ticket", {})
            insights = result.get("research_insights", {})
            st.success("✅ Done!")
            c1,c2,c3,c4 = st.columns(4)
            c1.metric("Category", cls.get("category","—"))
            c2.metric("Priority",  cls.get("priority","—"))
            c3.metric("Team",      cls.get("assigned_team","—"))
            c4.metric("Escalate",  "Yes ⚠️" if cls.get("escalate") else "No ✅")
            if insights.get("context_summary"):
                st.info(f"🧠 {insights['context_summary']}")
            if ticket:
                st.markdown(f"🎫 Ticket: `{ticket.get('ticket_id')}`")
            if reply and reply != "NO_REPLY_NEEDED":
                st.subheader("📝 Reply")
                st.markdown(reply)
                st.download_button("⬇ Download", reply, file_name="reply.txt")