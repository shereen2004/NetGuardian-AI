
import streamlit as st
import json
import sqlite3

from datetime import datetime
from dotenv import load_dotenv
from safe_actions import run_latency_test
from smart_agent import run_smart_agent
from troubleshooter import generate_troubleshooting

load_dotenv()

# 1. Page configuration

st.set_page_config(
    page_title="NetGuardian AI",
    page_icon="🛡️",
    layout="wide"
)

DB_NAME = "netguardian.db"


# 2. Database functions

def init_database():
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            problem TEXT,
            results TEXT,
            analysis TEXT,
            severity TEXT
        )
    """)

    cursor.execute("PRAGMA table_info(incidents)")
    columns = [column[1] for column in cursor.fetchall()]

    new_columns = {
        "approval_decision": "TEXT",
        "action_status": "TEXT",
        "action_result": "TEXT"
    }

    for column, column_type in new_columns.items():
        if column not in columns:
            cursor.execute(
                f"ALTER TABLE incidents ADD COLUMN {column} {column_type}"
            )

    connection.commit()
    connection.close()


def save_incident(problem, results, analysis, severity):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO incidents
        (timestamp, problem, results, analysis, severity)
        VALUES (?, ?, ?, ?, ?)
    """, (
        timestamp,
        problem,
        json.dumps(results),
        analysis,
        severity
    ))

    incident_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return incident_id


def update_incident_action(incident_id, decision, status, result):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE incidents
        SET approval_decision = ?,
            action_status = ?,
            action_result = ?
        WHERE id = ?
    """, (
        decision,
        status,
        json.dumps(result),
        incident_id
    ))

    connection.commit()
    connection.close()


def get_incidents():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()
    cursor.execute("""
        SELECT * FROM incidents
        ORDER BY id DESC
    """)

    incidents = [dict(row) for row in cursor.fetchall()]

    connection.close()
    return incidents


init_database()


# 3. Helper functions

def show_status(value):
    if value is True:
        return "Connected"
    elif value is False:
        return "Failed"
    return "Not tested"


def get_severity_color(severity):
    if severity.startswith("CRITICAL"):
        st.error(f"🚨 {severity}")
    elif severity.startswith("HIGH"):
        st.error(f"🔴 {severity}")
    elif severity.startswith("MEDIUM"):
        st.warning(f"🟠 {severity}")
    elif severity.startswith("LOW"):
        st.success(f"🟢 {severity}")
    else:
        st.info(f"ℹ️ {severity}")


def get_speed_value(speed, key, unit):
    if isinstance(speed, dict) and key in speed:
        return f"{speed[key]} {unit}"
    return "Not available"


def get_website_status(website):
    if not isinstance(website, dict):
        return "Not tested"

    status = website.get("status")

    if status == "CONNECTED":
        return "Connected"
    elif status == "FAILED":
        return "Failed"

    return "Not tested"


def create_report_text(data):
    return f"""
NETGUARDIAN AI INCIDENT REPORT
================================

Date: {data['timestamp']}

User Problem:
{data['problem']}

Incident Severity:
{data['severity']}

Diagnosis Method:
{data['ai_status']}

Diagnostic Results:
{json.dumps(data['results'], indent=4)}

Diagnosis:
{data['analysis']}

Possible Causes:
{json.dumps(data['troubleshooting']['possible_causes'], indent=4)}

Recommended Solutions:
{json.dumps(data['troubleshooting']['recommendations'], indent=4)}

Human Approval Decision:
{data.get('approval_decision', 'Not requested')}

Approved Action Status:
{data.get('action_status', 'Not executed')}

Action Result:
{json.dumps(data.get('action_result'), indent=4)}

