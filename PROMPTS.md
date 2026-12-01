# Prompt Engineering Log

Use the format Role / Context / Task / Format / Constraints. Record every prompt, what the AI returned,
and how you verified it (ran the code, wrote a test, read the docs).

| Date | Member | Purpose | Prompt (short) | AI output summary | How verified | Accepted? |
|------|--------|---------|----------------|-------------------|--------------|-----------|
|      |        |         |                |                   |              |           |

## Templates

**Plan a feature**
Role: senior Python developer. Context: Flask placement-prep app, modules in /modules. Task: plan the function list for <feature>. Format: table of function, inputs, outputs, edge cases. Constraints: no external libraries beyond Flask.

**Explain an error**
Role: patient Python tutor. Context: <paste full traceback + the code>. Task: explain the cause in simple words and give the smallest fix. Format: cause, fix, how to test. Constraints: do not rewrite unrelated code.

**Generate test ideas**
Role: QA engineer. Context: <paste function>. Task: list pytest cases for normal, boundary, invalid and file-handling inputs. Format: table of input, expected result. Constraints: no more than 12 cases.

**Review code**
Role: code reviewer. Context: <paste diff>. Task: find bugs, missing validation, unclear names. Format: bullet list ordered by severity. Constraints: only comment on the pasted code.

## Verification checklist for AI output
- [ ] Ran the code myself
- [ ] Added or ran a pytest test
- [ ] Checked boundary and invalid inputs
- [ ] Confirmed every library function really exists
