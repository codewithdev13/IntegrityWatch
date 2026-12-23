import streamlit as st

import monitor

st.set_page_config(page_title="IntegrityWatch", page_icon="🛡️", layout="wide")
st.title("IntegrityWatch")
st.caption("Detects files changed, added or removed since your trusted baseline.")

with st.sidebar:
    folder = st.text_input("Folder to monitor", "watched")
    confirm = True
    if monitor.BASELINE.exists():
        confirm = st.checkbox("Replace the existing baseline")
    if st.button("Create baseline", disabled=not confirm):
        try:
            st.success(f"Baseline saved for {monitor.create_baseline(folder)} files.")
        except (ValueError, OSError) as error:
            st.error(str(error))
    auto = st.toggle("Scan automatically")
    seconds = st.slider("Seconds between scans", 2, 60, 5)


@st.fragment(run_every=seconds if auto else None)
def dashboard():
    st.button("Scan now", type="primary")
    try:
        result = monitor.scan()
    except (ValueError, OSError) as error:
        st.warning(str(error))
    else:
        st.write("Monitoring:", f"`{result['folder']}`")
        kinds = [kind for kind, _ in result["changes"]]
        columns = st.columns(4)
        columns[0].metric("Files now", result["total"])
        for column, kind in zip(columns[1:], ("MODIFIED", "CREATED", "DELETED")):
            column.metric(kind.title(), kinds.count(kind))
        if result["changes"]:
            st.error(f"{len(kinds)} change(s) detected")
            st.dataframe([{"Change": k, "File": f} for k, f in result["changes"]], hide_index=True)
        else:
            st.success("All files match the baseline.")

    st.subheader("Activity log")
    rows = monitor.read_log()[::-1]
    if rows:
        st.dataframe(rows, hide_index=True)
        st.download_button("Download CSV report", monitor.to_csv(rows), "integrity_report.csv", "text/csv")
    else:
        st.info("No activity yet. Create a baseline to begin.")


dashboard()