================================
"""


# 4. Dashboard heading

st.title("🛡️ NetGuardian AI")

st.subheader(
    "Autonomous AI-Powered Network Troubleshooting Agent"
)

st.write(
    "Describe your network problem. NetGuardian AI "
    "will diagnose your network, measure performance "
    "and recommend troubleshooting solutions."
)

st.divider()


# 5. Network problem input

st.subheader("🔍 Describe Your Network Problem")

problem = st.text_area(
    "Enter your network issue:",
    placeholder="Example: My internet is slow and buffering...",
    height=100
)


# 6. Run Smart Agent

if st.button("🚀 Diagnose Network", type="primary"):

    if not problem.strip():
        st.warning("Please describe your network problem.")

    else:
        try:
            with st.spinner(
                "NetGuardian AI is diagnosing your network..."
            ):
                report = run_smart_agent(problem)

                results = report["results"]
                analysis = report["analysis"]
                severity = report["severity"]

                ai_status = report.get(
                    "ai_status", "Unknown"
                )

                troubleshooting = generate_troubleshooting(
                    problem,
                    results
                )

            timestamp = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            incident_id = save_incident(
                problem,
                results,
                analysis,
                severity
            )

            st.session_state["current_incident"] = {
                "id": incident_id,
                "timestamp": timestamp,
                "problem": problem,
                "results": results,
                "analysis": analysis,
                "severity": severity,
                "ai_status": ai_status,
                "troubleshooting": troubleshooting,
                "approval_decision": "Not requested",
                "action_status": "Not executed",
                "action_result": None
            }

            st.success("Network diagnosis completed!")

        except Exception as error:
            st.error(f"An error occurred: {error}")


# 7. Display current diagnosis

if "current_incident" in st.session_state:

    data = st.session_state["current_incident"]

    results = data["results"]
    speed = results.get("check_speed", {})
    website = results.get("check_website", {})

    st.divider()
    st.subheader("📊 Network Diagnostic Results")

    # Four diagnostic metrics

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Gateway",
        show_status(results.get("check_gateway"))
    )

    col2.metric(
        "Internet",
        show_status(results.get("check_internet"))
    )

    col3.metric(
        "DNS",
        show_status(results.get("check_dns"))
    )

    col4.metric(
        "HTTPS Website",
        get_website_status(website)
    )

    if isinstance(website, dict):
        st.caption(
            website.get("message", "")
        )

    # 8. Internet performance

    st.divider()
    st.subheader("⚡ Internet Performance")

    col1, col2, col3 = st.columns(3)

    if isinstance(speed, dict):

        col1.metric(
            "Download Speed",
            get_speed_value(speed, "download_mbps", "Mbps")
        )

        col2.metric(
            "Upload Speed",
            get_speed_value(speed, "upload_mbps", "Mbps")
        )

        col3.metric(
            "Latency (Ping)",
            get_speed_value(speed, "ping_ms", "ms")
        )

        if speed.get("status") == "SLOW":
            st.warning("Slow network performance detected.")

        elif speed.get("status") == "GOOD":
            st.success("Internet speed test completed successfully.")

        elif speed.get("status") == "UNAVAILABLE":
            st.info("Speed test was unavailable.")

    else:
        st.info("Speed test was not selected for this diagnosis.")

    # 9. Incident severity

    st.divider()
    st.subheader("🚨 Incident Severity")

    get_severity_color(data["severity"])

    # 10. Executed diagnostic tools

    st.divider()
    st.subheader("🔧 Executed Diagnostic Tools")

    for tool, status in results.items():

        if isinstance(status, dict):

            tool_status = status.get("status", "UNKNOWN")

            if tool_status in ["GOOD", "CONNECTED", "SUCCESS"]:
                st.success(f"{tool}: {tool_status}")

            elif tool_status in ["SLOW", "FAILED"]:
                st.warning(f"{tool}: {tool_status}")

            elif tool_status in ["UNAVAILABLE", "ERROR"]:
                st.info(f"{tool}: {tool_status}")

            else:
                st.write(f"{tool}: {tool_status}")

        elif status is True:
            st.success(f"{tool}: Working")

        elif status is False:
            st.error(f"{tool}: Failed")

        else:
            st.write(f"{tool}: {status}")

    # 11. AI diagnosis

    st.divider()
    st.subheader("🤖 Network Diagnosis")

    if data["ai_status"] == "Gemini":
        st.caption("Diagnosis generated using Gemini AI.")
    else:
        st.caption("Diagnosis generated using Rule-Based Fallback.")

    st.markdown(data["analysis"])

    # 12. Intelligent troubleshooting

    st.divider()
    st.subheader("🧠 Intelligent Troubleshooting")

    st.write("**Possible Causes:**")

    if data["troubleshooting"]["possible_causes"]:
        for cause in data["troubleshooting"]["possible_causes"]:
            st.warning(f"⚠️ {cause}")
    else:
        st.success("No major network issue identified.")

    st.write("**Recommended Solutions:**")

    for recommendation in data["troubleshooting"]["recommendations"]:
        st.info(f"💡 {recommendation}")

    # 13. Human approval workflow

    st.divider()
    st.subheader("🧑‍💻 Human Approval Required")

    if (
        isinstance(speed, dict)
        and speed.get("status") == "SLOW"
    ):

        st.warning(
            "NetGuardian AI detected slow network performance. "
            "It proposes an additional latency test."
        )

        st.write(
            "**Proposed action:** Send four ping requests "
            "to 8.8.8.8 to measure average latency."
        )

        st.info(
            "This action only performs a diagnostic ping test. "
            "It does not change your network settings."
        )

        if data["action_status"] == "Not executed":

            decision = st.radio(
                "Do you approve this diagnostic action?",
                ["Approve", "Reject"],
                key=f"approval_{data['id']}"
            )

            if st.button(
                "Submit Decision",
                key=f"submit_{data['id']}"
            ):

                if decision == "Approve":

                    with st.spinner("Running approved latency test..."):
                        action_result = run_latency_test()

                    data["approval_decision"] = "Approved"
                    data["action_status"] = action_result["status"]
                    data["action_result"] = action_result

                    update_incident_action(
                        data["id"],
                        "Approved",
                        action_result["status"],
                        action_result
                    )

                    st.session_state["current_incident"] = data

                    with open(
                        "incident_report.txt",
                        "a",
                        encoding="utf-8"
                    ) as file:
                        file.write(
                            f"\nApproved action for incident {data['id']}:\n"
                            f"{json.dumps(action_result, indent=4)}\n"
                        )

                    st.rerun()

                else:

                    data["approval_decision"] = "Rejected"
                    data["action_status"] = "Rejected"
                    data["action_result"] = {
                        "message": "User rejected the diagnostic action."
                    }

                    update_incident_action(
                        data["id"],
                        "Rejected",
                        "Rejected",
                        data["action_result"]
                    )

                    st.session_state["current_incident"] = data

                    with open(
                        "incident_report.txt",
                        "a",
                        encoding="utf-8"
                    ) as file:
                        file.write(
                            f"\nAction rejected for incident {data['id']}.\n"
                        )

                    st.rerun()

        else:

            st.write(
                f"**Approval Decision:** {data['approval_decision']}"
            )

            st.write(
                f"**Action Status:** {data['action_status']}"
            )

            if data["action_result"]:

                st.json(data["action_result"])

                if data["action_result"].get("status") == "SUCCESS":
                    st.success(
                        data["action_result"]["message"]
                    )
                elif data["approval_decision"] == "Rejected":
                    st.info(
                        "Action was rejected. No ping test was executed."
                    )
                else:
                    st.warning(
                        data["action_result"].get(
                            "message",
                            "The action did not complete successfully."
                        )
                    )

    else:

        st.info(
            "No additional approved action is required "
            "for this diagnosis."
        )

    # 14. Incident report download

    st.divider()
    st.subheader("📄 Incident Report")

    report_text = create_report_text(data)

    st.download_button(
        "📥 Download Incident Report",
        data=report_text,
        file_name="NetGuardian_Incident_Report.txt",
        mime="text/plain"
    )

    st.success(
        f"Incident #{data['id']} saved in SQLite database!"
    )


# 15. Incident history

st.divider()
st.header("📚 Incident History")

incidents = get_incidents()

if incidents:

    st.write(
        f"Total incidents recorded: **{len(incidents)}**"
    )

    history_rows = []

    for incident in incidents:

        results = json.loads(incident["results"])
        speed = results.get("check_speed", {})

        if isinstance(speed, dict):
            download = speed.get("download_mbps", "N/A")
            upload = speed.get("upload_mbps", "N/A")
            ping = speed.get("ping_ms", "N/A")
        else:
            download = "Not tested"
            upload = "Not tested"
            ping = "Not tested"

        history_rows.append({
            "ID": incident["id"],
            "Date": incident["timestamp"],
            "Problem": incident["problem"],
            "Severity": incident["severity"] or "Unknown",
            "Gateway": show_status(results.get("check_gateway")),
            "Internet": show_status(results.get("check_internet")),
            "DNS": show_status(results.get("check_dns")),
            "HTTPS Website": get_website_status(
                results.get("check_website")
            ),
            "Download Mbps": download,
            "Upload Mbps": upload,
            "Ping ms": ping,
            "Approval": incident.get("approval_decision") or "N/A",
            "Action": incident.get("action_status") or "N/A"
        })

    st.dataframe(
        history_rows,
        use_container_width=True,
        hide_index=True
    )

    incident_ids = [item["id"] for item in incidents]

    selected_id = st.selectbox(
        "Select an incident to view details:",
        incident_ids
    )

    selected_incident = next(
        item for item in incidents
        if item["id"] == selected_id
    )

    with st.expander("View Incident Details"):

        st.write("**Problem:**")
        st.write(selected_incident["problem"])

        st.write("**Severity:**")
        st.write(selected_incident["severity"] or "Unknown")

        st.write("**Diagnostic Results:**")
        st.json(json.loads(selected_incident["results"]))

        st.write("**Diagnosis:**")
        st.markdown(selected_incident["analysis"])

        st.write("**Approval Decision:**")
        st.write(
            selected_incident.get("approval_decision") or "Not requested"
        )

        st.write("**Action Status:**")
        st.write(
            selected_incident.get("action_status") or "Not executed"
        )

        if selected_incident.get("action_result"):
            st.write("**Action Result:**")
            st.json(json.loads(selected_incident["action_result"]))

else:

    st.info(
        "No incidents recorded yet. "
        "Run your first network diagnosis!"
    )


# 16. Footer

st.divider()

st.caption(
    "NetGuardian AI | Intelligent Network Monitoring "
    "and Autonomous Troubleshooting"
)
