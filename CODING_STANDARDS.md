# Review

When an interaction or visual convention changes, compare sibling views and an established page in the same section. Check what happens after filtering, navigating back, or opening a saved URL. Flag differences that lack a user-facing reason.

Before UI design, search the [component index](docs/ui.md) by purpose.
Review the closest alternatives for overlap. Require a reason for each new
component or named variant and an explanation of every deliberate behavior
difference. Check first callers, private boundaries and changed migration
ranges against the base. Follow the [UI guide](docs/ui-guide.md) and run
`make check-ui BASE=origin/main` on the integrated branch.

## Independent reviews

Review the same head independently against Standards (correctness, regressions, maintainability and conventions) and Spec (issue criteria, story outcomes and evidence). Report each verdict separately.

- **Blocking** findings identify a concrete defect, unmet requirement or missing required verification. Give the location, impact and a way to verify the fix. Resolve these before merge.
- **Optional** suggestions cover preferences and improvements outside acceptance criteria. Record them separately and leave them out of the merge decision.
