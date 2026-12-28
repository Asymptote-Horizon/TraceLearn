"""Read-only Moodle assignment metadata. No student data or file downloads."""
import os
import httpx

def assignments():
    base=os.getenv("MOODLE_URL","").rstrip("/")
    token=os.getenv("MOODLE_TOKEN")
    course=os.getenv("MOODLE_COURSE_ID","")
    if not base.startswith("https://") or not token or not course.isdigit():
        raise ValueError("Configure an HTTPS Moodle URL, course ID and server token.")
    r=httpx.post(base+"/webservice/rest/server.php",data={"wstoken":token,"wsfunction":"mod_assign_get_assignments",
        "moodlewsrestformat":"json","courseids[0]":course},timeout=10)
    r.raise_for_status()
    payload=r.json()
    if "courses" not in payload:
        raise ValueError("Moodle rejected the request.")
    return [{"title":a["name"],"id":a["id"]} for c in payload["courses"] if str(c["id"])==course for a in c["assignments"]]

