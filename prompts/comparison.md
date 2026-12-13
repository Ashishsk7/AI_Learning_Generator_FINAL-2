# Prompt Comparison

All three prompts were tested with the same topic, level, objectives, output sections and question counts in the latest saved Prompt Lab run. The run used the Gemini API.

## Versions and changes

| Version | Prompt | Original / improved | Changes made | Reason |
|---|---|---|---|---|
| v1 | Prompt 1 - Basic | Original | One-line role, topic, level, part list, JSON structure | Baseline for comparison |
| v2 | Prompt 2 - Structured | Improved from v1 | Added labelled ROLE, CONTEXT, TASK, CONSTRAINTS, STUDENT LEVEL, LEARNING OBJECTIVES, OUTPUT FORMAT; added level guidance and exact counts | Make requirements explicit so fewer are guessed or skipped |
| v3 | Prompt 3 - Advanced Personalised | Improved from v2 | Added expert role, detailed context, style personalisation, difficulty adaptation, practical-example rule, quality rules, accuracy constraints, silent self-review steps, one worked MCQ format example | Target MCQ quality, level fit and fewer unsupported claims |

## Strengths and limitations

| Prompt | Strengths | Limitations |
|---|---|---|
| Basic | Short, cheap, easy to read | Level guidance, objectives and style are not included, so output may not reflect them; no accuracy rules |
| Structured | Clear sections; includes objectives and level guidance; enforces counts | Does not ask the model to check its own work; no worked example |
| Advanced | Most complete instructions; includes self-review and a format example | Longest prompt (more tokens); self-review is only a request and the model may not follow it; cannot guarantee factual accuracy |

No prompt guarantees accuracy. Structural validation checks the response format and required fields; it does not establish factual correctness. Human review is required before classroom use.

## Latest recorded comparison run

**Run file:** `reports/comparison_runs/20261213-214824.json`  
**Topic:** Python Loops  
**Level:** Beginner  
**Provider:** Gemini API

| Metric | Basic | Structured | Advanced Personalised |
|---|---:|---:|---:|
| Status | OK | OK | OK |
| Structural checks | 26/26 | 26/26 | 26/26 |
| Approximate output words | 1,539 | 1,419 | 1,766 |
| Generation time (seconds) | 119.7 | 111.8 | 74.5 |

All three outputs passed the 26 structural checks in this run. The saved run does not score factual accuracy, MCQ correctness or level suitability; those judgements have not been recorded here.

## Prompt engineering techniques used

- **Role-based**: all three prompts assign a role (teacher, lecturer, expert educator).
- **Zero-shot**: Prompts 1 and 2 give no examples.
- **Few-shot**: Prompt 3 includes one worked MCQ as a format example.
- **Contextual**: Prompts 2 and 3 describe the audience and purpose.
- **Constraint-based**: Prompts 2 and 3 fix option counts, question counts and accuracy rules.
- **Task decomposition**: parts are listed in order, and the user can select which parts to generate.
- **Prompt iteration**: v1 to v2 to v3 progressively add more detailed instructions.

## Iteration log

The three versions show progressive prompt design. No separate issue-specific prompt debugging experiment was recorded in the saved run.
