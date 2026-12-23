# Job sheet

Use one file for the whole project: `job-sheet.md`, next to the CAD files.
Update it at the end of each step. Read it at the start of each session.
Delete sections that do not apply. Never leave invented values.

```markdown
# <project> | rev <n> | <date>

STATUS: step <n> | NEXT: <one action>

## Requirements
| R | requirement | value | unit | source |
|---|---|---|---|---|

## Assumptions and TO VERIFY
| No. | text | affects | closed? |
|---|---|---|---|

## Load cases
| LC | event | force N | direction | point | static/cyclic |
|---|---|---|---|---|---|

## Concept
<max 5 lines> | approved by: <who, date>

## Parameters
| name | value | unit | from |
|---|---|---|---|

## Calculations
| part | check | formula | data | result | limit | SF | OK/NO |
|---|---|---|---|---|---|---|---|

## Files
| file | content | rev | checked how |
|---|---|---|---|

## Review
| round | NO found | correction | open |
|---|---|---|---|
```

## Hand over one step to another agent

Send only the lines it needs. Use this form:

```text
TASK: step <n> for part <name>. Nothing else.
READ: <one reference file>
DATA: <only the needed R, A, LC, parameters>
RETURN: <the table or file for this step>
STOP IF: data is missing or a check gives NO after 3 rounds.
```

| Step | Send | Get back | Who |
|---|---|---|---|
| 1 Requirements | user request | R and A lists | any model |
| 2 Loads | R, A | load cases, list of checks | **strongest available** |
| 3 Concept | R, A, load cases | 5 lines | **strongest available** + user approval |
| 4 Calculations | load cases, list of checks, sizes, material | calculation rows | any model with code |
| 5 CAD | parameters, interfaces | model, measures | any model with CAD |
| 6 Manufacturing | model, process | problems found | any model |
| 7 Files | model, tolerances | drawings, STEP, bill of materials | any model with CAD |
| 8 Review | R, A, load cases, final files | review output | **strongest available**, not the author |

No stronger model or person available? Do the step yourself and add `TO VERIFY: loads, concept, and review were not checked independently.`
