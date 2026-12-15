import streamlit as st

from database import (
    DAILY_APPLICATION_LIMIT,
    DailyLimitReached,
    add_job,
    get_counts,
    get_jobs,
    init_db,
    update_status,
)
from naukri import ROLES, search_links


st.set_page_config(page_title="Naukri Job Assistant", page_icon="💼", layout="wide")
init_db()

st.title("Naukri Job Application Assistant")
st.caption("Find listings in your browser, then track the ones you choose. Applications are always submitted manually.")
if "flash_message" in st.session_state:
    st.success(st.session_state.pop("flash_message"))

counts = get_counts()
metric_columns = st.columns(4)
metric_columns[0].metric("Successful applications today", f"{counts['applied_today']} / {DAILY_APPLICATION_LIMIT}")
metric_columns[1].metric("Remaining today", DAILY_APPLICATION_LIMIT - counts["applied_today"])
metric_columns[2].metric("Jobs added today", counts["jobs_added_today"])
metric_columns[3].metric("Successful applications total", counts["applied"])

st.subheader("Search Naukri")
st.caption(
    "India-wide and remote-focused links are provided for each role. The links include full-time "
    "and entry-level search parameters where supported; verify the 0–1 year filter on Naukri."
)
for role in ROLES:
    role_column, india_column, remote_column = st.columns([3, 1, 1])
    role_column.markdown(f"**{role}**")
    india_url, remote_url = [url for _, url in search_links(role)]
    india_column.link_button("India", india_url, use_container_width=True)
    remote_column.link_button("Remote", remote_url, use_container_width=True)

st.subheader("Add a job you found")
with st.form("add-job-form", clear_on_submit=True):
    title = st.text_input("Job title")
    company = st.text_input("Company")
    url = st.text_input("Naukri job URL")
    status = st.selectbox(
        "Application status",
        ("found", "applied", "skipped", "failed"),
        help="Choose Applied only if you have already submitted the application yourself.",
    )
    add_submitted = st.form_submit_button("Save job")
    if add_submitted:
        try:
            if add_job(title, company, url, status):
                st.session_state["flash_message"] = "Job saved."
                st.rerun()
            else:
                st.info("This Naukri job URL is already in your tracker.")
        except (DailyLimitReached, ValueError) as error:
            st.error(str(error))

st.subheader("Tracked jobs")
jobs = get_jobs()
if not jobs:
    st.info("No jobs tracked yet. Choose a search link above and save jobs you want to track.")
else:
    for job in jobs:
        with st.expander(f"{job['title']} — {job['company']} · {job['status'].title()}"):
            st.write(f"Found: {job['date']}")
            st.link_button("Open job on Naukri", job["url"])
            if job["status"] == "applied":
                st.caption("Marked applied; successful application records are locked.")
            else:
                with st.form(f"status-{job['id']}"):
                    new_status = st.selectbox(
                        "Status",
                        ("found", "applied", "skipped", "failed"),
                        index=("found", "applied", "skipped", "failed").index(job["status"]),
                        key=f"status-select-{job['id']}",
                        help="Only choose Applied after you have submitted the application yourself.",
                    )
                    submitted = st.form_submit_button("Update status")
                    if submitted and new_status != job["status"]:
                        try:
                            update_status(job["id"], new_status)
                            st.rerun()
                        except (DailyLimitReached, ValueError) as error:
                            st.error(str(error))
