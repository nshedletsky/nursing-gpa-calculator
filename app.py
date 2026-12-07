import streamlit as st
from datetime import date
from collections import Counter
from gpa import GRADES, cutoff_date, evaluate, totals

st.set_page_config(page_title="Nursing GPA Calculator", page_icon="🧮", layout="wide")
st.title("Nursing Science GPA Calculator")
st.caption("Spalding University | Advising • Enter science prerequisite attempts only.")

def reset():
    for key in list(st.session_state):
        if key.startswith("course_"): del st.session_state[key]
    st.session_state.row_ids=list(range(7))
    st.session_state.next_id=7

def add():
    st.session_state.row_ids.append(st.session_state.next_id)
    st.session_state.next_id+=1

def remove(i):
    st.session_state.row_ids.remove(i)
    for suffix in ("name","grade","credits","date"):
        st.session_state.pop(f"course_{i}_{suffix}",None)

def example():
    reset()
    st.session_state.row_ids=list(range(9))
    st.session_state.next_id=9
    st.session_state.start=date(2027,8,1)
    st.session_state.years=10
    data=[("BIO-251","A-",2.68,date(2015,5,15)),("BIO-251","C",3.0,date(2025,5,15)),("BIO-252","B+",2.68,date(2015,12,15)),("BIO-252","B",3.0,date(2025,12,15)),("BIO-253","C",1.0,date(2025,5,15)),("BIO-254","B",1.0,date(2025,12,15)),("BIO-256","B",3.0,date(2026,5,15)),("BIO-257","B",1.0,date(2026,5,15)),("CHEM-106","C",4.0,date(2026,5,15))]
    for i,(name,grade,credits,completed) in enumerate(data):
        for suffix,value in zip(("name","grade","credits","date"),(name,grade,credits,completed)):
            st.session_state[f"course_{i}_{suffix}"]=value

if "row_ids" not in st.session_state: reset()
st.info("Advising estimate only. Do not enter names, student IDs or other identifying information.")
a,b,c=st.columns([2,1,2])
start=a.date_input("Anticipated program start",value=None,key="start",min_value=date(1900,1,1),max_value=date(2100,12,31))
years=b.number_input("Recency limit (years)",min_value=1,max_value=50,value=10,step=1,key="years")
if start:
    c.caption("Earliest eligible completion date")
    c.markdown(f"**{cutoff_date(start,years):%B %d, %Y}**")
else:
    c.info("Select a program start date to check recency.")
summary=st.container()
st.divider()
st.subheader("Coursework")
cols=st.columns([2,1,1.2,2,0.5])
for col,label in zip(cols,["Course (optional)","Grade","Credit hours","Completion date",""]):
    col.markdown(f"**{label}**")
rows=[]; placeholders=[]
for i in st.session_state.row_ids:
    a,b,c,d,e=st.columns([2,1,1.2,2,0.5],vertical_alignment="center")
    name=a.text_input("Course",key=f"course_{i}_name",label_visibility="collapsed",placeholder="e.g. BIO-251")
    grade=b.selectbox("Grade",[""]+list(GRADES),key=f"course_{i}_grade",label_visibility="collapsed")
    credits=c.number_input("Credit hours",min_value=0.0,value=None,step=0.01,format="%.2f",key=f"course_{i}_credits",label_visibility="collapsed",placeholder="Credits")
    completed=d.date_input("Completion date",value=None,min_value=date(1900,1,1),max_value=date(2100,12,31),key=f"course_{i}_date",label_visibility="collapsed")
    e.button("✕",key=f"delete_{i}",on_click=remove,args=(i,),help="Remove course")
    rows.append(dict(name=name,grade=grade,credits=credits,completed=completed))
    placeholders.append(st.empty())
a,b,c=st.columns(3)
a.button("＋ Add course",on_click=add,use_container_width=True)
b.button("Clear for next student",on_click=reset,use_container_width=True)
c.button("Load worked example",on_click=example,use_container_width=True)
results=evaluate(rows,start,years)
for r,p in zip(results,placeholders):
    if not any((r["name"],r["grade"],r["credits"],r["completed"])): continue
    if r["status"].startswith(("Expired","After")): p.error(r["status"])
    elif r["status"].startswith("Current"): p.success(r["status"])
    else: p.warning(r["status"])
current=[r for r in results if r["included"]]
all_rows=[r for r in results if r["valid"]]
h,p,g=totals(current); ah,ap,ag=totals(all_rows)
with summary:
    a,b,c=st.columns(3)
    a.metric("Current science GPA",f"{g:.2f}" if g is not None else "—")
    b.metric("All-attempts GPA",f"{ag:.2f}" if ag is not None else "—")
    c.metric("Expired attempts",sum(r["status"].startswith("Expired") for r in results))
    st.caption(f"Current: {h:.2f} credits / {p:.2f} quality points • All attempts: {ah:.2f} credits / {ap:.2f} quality points")
    names=Counter(r["name"].strip().upper() for r in current if r["name"].strip())
    if any(n>1 for n in names.values()):
        st.warning("Multiple current attempts: "+", ".join(k for k,v in names.items() if v>1)+". Both count until repeat policy is resolved.")
    if any(any((r["name"],r["grade"],r["credits"],r["completed"])) and not r["included"] and not r["status"].startswith("Expired") for r in results):
        st.warning("Some attempts require review before the current GPA is final.")
with st.expander("Calculation rules and assumptions"):
    st.markdown("""- GPA = total quality points divided by total credit hours; decimal credits are supported.
- A course completed exactly on the cutoff date counts. Earlier dates do not.
- All entered courses are assumed to be science prerequisites; course names do not validate equivalency.
- Current attempts below C remain in the GPA but are flagged. Multiple current attempts are included and flagged if their course names match.
- Recency is measured from anticipated program start. Confirm official Nursing rules, including repeat treatment and grade scale, before production use.
- The worked example uses illustrative completion dates. The app does not intentionally persist entered coursework.""")
    st.write("Grade scale:",{k:float(v) for k,v in GRADES.items()})
