# Progress page design

Proposed presentation for [PROGRESS-01 through PROGRESS-09](product-spec.md#review-training-progress).

Use the existing navigation and opaque cards in both themes. Keep the date control beside the page title on wide screens and above the tabs on phones. Put the active metric and unit beside each chart. Use a single main performance chart per detail tab, with a Chart / Table switch and session history below.

| Tab | Selection | Main content |
|---|---|---|
| Overview | Date range | Sessions, volume, time and records with prior-period changes. Annual calendar, weekly/monthly frequency, current and longest streaks, average weekly frequency and recent records. |
| Exercises | Searchable Exercise, optional Program and Workout | Best weight, best estimated 1RM and session count where applicable. Weight, reps, estimated 1RM or volume over time. |
| Workouts | Workout | Volume, completed sets, reps or duration per attempt. Mark known prescription changes and explain them in history. |
| Programs | Program | Weekly session count, volume, completed sets or time. Selecting a week lists its sessions. |

Render responsive SVG with Python and Jinja. Use ordinary links and forms with HTMX updates for filters, metrics and point details. Keep selection in the URL so a filtered view can be reopened. No custom JavaScript or chart library.

Use the theme’s green for the primary line and a subtle gradient below it. Use lavender for comparisons, gold stars for records, rounded bars for frequency and a labelled green scale for activity. Leave gaps across missing measurements. Keep grid lines quiet. Provide units, dates and record labels in text, including in the table. Give keyboard focus the same information as hover and make drill-down available on touch screens.

For an empty history, explain that finishing a session with a logged set starts the charts. A filter with no matches should offer to clear the filter. A single recorded measurement is a point without a connecting line.
