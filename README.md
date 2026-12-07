# Nursing Science GPA Calculator

A lightweight Streamlit advising calculator for science prerequisite attempts.

## Deploy
In Streamlit Community Cloud select `nshedletsky/nursing-gpa-calculator`, branch `main`, entrypoint `app.py`.

## Use
Select the anticipated program start, enter grades, credits and completion dates. Course codes are optional but enable duplicate warnings. Expired attempts are excluded from the current GPA. The all-attempts GPA includes all valid graded entries. Use Clear for next student to reset coursework.

## Assumptions requiring institutional confirmation
Default recency is ten years before program entry, inclusive of the cutoff. The grade scale uses 3.7 for A- and 3.3 for B+. Current grades below C and multiple current attempts contribute to GPA but are flagged. This is not an official admission decision tool. The example uses illustrative dates. Do not enter identifying information; obtain institutional approval before processing student coursework on external hosting. The app does not intentionally persist entered coursework.

## Local run
`python -m pip install -r requirements.txt`

`python -m streamlit run app.py`
