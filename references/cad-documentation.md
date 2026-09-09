# CAD Documentation

Use this reference only when separate documentation is requested or justified by complexity and traceability needs. Save it next to the source with a consistent name. For an existing model, update the useful history without rewriting it as new.

Complete only the relevant sections and remove empty rows or placeholders. Do not copy dialogue, internal reasoning, automation payloads, credentials, or unnecessary details.

```markdown
# CAD Documentation — <model name>

## Identification
- File, CAD system, and revision/date:
- Baseline:

## Purpose
- Function and interfaces:
- Material/process:
- Outputs and acceptance criteria:

## Assumptions and open items
- Assumed:
- To be confirmed:
- Limitations:

## Key parameters
| Parameter | Value | Unit | Status | Source/function |
|---|---:|---|---|---|

## Model and changes
- Structure, datums, and main relationships:
- Features created or modified, using their model names:
- Technical rationale for the changes:

## Tolerances and manufacturing
- Functional dimensions and fits:
- Tolerances, finishes, and process notes:

## Verification
| Check | Method and criterion | Outcome | Evidence |
|---|---|---|---|

## Exports
| File | Format/unit | Verification |
|---|---|---|

## Revisions
| Revision | Date | Change | Reason |
|---|---|---|---|

## Final status
- Result:
- Not verified:
- Open items:
```

Use the actual names from the CAD tree. Record only values that were provided, read, or derived using a stated method. For each check, give the criterion and evidence, not merely the absence of visible errors. Keep names, parameters, revision, exports, and open items synchronized with the final model.
