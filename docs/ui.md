# Chan Flex UI components

Generated from [ui.toml](ui.toml) with `python3 scripts/ui_index.py > docs/ui.md`. Search by purpose, filename or control. See the [contributor guide](ui-guide.md) for the audit method. Start the local gallery with `make gallery`.

- [account-behavior](#account-behavior) · Open the account template, return focus and save preferences
- [account-links](#account-links) · Review settings, saved Programs and preferences or sign out
- [account-menu](#account-menu) · Open account controls by username
- [account-sheet](#account-sheet) · Edit training preferences together from Dashboard or account
- [action](#action) · Navigate, submit, cancel or perform a secondary or destructive action
- [action-label](#action-label) · Explain a choice with an icon, title, hint and arrow
- [active-training](#active-training) · Show saved effort progress for each Active Session
- [activity-bars](#activity-bars) · Open a specific week in Progress
- [activity-date](#activity-date) · Open one calendar date by keyboard or pointer
- [activity-day](#activity-day) · Encode daily activity in a calendar square
- [activity-legend](#activity-legend) · Identify an intensity by session count
- [activity-preview](#activity-preview) · Check the current streak and open Progress
- [activity-scale](#activity-scale) · Read the activity intensity scale
- [add-exercises](#add-exercises) · Enable Add exercises when the draft is ready
- [adjust-effort](#adjust-effort) · Apply the saved weight increment to entry and correction
- [analysis-layout](#analysis-layout) · Arrange the plot and record panel
- [anatomy](#anatomy) · Show worked muscles with a legend or compact illustration
- [archive-expansion](#archive-expansion) · Expand archived Workouts in place
- [archived-copies](#archived-copies) · Choose an archived Program copy to restore
- [assign-workout](#assign-workout) · Add an editable copy to a Program
- [assignment-sources](#assignment-sources) · Add an editable copy to an existing Program
- [attempt-clock](#attempt-clock) · Update elapsed time for one attempt
- [attempt-dates](#attempt-dates) · Label attempt dates without collisions
- [attempt-details](#attempt-details) · Inspect the selected Finished Session below a chart
- [attempt-plot](#attempt-plot) · Draw a responsive line chart of Finished Sessions
- [attempt-selection](#attempt-selection) · Reveal and focus a chart selection on navigation
- [attempt-steps](#attempt-steps) · Step between individual attempts
- [attempt-table](#attempt-table) · Read elapsed time and results for each Workout
- [attempt-target](#attempt-target) · Size the hit area for a single attempt
- [attempt-title](#attempt-title) · Minimize training and identify this attempt
- [availability](#availability) · Explain why training cannot be paused or archived
- [availability-guard](#availability-guard) · Check active training before changing availability
- [award-label](#award-label) · Label recent records with dates
- [benefit](#benefit) · Describe one landing benefit with an icon
- [benefits](#benefits) · Explain the three training collections
- [bookmark-button](#bookmark-button) · Show bookmark state on result cards and previews
- [bookmark-sync](#bookmark-sync) · Synchronize a bookmark with the source card and history
- [breadcrumbs](#breadcrumbs) · Show a slash-separated path back to a parent
- [calendar-grid](#calendar-grid) · Locate dates by weekday and month
- [card-bindings](#card-bindings) · Connect a selected Exercise to its controls
- [cardio-entry](#cardio-entry) · Compare previous Cardio and record one effort
- [cardio-field](#cardio-field) · Enter duration, distance or a supported measurement
- [cardio-fields](#cardio-fields) · Enter or correct Cardio measurements and notes
- [cardio-fields-form](#cardio-fields-form) · Set applicable cardio measurements
- [cardio-lines](#cardio-lines) · Inspect the recorded Cardio occurrences
- [cardio-measurement](#cardio-measurement) · Display one saved measurement or target
- [cardio-measures](#cardio-measures) · Read measurements with their saved units
- [cardio-outcome](#cardio-outcome) · Compare a Cardio occurrence with its target
- [cardio-prescription](#cardio-prescription) · Read captured Cardio targets
- [cardio-rate](#cardio-rate) · Preview average pace and speed
- [cardio-save](#cardio-save) · Use last, save or retry a Cardio result
- [cardio-target](#cardio-target) · Read a compact Cardio target during logging
- [catalog-actions](#catalog-actions) · Choose a scheduled Workout, destination Program or existing copy
- [catalog-choice](#catalog-choice) · Pick one filter value or All
- [catalog-cover](#catalog-cover) · Choose a listing cover or fallback
- [catalog-filters](#catalog-filters) · Search the catalog and preview combined filters in a dialog
- [catalog-grid](#catalog-grid) · Browse public results in a responsive grid or list
- [catalog-scopes](#catalog-scopes) · Choose a source or Exercise type directly
- [chart-action](#chart-action) · Switch between a trend and its accessible table
- [checkbox](#checkbox) · Toggle a checkbox independently
- [choice-group](#choice-group) · Choose one radio option by keyboard
- [choice-label](#choice-label) · Identify a movement beside its thumbnail
- [choice-order](#choice-order) · Move, remove and undo a position or one of its alternatives
- [choose-program](#choose-program) · Find or build the first Program
- [clear-exercise-filters](#clear-exercise-filters) · Clear criteria on older personal Exercise links
- [clock-start](#clock-start) · Start the Active Session elapsed clock
- [collection-heading](#collection-heading) · Identify a collection or its parent section above an item, report or preview
- [collection-layout](#collection-layout) · Remember the selected result layout
- [collection-links](#collection-links) · Reveal Exercise editing or return to the originating list from a report
- [collection-paging](#collection-paging) · Reveal more rows or append fetched result cards and restore focus
- [collection-search](#collection-search) · Search a selected collection
- [collection-tabs](#collection-tabs) · Switch destinations or views and show the current one
- [collection-tile](#collection-tile) · Read a result title, source and facts in one shared card
- [comparison-tag](#comparison-tag) · Compare a result with a previous attempt
- [completed-exercise](#completed-exercise) · Lock and move a completed Exercise
- [completed-run](#completed-run) · Choose what to do after completing a Run
- [completed-today](#completed-today) · Open today’s scheduled finish
- [completion-order](#completion-order) · Read accepted completion order
- [confirm-exercise](#confirm-exercise) · Confirm a reviewed Exercise under its original identity
- [confirm-program](#confirm-program) · Submit Program details with the reviewed snapshot
- [confirm-workout](#confirm-workout) · Publish reviewed Workout advice and choices
- [confirmation](#confirmation) · Confirm or cancel a consequential action
- [copy-fields](#copy-fields) · Choose a Workout to copy and its role
- [correction-dialog](#correction-dialog) · Coordinate saved result review and keyboard retry
- [correction-fields](#correction-fields) · Create a draft from the real effort fields
- [create-menu](#create-menu) · Create a personal Program, Workout or Exercise
- [create-sheet](#create-sheet) · Open Create as a modal choice sheet
- [created-exercise](#created-exercise) · Return a newly created Exercise to its caller
- [current-effort](#current-effort) · Reconcile Exercise progress and selection
- [current-exercise](#current-exercise) · Inspect the current Exercise and open its guide
- [custom-dates](#custom-dates) · Enter From and Through dates
- [custom-range](#custom-range) · Apply a custom training period in a dialog
- [dashboard-columns](#dashboard-columns) · Arrange current training beside weekly activity
- [dashboard-heading](#dashboard-heading) · Greet the signed-in person on their local date
- [day-selection](#day-selection) · Restore the selected day through browser history
- [day-table](#day-table) · Inspect dates and counts in a dialog
- [delete-link](#delete-link) · Request removal of a Finished Session
- [discard-attempt](#discard-attempt) · Discard one Active Session and its saved results
- [discomfort](#discomfort) · Rate an Exercise privately from zero to ten
- [discover-navigation](#discover-navigation) · Open the selected catalog and its personal creation action
- [discover-shortcuts](#discover-shortcuts) · Browse available plans and movements
- [dock-events](#dock-events) · Route numbered set selection and sticky Log
- [draft-actions](#draft-actions) · Keep save, cancel, feedback and optional undo together in a sticky draft footer
- [draft-clearance](#draft-clearance) · Reserve scroll space for a wrapping draft footer
- [draft-covers](#draft-covers) · Choose one of six cover images
- [draft-disclosure](#draft-disclosure) · Align the heading and arrow of an expandable editor section
- [draft-empty](#draft-empty) · Explain how to start an empty Program or Workout draft
- [draft-heading](#draft-heading) · Navigate from the draft and open a template
- [draft-hero](#draft-hero) · Preview the name, workload and selected cover
- [draft-items](#draft-items) · Show the draft count, first-item prompt and controls for adding items
- [draft-order](#draft-order) · Move or remove a draft item by keyboard
- [draft-picker](#draft-picker) · Add existing Workouts or choose Exercises without leaving a draft
- [draft-rotation](#draft-rotation) · Number Regular placements and populate weekday choices
- [draft-row](#draft-row) · Group a draft item with its expandable details
- [draft-summary](#draft-summary) · Update the Program cover, title, workload and recovery preview
- [draft-symbols](#draft-symbols) · Supply order controls and icons for browser-created choices
- [draft-targets](#draft-targets) · Prescribe targets and coaching notes for one Workout choice
- [draft-tools](#draft-tools) · Align the controls for one draft item
- [duration-entry](#duration-entry) · Fill a stopped or previous duration
- [duration-label](#duration-label) · Display a compact planned duration
- [edit-exercise-details](#edit-exercise-details) · Correct personal guidance and demo URL
- [edit-exercise-equipment](#edit-exercise-equipment) · Correct category and equipment requirements together
- [effort-layout](#effort-layout) · Group saved measurements and notes within a selection
- [effort-name](#effort-name) · Name the effort in review and the saved bar
- [effort-notes](#effort-notes) · Read private notes and discomfort ratings
- [effort-records](#effort-records) · Match record badges to individual efforts
- [effort-stepper](#effort-stepper) · Adjust weight, reps or seconds beside a typed value
- [effort-timer](#effort-timer) · Start, pause, resume or stop a Hold or Cardio timer
- [elapsed-clock](#elapsed-clock) · Refresh elapsed training time
- [elapsed-time](#elapsed-time) · Show when training began
- [embedded-creation](#embedded-creation) · Submit a private Exercise without losing the parent draft
- [empty-measure](#empty-measure) · Explain an unavailable Exercise measurement
- [entry-field](#entry-field) · Enter a labeled text, number or multiline value
- [equipment-alternatives](#equipment-alternatives) · Inspect missing equipment and preselected alternatives
- [equipment-disclosure](#equipment-disclosure) · Review required equipment without opening the whole list
- [equipment-form](#equipment-form) · Inspect coverage before changing equipment
- [equipment-preview](#equipment-preview) · Reveal the chosen equipment preview
- [equipment-requirements](#equipment-requirements) · Choose required equipment and accessories
- [equipment-setup](#equipment-setup) · Choose private equipment for a Program
- [equipment-suggestions](#equipment-suggestions) · Suggest required items and summarize checked accessories
- [error-notice](#error-notice) · Explain a failed request and status
- [exercise-actions](#exercise-actions) · Track, archive, copy or reopen an Exercise
- [exercise-anatomy](#exercise-anatomy) · Inspect muscles or supported cardio measurements
- [exercise-art](#exercise-art) · Illustrate an Exercise without repeating its name
- [exercise-artwork](#exercise-artwork) · Identify an Exercise at a glance
- [exercise-author](#exercise-author) · Identify a shared Exercise and reach its public actions
- [exercise-builder](#exercise-builder) · Create a private Exercise in Library or inside a Workout
- [exercise-card](#exercise-card) · Anchor an Exercise by prescribed occurrence
- [exercise-cards](#exercise-cards) · Find Exercises in current performance order
- [exercise-choice-facts](#exercise-choice-facts) · Identify an Exercise in a picker and draft
- [exercise-choices](#exercise-choices) · Choose or Switch a prescribed Exercise
- [exercise-classification](#exercise-classification) · Classify a private Exercise
- [exercise-consent](#exercise-consent) · Approve publishing each private Exercise and alternative
- [exercise-controls](#exercise-controls) · Update Exercise previews and dynamic muscle inputs
- [exercise-facts](#exercise-facts) · Show equipment and category for an Exercise
- [exercise-factsheet](#exercise-factsheet) · Read movement details, instructions and equipment
- [exercise-filters](#exercise-filters) · Narrow Exercise results by equipment, muscles or activity
- [exercise-focus](#exercise-focus) · Identify the main activity or muscles
- [exercise-guidance](#exercise-guidance) · Describe a movement and how to perform it
- [exercise-header](#exercise-header) · Identify private creation and return without saving
- [exercise-identity](#exercise-identity) · Preview the Exercise name, type, equipment and live anatomy
- [exercise-instructions](#exercise-instructions) · Read instructions and equipment during training
- [exercise-jump](#exercise-jump) · Focus an Exercise without leaving training
- [exercise-label](#exercise-label) · Distinguish same-named Exercises by author
- [exercise-link](#exercise-link) · Open the prescribed Exercise by identity
- [exercise-marker](#exercise-marker) · Mark an Exercise record on a line chart
- [exercise-match](#exercise-match) · Render a selectable match with attribution and equipment
- [exercise-measurements](#exercise-measurements) · Select additional supported Cardio measurements
- [exercise-name](#exercise-name) · Name a Personal Exercise
- [exercise-navigation](#exercise-navigation) · Recover the running effort and announce order changes
- [exercise-pages](#exercise-pages) · Page through Exercise results using native links
- [exercise-picker](#exercise-picker) · Find Exercises by scope and supported measurements or start private creation
- [exercise-points](#exercise-points) · Link a measured Exercise point to its recorded details
- [exercise-publication](#exercise-publication) · Manage a personal Exercise publication
- [exercise-release](#exercise-release) · Inspect the exact Exercise revision before publishing
- [exercise-releases](#exercise-releases) · Review all Exercise publications with a plan
- [exercise-replacements](#exercise-replacements) · Replace a private or retired Exercise before sharing
- [exercise-role-guide](#exercise-role-guide) · Explain primary, secondary and tertiary muscle roles
- [exercise-scroll](#exercise-scroll) · Reveal the start of the active Exercise
- [exercise-search](#exercise-search) · Search for one Exercise by name or author
- [exercise-summary](#exercise-summary) · Summarize the selected Exercise
- [exercise-switch](#exercise-switch) · Open a change of Exercise
- [exercise-table](#exercise-table) · Read Exercise history in an accessible table
- [exercise-thumbnail](#exercise-thumbnail) · Illustrate an Exercise in results and choices
- [exercise-trail](#exercise-trail) · Return from an Exercise or its publication preview
- [exercise-trend](#exercise-trend) · Compare Exercise results and inspect individual attempts
- [exercise-value](#exercise-value) · Read the chosen Exercise result
- [exercises-response](#exercises-response) · Compose the Exercises results fragment
- [feedback](#feedback) · Announce validation errors, retry, saving or success feedback
- [field-label](#field-label) · Stack a compact label and control
- [filter-behavior](#filter-behavior) · Preview live counts, apply or dismiss Discover filters
- [filter-chips](#filter-chips) · Show selected criteria and remove one without losing others
- [filter-updates](#filter-updates) · Apply selection changes and recover from failed requests
- [finish-done](#finish-done) · Return to Dashboard after Finish
- [finish-launcher](#finish-launcher) · Open review from the sticky training header
- [finish-navigation](#finish-navigation) · Leave the completion report
- [finish-review](#finish-review) · Review saved results and unsaved changes before Finish
- [finish-status](#finish-status) · Announce a blocked Finish in training
- [focus-follow](#focus-follow) · Follow the next Exercise on completion
- [focused-sessions](#focused-sessions) · Inspect the contributing sessions for a period
- [follow-actions](#follow-actions) · Open or follow a Program from its preview
- [follow-personal](#follow-personal) · Resume following a personal Program
- [followed-programs](#followed-programs) · Prioritize Followed Programs for training
- [frequency-table](#frequency-table) · Read training frequency without a chart
- [frequency-trend](#frequency-trend) · Compare training frequency across periods
- [goal-ring](#goal-ring) · Compare Qualifying Sessions with the weekly target
- [guide-bookmark](#guide-bookmark) · Save a guided Exercise and sync matching positions
- [guide-launch](#guide-launch) · Open guides on replacement cards
- [guide-source](#guide-source) · Identify and save a guided Exercise
- [history-behavior](#history-behavior) · Restore history search, paging and focus
- [history-dialog](#history-dialog) · Choose a Finished Session in a filtered sheet
- [history-empty](#history-empty) · Recover from empty history
- [history-entry](#history-entry) · Open a recent attempt or week
- [history-filters](#history-filters) · Search local history and filter attempts
- [history-link](#history-link) · Open a Workout Session from history or a completed day
- [history-month](#history-month) · Group attempts under their local month
- [history-photo](#history-photo) · Recognize an attempt by its Workout cover
- [history-results](#history-results) · Reveal more matching attempts
- [history-star](#history-star) · Highlight record counts and changes to a prescription
- [history-status](#history-status) · Select one session filter
- [hold-clock](#hold-clock) · Show preparation and hold overtime
- [hold-cues](#hold-cues) · Save preparation and sound or vibration preferences
- [hold-metrics](#hold-metrics) · Show best holds and the winning side
- [hold-preferences](#hold-preferences) · Save hold countdown and cues
- [hold-review](#hold-review) · Review resistance after qualifying holds
- [icon](#icon) · Add a decorative action or navigation icon
- [inline-selection](#inline-selection) · Search, choose and restore one Exercise
- [input-dialog](#input-dialog) · Ask for one value in a one-line input dialog
- [input-dialog-reset](#input-dialog-reset) · Discard edits on dismissal of an input-dialog
- [input-field](#input-field) · Style a native text, numeric, date, multiline or select field
- [keyboard-focus](#keyboard-focus) · Show keyboard location and let people skip navigation
- [landing-hero](#landing-hero) · Introduce the journal to visitors
- [last-result](#last-result) · Read the previous effort beside a target
- [latest-result](#latest-result) · Show the last editable result and submit Undo
- [library-actions](#library-actions) · Align icons and labels on Library publication management actions
- [library-empty](#library-empty) · Explain an empty state and offer Discover or Clear search
- [library-navigation](#library-navigation) · Choose a Library collection and its view
- [library-return](#library-return) · Keep search and result anchors on Library return links
- [library-search](#library-search) · Preserve private collection criteria when searching
- [listing-card](#listing-card) · Open a catalog result or remove a saved bookmark
- [live-measurements](#live-measurements) · Refresh saved Cardio measurements
- [log-label](#log-label) · Label the primary action for the current effort
- [logged-entries](#logged-entries) · Offer one review button per Exercise
- [logged-entry](#logged-entry) · Refresh one logged Exercise after correction
- [logged-review](#logged-review) · Review all logged Exercises and choose a correction
- [logging-dock](#logging-dock) · Reach Log, Order and rest while training
- [main-navigation](#main-navigation) · Move between Dashboard, Library, Progress, Sessions and Discover
- [manage-exercise](#manage-exercise) · Group private Exercise settings and publication
- [measure-menu](#measure-menu) · Pick a measure from the chart title
- [measurement-events](#measurement-events) · Select duration digits and expose invalid fields
- [menu-panel](#menu-panel) · Offer a compact disclosure panel without script
- [metric-card](#metric-card) · Read a summary and select a measure
- [metric-comparison](#metric-comparison) · Compare the applied range with the previous period
- [metric-count](#metric-count) · Format a measured count with its unit
- [metric-dates](#metric-dates) · Label a range of local dates
- [metric-glyph](#metric-glyph) · Identify a metric with its symbol
- [metric-grid](#metric-grid) · Arrange summary cards responsively
- [metric-labels](#metric-labels) · Look up units and Overview captions
- [metric-sparkline](#metric-sparkline) · Preview a trend inside a statistic
- [metric-value](#metric-value) · Read a measurement in compact or detailed form
- [more-totals](#more-totals) · Show additional recorded totals
- [motion](#motion) · Respect reduced motion during presses, hover and scrolling
- [move-focus](#move-focus) · Return focus after a position moves
- [move-position](#move-position) · Move a complete position by keyboard
- [movement-note](#movement-note) · Read instructions attached to this prescription
- [multi-filter](#multi-filter) · Choose multiple goals or available equipment
- [muscle-assignment](#muscle-assignment) · Assign muscle roles against front and back anatomy
- [native-save](#native-save) · Prevent duplicate native submission
- [nested-return](#nested-return) · Return a validated Workout to the parent Program
- [nested-workout](#nested-workout) · Open the Workout editor without submitting the Program
- [next-exercise](#next-exercise) · Reach the next unfinished Exercise on mobile
- [next-targets](#next-targets) · Review future prescriptions without changing previous Sessions
- [on-demand](#on-demand) · Expand manual workouts from a Program link
- [option-actions](#option-actions) · Edit, add alternatives or remove a prescribed movement
- [option-guidance](#option-guidance) · Inspect equipment, muscles and reviewed guidance
- [option-history](#option-history) · Compare previous efforts on a prescribed Exercise
- [order-dialog](#order-dialog) · Jump to or reorder Exercises
- [order-link](#order-link) · Open Exercise order from the dock
- [order-mode](#order-mode) · Open the existing lineup in a dialog
- [order-save](#order-save) · Persist keyboard moves and drag order
- [other-training](#other-training) · Reveal additional Regular Workouts
- [overview-cards](#overview-cards) · Group totals with preceding-period comparisons
- [overview-response](#overview-response) · Compose the Overview results fragment
- [page-frame](#page-frame) · Align the site header, main content and collection headings with responsive spacing
- [period-bar](#period-bar) · Plot a grouped value and its touch target
- [period-date](#period-date) · Label a grouped time axis
- [period-plot](#period-plot) · Inspect a period on the grouped bar chart
- [period-stepper](#period-stepper) · Step between adjacent dates or weeks
- [personal-grid](#personal-grid) · Open personal items in a responsive result grid or list
- [personal-program-card](#personal-program-card) · Identify personal Program status and guidance
- [personal-program-facts](#personal-program-facts) · Summarize workload on a personal Program copy
- [personal-schedule](#personal-schedule) · Assign Regular Workouts to weekdays in a private Personal schedule
- [personal-schedule-controls](#personal-schedule-controls) · Reopen the saved Personal schedule and focus the chosen weekday
- [picker-heading](#picker-heading) · Name a picker and cancel without submitting
- [picker-result](#picker-result) · Show one selectable result with title, art, attribution and detail
- [picker-row](#picker-row) · Choose a dynamic result in a search-and-select picker
- [picker-search](#picker-search) · Search Library or Discover in a draft
- [picker-search-controls](#picker-search-controls) · Change source, Exercise scope or query and cancel a picker
- [placement-fields](#placement-fields) · Assign a Workout role and reminder interval in a Program draft
- [placement-list](#placement-list) · Refresh the ordered Workout disclosures and archive warning
- [placement-order](#placement-order) · Reorder, remove or restore a scheduled Workout placement
- [placement-role](#placement-role) · Explain placement roles and reveal reminder fields
- [placement-template](#placement-template) · Display the cover, number, role and edit controls of one Workout placement
- [plan-breadcrumb](#plan-breadcrumb) · Trace the Workout editor back through its Program
- [plan-close](#plan-close) · Dismiss assignment without saving
- [plan-flag](#plan-flag) · Identify a next placement or Exercise position
- [plan-history](#plan-history) · Arrange searchable plan results with a chart return link
- [plan-link](#plan-link) · Link to a related planning action
- [plan-totals](#plan-totals) · Compare aggregate Workout and Program measures
- [plot-guides](#plot-guides) · Read equal intervals and scale labels
- [plot-hint](#plot-hint) · Explain chart legends and selection
- [plot-target](#plot-target) · Select a chart column even at zero
- [preference-fields](#preference-fields) · Choose session goal, weight increment and hold timer cues
- [preference-link](#preference-link) · Open a Program setting with its current value
- [preference-list](#preference-list) · Group personal Program settings
- [preference-save](#preference-save) · Save a Program preference once
- [preference-sheet](#preference-sheet) · Dismiss a Program preference or submit its form
- [preference-toast](#preference-toast) · Announce a successful preferences save
- [prescription-change](#prescription-change) · Explain changes from the preceding prescription
- [prescription-editor](#prescription-editor) · Add or change a prescribed Exercise
- [preview-banner](#preview-banner) · Display the cover on a shared Program or Workout
- [preview-bookmark](#preview-bookmark) · Save a listing or remove it from its preview
- [preview-credit](#preview-credit) · Identify a publication by source, author and revision
- [preview-dialog](#preview-dialog) · Mount the shared preview dialog and load its behavior
- [preview-host](#preview-host) · Provide a dialog target for saved results
- [preview-muscles](#preview-muscles) · Inspect muscle focus across Workout alternatives
- [preview-navigation](#preview-navigation) · Open fetched previews and restore history, focus and scroll
- [preview-position](#preview-position) · Compare numbered Exercise choices and inspect guidance
- [preview-return](#preview-return) · Return to a filtered Discover collection
- [preview-sequence](#preview-sequence) · Expand Workouts grouped by role or in draft order
- [preview-sheet](#preview-sheet) · Read a catalog item directly or inside a dialog
- [preview-targets](#preview-targets) · Read sets, effort units and rest for a published Exercise
- [preview-title](#preview-title) · Name the current preview for readers and keyboards
- [primary-action](#primary-action) · Emphasize the primary action · submit, save, follow a link or open a disclosure
- [private-decisions](#private-decisions) · Resolve private Exercise choices or cancel
- [private-editor](#private-editor) · Open private Exercise creation without navigating away from a Workout
- [private-label](#private-label) · Mark a private Exercise
- [private-report](#private-report) · Report a reviewed revision confidentially and acknowledge receipt
- [program-audience](#program-audience) · Describe training goals, experience and frequency
- [program-basics](#program-basics) · Describe a Program and its duration
- [program-cover](#program-cover) · Identify a personal Program and open Progress or Runs
- [program-draft](#program-draft) · Initialize the unsaved Program and its placement editors
- [program-facts](#program-facts) · Summarize published frequency and Workout counts
- [program-fields](#program-fields) · Pair two related Program fields in a responsive grid
- [program-form](#program-form) · Submit Program details and ordered placements under one draft identity
- [program-goals](#program-goals) · Summarize training goals
- [program-guidance](#program-guidance) · Read the Program description and Progression
- [program-header](#program-header) · Identify a Followed Program and its Run
- [program-management](#program-management) · Publish, archive or stop following
- [program-options](#program-options) · Expand the featured Program summary
- [program-overview](#program-overview) · Inspect a shared Program before following
- [program-placement](#program-placement) · Open or start a Workout placement and check reminders
- [program-preferences](#program-preferences) · Reset and focus Program preference dialogs
- [program-replacement](#program-replacement) · Replace a Program draft from a template and undo replacement
- [program-review](#program-review) · Compare a Program snapshot with its publication details
- [program-rotation](#program-rotation) · Browse active and archived Workout placements
- [program-save](#program-save) · Save a Program draft and announce rejected fields
- [program-settings](#program-settings) · Open Program settings and the weekly schedule
- [program-snapshot](#program-snapshot) · Review shared Program progression and Workout sequence
- [program-summary](#program-summary) · Read a shared Program title, workload, goals and rest days
- [program-template](#program-template) · Preview a Program template before applying it
- [program-totals](#program-totals) · Count personal Workouts and Exercise positions
- [program-trend](#program-trend) · Inspect Program training by local week
- [program-week](#program-week) · Check Program assignments and completions by day
- [programs-response](#programs-response) · Compose the Programs results fragment
- [progress-behavior](#progress-behavior) · Initialize a replacement view and return focus
- [progress-cardio](#progress-cardio) · Summarize Cardio separately on Overview
- [progress-empty](#progress-empty) · Recover from missing training results
- [progress-enhancement](#progress-enhancement) · Show chart and calendar tooltips in the current result view
- [progress-exercise](#progress-exercise) · Search completed Exercises or narrow an Exercise history
- [progress-filters](#progress-filters) · Filter the full or partial progress response
- [progress-header](#progress-header) · Navigate training history and set a period
- [progress-heading-close](#progress-heading-close) · Dismiss a Progress dialog inside a filter form
- [progress-labels](#progress-labels) · Shorten chart labels while retaining full names
- [progress-link](#progress-link) · Follow a training result or inspect more detail
- [progress-matches](#progress-matches) · Choose an Exercise from full-page search results
- [progress-measures](#progress-measures) · Offer chart metrics as a button group
- [progress-navigation](#progress-navigation) · Restore Progress filters and session history
- [progress-picker](#progress-picker) · Search and select a history subject
- [progress-plots](#progress-plots) · Navigate chart and calendar dates with arrow keys
- [progress-program](#progress-program) · Limit weekly totals to a Program Run
- [progress-switch](#progress-switch) · Select a training interval or chart measure
- [progress-table](#progress-table) · Read aligned Progress columns
- [progress-workout](#progress-workout) · Select a Workout in the native form
- [progression-guide](#progression-guide) · Read Program progression from the queue
- [progression-notes](#progression-notes) · Edit private progression guidance
- [public-author](#public-author) · Choose the public author name
- [publication-action-row](#publication-action-row) · Lay out revision decisions and cancel actions
- [publication-actions](#publication-actions) · Confirm publication or cancel safely
- [publication-field](#publication-field) · Stack labels and publishing fields
- [publication-heading](#publication-heading) · Identify the Community item and explain visibility
- [publication-kind](#publication-kind) · Mark Community publication type
- [publication-panel](#publication-panel) · Group public details for approval
- [publication-proof](#publication-proof) · Submit reviewed digest and approved Exercise identities
- [publication-review](#publication-review) · Arrange publication decisions alongside review
- [publish-workout-link](#publish-workout-link) · Open publication review for an independent Workout
- [published-exercises](#published-exercises) · Manage Exercise listings while keeping private originals separate
- [published-plans](#published-plans) · Review published plans, aggregate counts and owner actions
- [published-rest](#published-rest) · Check recommended rest days
- [published-tile](#published-tile) · Open a publication or manage it after withdrawal
- [queue-refresh](#queue-refresh) · Refresh the queue and preserve keyboard focus
- [queue-row](#queue-row) · Build an Exercise jump link, badge and permitted moves
- [range-field](#range-field) · Choose a date range without scripting
- [rating-save](#rating-save) · Save a private discomfort rating
- [recent-sessions](#recent-sessions) · Reopen recent Finished Sessions
- [record-amount](#record-amount) · Show a record value and improvement
- [record-award](#record-award) · Open the session that earned a personal record
- [record-dialog](#record-dialog) · Inspect all personal records in the range
- [record-highlights](#record-highlights) · Find recent personal records and their reports
- [record-summary](#record-summary) · Read a personal record against its previous best
- [recovery-actions](#recovery-actions) · Return from an error or recover a rejected submission
- [recovery-fields](#recovery-fields) · Set Program recovery and progression
- [reminder-cadence](#reminder-cadence) · Show fields and units for the selected reminder rule
- [reminder-date](#reminder-date) · Snooze a due reminder to a selected date
- [reminder-dialog](#reminder-dialog) · Promote reminder disclosures to a sheet
- [reminder-enhancement](#reminder-enhancement) · Move existing disclosure controls into a modal
- [reminder-fields](#reminder-fields) · Choose a Supplementary cadence, weekdays and preferred placement
- [reminder-list](#reminder-list) · Group due, upcoming and on-demand placements
- [reminder-option](#reminder-option) · Reveal actions for one reminder
- [reminder-options](#reminder-options) · Defer, skip, edit or disable a Supplementary reminder
- [reminder-reset](#reminder-reset) · Confirm a reminder reset before submitting
- [reminder-row](#reminder-row) · Review a Supplementary reminder and start the placement
- [reminder-start](#reminder-start) · Start a Supplementary Workout directly
- [reminder-summary](#reminder-summary) · Open saved reminder settings from a placement link
- [reminder-toggle](#reminder-toggle) · Expand a counted reminder group
- [reminder-weekdays](#reminder-weekdays) · Select fixed weekdays for a Supplementary Workout
- [remove-bookmark](#remove-bookmark) · Remove a saved listing from Library
- [reorder-toggle](#reorder-toggle) · Switch queue interaction mode
- [report-actions](#report-actions) · Open the plan or its Progress
- [report-awards](#report-awards) · Identify winning occurrences
- [report-comparison](#report-comparison) · Compare the previous qualifying attempt
- [report-controls](#report-controls) · Expand results and open deletion confirmation
- [report-cover](#report-cover) · Identify a finished attempt
- [report-dose](#report-dose) · Read a captured strength target
- [report-exercise](#report-exercise) · Inspect one performed Exercise occurrence
- [report-frame](#report-frame) · Constrain the Finished Session reading width
- [report-grid](#report-grid) · Arrange a Finished Session report below the visit handoff
- [report-next](#report-next) · Review future targets from a report
- [report-notes](#report-notes) · Read saved session notes
- [report-records](#report-records) · Open winning measures from an attempt
- [report-results](#report-results) · Review the ordered Exercise list
- [report-sets](#report-sets) · Read saved set and side outcomes
- [report-totals](#report-totals) · Separate training time from effort totals
- [resistance-review](#resistance-review) · Confirm resistance after three successful holds
- [resistance-steps](#resistance-steps) · Adjust the proposed weight by one preferred increment
- [rest-actions](#rest-actions) · Extend or skip prescribed rest
- [rest-advice](#rest-advice) · Explain the suggested return after rest
- [rest-clock](#rest-clock) · Count down, extend or skip prescribed rest
- [rest-marker](#rest-marker) · Carry the accepted completion time into rest
- [rest-preview](#rest-preview) · Preview the Return date after a Regular Workout · rest days
- [restart-options](#restart-options) · Keep personal edits or adopt a revision
- [restart-reminders](#restart-reminders) · Restore selected Supplementary schedules
- [restart-review](#restart-review) · Review a published revision before restarting
- [result-count](#result-count) · Announce result count and choose layout
- [result-editor](#result-editor) · Review and correct a saved effort and discomfort
- [result-history](#result-history) · Browse recent attempts or training weeks
- [result-line](#result-line) · Select a saved effort for correction
- [resume-action](#resume-action) · Resume an Active Session by attempt ID
- [resume-links](#resume-links) · Return to active attempts above page content
- [return-review](#return-review) · Restore the all logged review after navigation
- [review-dialog](#review-dialog) · Open review or edit the retained draft
- [review-events](#review-events) · Connect Finish and Back to review
- [review-list](#review-list) · Build the logged Exercise list in training order
- [review-return](#review-return) · Go back to review after revisiting an Exercise
- [review-totals](#review-totals) · Compare accepted totals before Finish
- [review-values](#review-values) · Refresh saved totals, pending work and draft warnings
- [reviewed-details](#reviewed-details) · Read guidance from a reviewed Exercise revision
- [revision-changes](#revision-changes) · Read revision differences including unchanged sections
- [revision-notice](#revision-notice) · Explain available publication changes before restart
- [revision-review](#revision-review) · Compare Program changes before choosing a Run
- [routine-cover](#routine-cover) · Identify the Workout, role and workload
- [routine-latest](#routine-latest) · Open the last Session for this Workout
- [routine-layout](#routine-layout) · Inspect Exercise order beside muscle focus
- [routine-links](#routine-links) · Open Progress or manage the relationship to Library
- [routine-option](#routine-option) · Identify a movement and open its details
- [routine-position](#routine-position) · Group alternatives at a prescribed position
- [routine-selection](#routine-selection) · Choose Tendon Health reminders before following
- [routine-start](#routine-start) · Start or restore the current Workout
- [routine-targets](#routine-targets) · Read sets, effort, rest, units and notes
- [run-decisions](#run-decisions) · Confirm stop, completion or archive
- [run-dialogs](#run-dialogs) · Open Run history or a guarded confirmation
- [run-history](#run-history) · Inspect previous Runs and open their Progress
- [run-pause](#run-pause) · Pause or resume the current Program Run
- [run-status](#run-status) · Show Program week and availability
- [running-effort](#running-effort) · Find the active effort for Finish
- [saved-bar](#saved-bar) · Edit or undo the latest eligible result
- [saved-event](#saved-event) · Announce accepted result revisions
- [saved-grid](#saved-grid) · Review bookmarked results with removal controls
- [saved-measurements](#saved-measurements) · Read saved Cardio measurements and notes
- [saved-message](#saved-message) · Summarize the latest result
- [saved-values](#saved-values) · Describe the saved result in review
- [saving](#saving) · Mark an action as saving without changing its name
- [schedule-actions](#schedule-actions) · Wrap schedule actions in a narrow sheet
- [schedule-controls](#schedule-controls) · Enable schedule editors and paired starts
- [schedule-description](#schedule-description) · Explain the next step in a training sheet
- [schedule-link](#schedule-link) · Clear or reset schedule choices
- [schedule-save](#schedule-save) · Save a private schedule once
- [scheduled-copies](#scheduled-copies) · Start a scheduled copy from its Library source
- [scope-field](#scope-field) · Restrict Exercise history by plan
- [scope-toggle](#scope-toggle) · Show or hide secondary filters on phones
- [secondary-action](#secondary-action) · Offer a secondary or cancel action
- [select-field](#select-field) · Choose a single value with a label and description
- [select-form](#select-form) · Save one required select choice
- [selected-movement](#selected-movement) · Review or clear a selected Exercise
- [selection-gradient](#selection-gradient) · Highlight the active chart column
- [series-gradient](#series-gradient) · Shade the area below a line series
- [session-duration](#session-duration) · Format training durations
- [session-exercise-link](#session-exercise-link) · Open the movement recorded in a Session
- [session-icon](#session-icon) · Clone a training icon
- [session-notes](#session-notes) · Edit optional Session notes before finishing
- [session-sheet](#session-sheet) · Wait for target review or start recovery
- [set-comparison](#set-comparison) · Compare previous performance with a rep target
- [set-completion](#set-completion) · Count completed sets for each Exercise
- [set-fields](#set-fields) · Pair load and performance for a Session Set
- [set-history](#set-history) · Choose the comparison for an effort
- [set-notes](#set-notes) · Enter optional set notes or RPE
- [set-position](#set-position) · Identify progress and copy the last effort
- [set-row](#set-row) · Group one Session Set and its live status
- [set-save](#set-save) · Log a Session Set or retry a correction
- [set-strip](#set-strip) · Choose a numbered Session Set
- [set-summary](#set-summary) · Summarize recorded sets in history
- [settings-list](#settings-list) · Expand a list of settings
- [settings-panels](#settings-panels) · Review time zone and save account settings independently
- [setup-contents](#setup-contents) · Inspect selected setup contents
- [setup-coverage](#setup-coverage) · Measure positions with a compatible alternative
- [setup-inventories](#setup-inventories) · Compare equipment setups and accessories
- [sheet-display](#sheet-display) · Focus a loaded session sheet
- [sheet-error](#sheet-error) · Recover from a failed sheet request
- [sheet-heading](#sheet-heading) · Title and close a choice sheet
- [sheet-open](#sheet-open) · Show a session sheet
- [sign-in](#sign-in) · Sign in with Google
- [site-header](#site-header) · Return home and reach private destinations or sign in
- [skipped-efforts](#skipped-efforts) · Reveal unfinished exercises before Finish
- [source-comparison](#source-comparison) · Compare a placement with its Library source
- [source-decision](#source-decision) · Keep a placement or adopt the reviewed source
- [source-version](#source-version) · Read a complete side of the source comparison
- [start-conflict](#start-conflict) · Resolve conflicting Workout starts
- [start-request](#start-request) · Resolve a Workout or visit start without duplicate requests
- [streak-summaries](#streak-summaries) · Read weekly consistency below the calendar
- [strength-fields](#strength-fields) · Set strength targets for one Exercise
- [strength-lines](#strength-lines) · Inspect individual sets by position and side
- [subject-description](#subject-description) · Disambiguate similarly named history choices
- [subject-options](#subject-options) · Choose a filtered history result
- [subject-picture](#subject-picture) · Recognize a subject by its picture
- [subject-search](#subject-search) · Place a search icon inside a Progress picker
- [summary-stat](#summary-stat) · Label a saved session total
- [surfaces](#surfaces) · Group content on cards and give panels depth
- [switch-request](#switch-request) · Switch Exercise by prescribed option ID
- [tab-position](#tab-position) · Center the active collection link on narrow screens
- [target-actions](#target-actions) · Review, cancel, go back or apply targets
- [target-diff](#target-diff) · Check an individual proposed change
- [target-edit](#target-edit) · Count changed choices and apply weight steps
- [target-entry](#target-entry) · Compare a prescription with its last result
- [target-fields](#target-fields) · Propose next targets and nudge resistance
- [target-label](#target-label) · Read a strength target in reps or seconds
- [target-name](#target-name) · Identify an Exercise in next targets
- [target-restore](#target-restore) · Initialize a direct review or restored Workout
- [target-review](#target-review) · Load and navigate next targets as a sheet
- [target-saved](#target-saved) · Announce a confirmed target update
- [target-summary](#target-summary) · Preview changed prescription units in place
- [template-actions](#template-actions) · Return to results or replace a draft after review
- [template-picker](#template-picker) · Compare templates before replacing a draft
- [template-return](#template-return) · Reopen a template from browser history
- [template-selection](#template-selection) · Filter templates, load a preview, replace a draft and undo
- [template-undo](#template-undo) · Offer Undo after replacing an unsaved draft
- [theme](#theme) · Choose a semantic color or cover and restore the saved theme before paint
- [theme-behavior](#theme-behavior) · Update theme action labels and remember appearance locally
- [theme-switch](#theme-switch) · Switch between light and dark appearance
- [timer-bindings](#timer-bindings) · Connect clocks and Finish to the active session
- [timer-change](#timer-change) · Request a timer action and show errors
- [timer-clock](#timer-clock) · Update both live clocks through preparation and overtime
- [timer-control](#timer-control) · Bind timer actions to the correct effort
- [timer-cue](#timer-cue) · Signal hold start or target
- [timer-decision](#timer-decision) · Finish with a running effort or return to training
- [timer-duration](#timer-duration) · Format effort time
- [timer-finish](#timer-finish) · Submit a reviewed timer decision safely
- [timer-refresh](#timer-refresh) · Offer Refresh session after another tab changes exercise
- [timer-review](#timer-review) · Identify the running effort during Finish
- [timer-snapshot](#timer-snapshot) · Restore effort controls and keyboard focus
- [toggle-targets](#toggle-targets) · Expand or collapse all target disclosures
- [training-action](#training-action) · Start or resume training in a recommendation
- [training-calendar](#training-calendar) · Browse the last year of local training
- [training-card](#training-card) · Group one Program’s recommended training
- [training-choices](#training-choices) · Review available starts within one Program
- [training-counts](#training-counts) · Open personal Programs, Workouts and Exercises by count
- [training-day](#training-day) · Inspect completed and scheduled training for one date
- [training-decision](#training-decision) · Keep training or confirm the end of an attempt
- [training-disclosure](#training-disclosure) · Expand a compact review beside a training summary
- [training-frame](#training-frame) · Keep the active logger and queue reachable
- [training-heading](#training-heading) · Name and dismiss an Active Session dialog
- [training-links](#training-links) · Open Program details and scheduling from training
- [training-menu](#training-menu) · Activate training options and dismiss dialogs
- [training-option](#training-option) · Launch one training action
- [training-preferences](#training-preferences) · Change training preferences without leaving the Exercise
- [training-preview](#training-preview) · Preview or pair a featured Workout
- [training-progress](#training-progress) · Open options and show Workout progress
- [training-setup](#training-setup) · Connect Active Session controls to accepted result changes
- [training-start](#training-start) · Announce pending starts and restore retry focus
- [training-suggestions](#training-suggestions) · Return to training from Dashboard or Current
- [training-symbols](#training-symbols) · Supply icons to generated training controls
- [training-target](#training-target) · Read the prescribed dose during training
- [training-title](#training-title) · Highlight training links on hover and keyboard focus
- [training-week](#training-week) · Choose a weekday to edit the Current schedule
- [trend-heading](#trend-heading) · Show the latest result and choose a chart measure
- [trend-series](#trend-series) · Draw contiguous line segments against a labeled scale
- [typography](#typography) · Set body copy, headings and compact tags
- [unavailable-programs](#unavailable-programs) · Remove withdrawn Programs from Saved
- [undo-result](#undo-result) · Reopen an eligible result after Undo
- [upcoming-action](#upcoming-action) · Generate next Exercise and return to timer actions
- [use-previous-cardio](#use-previous-cardio) · Copy applicable Cardio values
- [variation-credit](#variation-credit) · Credit the original plan and public author
- [visit-fallback](#visit-fallback) · Pair a Regular Workout without scripts
- [visit-handoff](#visit-handoff) · Continue or end a paired visit
- [visit-order](#visit-order) · Put a Supplementary Workout before or after regular training
- [visit-picker](#visit-picker) · Generate Regular Workout options and choose a visit start
- [visit-planner](#visit-planner) · Arrange Workouts for one visit
- [visit-preview](#visit-preview) · Preview ordered Workouts and total duration
- [visit-start](#visit-start) · Start the planned visit once
- [visit-trigger](#visit-trigger) · Supply a Regular Workout to the visit planner
- [week-picker](#week-picker) · Select a day of the current training week
- [week-result](#week-result) · Read a weekly Program total
- [week-summary](#week-summary) · Summarize this training week
- [week-table](#week-table) · Inspect contributing Program weeks as rows
- [weekly-goal](#weekly-goal) · Save the weekly session target
- [weekly-schedule](#weekly-schedule) · Assign Regular Workouts to weekdays beside recovery and progression
- [weight-step](#weight-step) · Save weight increment
- [weight-suggestions](#weight-suggestions) · Suggest the most recent earlier weight
- [withdraw-listing](#withdraw-listing) · Withdraw only the reviewed revision
- [workload](#workload) · Count sets and time without adding alternative prescriptions together
- [workout-action](#workout-action) · Align catalog Workout decisions
- [workout-advice](#workout-advice) · Read Workout source credit and recommended use
- [workout-advice-form](#workout-advice-form) · Choose public Workout usage and frequency advice
- [workout-anatomy](#workout-anatomy) · Inspect muscles covered by the Workout
- [workout-badge](#workout-badge) · Distinguish a Workout template from publication review
- [workout-basics](#workout-basics) · Describe a Workout and its Program role
- [workout-button](#workout-button) · Open the picker from an Exercise choice
- [workout-caption](#workout-caption) · Update the cover, title and Exercise count as values change
- [workout-clock](#workout-clock) · Read a duration for the live workload and target summary
- [workout-cover](#workout-cover) · Summarize a Workout template or publication review
- [workout-dialogs](#workout-dialogs) · Open Workout actions or reveal a linked option
- [workout-dose](#workout-dose) · Summarize one choice with its units and side prescription
- [workout-draft](#workout-draft) · Initialize the live Workout draft and clear corrected errors
- [workout-fields](#workout-fields) · Arrange Workout metadata and reminder inputs
- [workout-form](#workout-form) · Submit one Workout prescription with its draft identity
- [workout-icon](#workout-icon) · Clone the named symbol for a dynamic draft action
- [workout-label](#workout-label) · Identify Workout focus
- [workout-layout](#workout-layout) · Place Workout creation before other ways to add a placement
- [workout-links](#workout-links) · Jump to Program selection or Workout Progress
- [workout-list](#workout-list) · Rebuild positions and restore keyboard focus after a change
- [workout-management](#workout-management) · Archive or remove a Workout
- [workout-metadata](#workout-metadata) · Edit cover, name, notes and Program role
- [workout-metrics](#workout-metrics) · Compare the workload of a Workout before choosing it
- [workout-options](#workout-options) · Inspect the current Workout and training options
- [workout-overview](#workout-overview) · Read published Workout facts, alternatives and fit
- [workout-picker](#workout-picker) · Append Workout copies to a Program draft
- [workout-points](#workout-points) · Link Workout points to prescription history
- [workout-position](#workout-position) · Disclose the ordered alternatives and targets for one position
- [workout-queue](#workout-queue) · Inspect the Workout queue and switch reorder mode
- [workout-recovery](#workout-recovery) · Restore a Workout or undo template replacement
- [workout-save](#workout-save) · Validate or save one Workout and recover from rejection
- [workout-settings](#workout-settings) · Expand metadata and reminder options
- [workout-snapshot](#workout-snapshot) · Check Workout positions and public recommendations
- [workout-start](#workout-start) · Start independently or create a personal Workout copy
- [workout-suggestion](#workout-suggestion) · Recommend a Workout or resume the active attempt
- [workout-summary](#workout-summary) · Summarize Exercise count and workload
- [workout-template](#workout-template) · Preview a Workout template before applying it
- [workout-trail](#workout-trail) · Return from Workout publication to the right collection
- [workout-trend](#workout-trend) · Compare one Workout over time
- [workouts-response](#workouts-response) · Compose the Workouts results fragment

## One-line input dialog · Ask for one value · simple single-line scalar entry

One dedicated production entry dialog. Library → Programs → open a non-archived Program on its ordinary Workouts view (also reachable from the training card) → Program settings → Recovery (No rest delay or rest days) → Rest between workouts.

After script activation the optional integer resets to saved or blank on open. Enter 0–999999 for the live return preview, then Save rest days, or dismiss with Close, Escape or outside click.

Use [input-dialog](#input-dialog) for text and number entry. Program settings supplies the rest-preview data and POST destination. Program editor Rest days is inline. No native prompts or additional JavaScript-created entry dialogs found. Two separate local examples exercise text and number entry in the gallery.

[components/input_dialog.html:1](../app/frontend/templates/components/input_dialog.html#L1), [create.css:83](../app/frontend/create.css#L83), [programs/_preferences.html:106](../app/frontend/templates/programs/_preferences.html#L106), [static/program-detail.js:15](../app/frontend/static/program-detail.js#L15), [plans.css:236](../app/frontend/plans.css#L236)

Verify with `e2e/test_ui_regressions.py::test_shared_input_dialog_change`. Compare these alternatives.

- **Single choice** Same Program → Equipment → Equipment setup → My setup → Save setup or Close. One scalar select with fixed options and coverage details (equipment-setup), no typed entry.
- **Date subform** Dashboard or Library → Current → due Supplementary Workout → Reminder options → Defer to a date → Defer reminder. One date in a menu alongside Tomorrow, Skip, Edit and Disable, inline without script (reminder-date). Use input-field with type=date.
- **Picker** Add Exercises or Workouts, template and Progress search-and-select pickers accept results, never the query (picker-result, progress-picker).
- **Notes** Program → Progression and Workout options → Workout notes use multiline entry (progression-notes, session-notes).
- **Decision** Delete session, discard Workout or complete Run need confirmation only (confirmation, discard-attempt, run-decisions).
- **Group** Account and training preferences, weekly schedule, Add to program, embedded editors and Custom dates (From and Through) are multi-field forms. Next targets and result corrections can include multiple measurements and notes even if collapsed.

## Registered components

### account-behavior

Open the account template, return focus and save preferences

- static/account.js · current · [static/account.js:1](../app/frontend/static/account.js#L1)
- **Inputs** Account summary, template, optional Dashboard goal, server response
- **Variants** Menu, preferences from menu, preferences from goal
- **States** Back, Escape, retry, saved, dismissed
- **Constraints** Only adopt saved values from the server. Keep the time zone draft.
- **Alternatives** native-save for ordinary POST forms.
- **Example** [static/account.js:142](../app/frontend/static/account.js#L142)
- No live example
- **Consumers** [static/account.js:142](../app/frontend/static/account.js#L142)
- **Verify** `e2e/test_weekly_goal.py::test_account_keyboard_and_saved_values`

### account-links

Review settings, saved Programs and preferences or sign out

- _account.html · current · [_account.html:22](../app/frontend/templates/_account.html#L22)
- **Inputs** Current time zone, weekly goal and weight step
- **Variants** Disclosure or enhanced account sheet
- **States** Saved summary, keyboard focus, logout POST
- **Constraints** Keep Settings and logout reachable without script.
- **Alternatives** Use account-sheet to edit values.
- **Example** [_account.html:17](../app/frontend/templates/_account.html#L17)
- No live example
- **Consumers** [_account.html:17](../app/frontend/templates/_account.html#L17)
- **Verify** `e2e/test_access_and_dashboard.py::test_local_sign_in_sign_out_navigation_and_theme`

### account-menu

Open account controls by username

- _account.html · current · [_account.html:1](../app/frontend/templates/_account.html#L1)
- **Inputs** Current user
- **Variants** Avatar, first name and disclosure
- **States** Closed, expanded, keyboard focus
- **Constraints** Use a nonempty accessible label even without a name.
- **Alternatives** Main navigation is for training destinations.
- **Example** [components/shell.html:10](../app/frontend/templates/components/shell.html#L10)
- No live example
- **Consumers** [components/shell.html:10](../app/frontend/templates/components/shell.html#L10)
- **Verify** `e2e/test_access_and_dashboard.py::test_theme_and_account_keyboard_navigation`

### account-sheet

Edit training preferences together from Dashboard or account

- _account.html · current · [_account.html:87](../app/frontend/templates/_account.html#L87)
- **Inputs** Current user and full account name
- **Variants** Shared choice sheet with history-aware close and combined POST
- **States** Menu, editing, pending, rejected, saved
- **Constraints** Use sheet-heading and keep the editor outside other forms.
- **Alternatives** input-dialog accepts one scalar only.
- **Example** [_account.html:18](../app/frontend/templates/_account.html#L18)
- No live example
- **Consumers** [_account.html:18](../app/frontend/templates/_account.html#L18)
- **Verify** `e2e/test_weekly_goal.py::test_account_keyboard_and_saved_values`

### action

Navigate, submit, cancel or perform a secondary or destructive action

- Shared controls · current · [components/forms.html:1](../app/frontend/templates/components/forms.html#L1)
- **Inputs** Label, mode, optional href or symbol, disabled, busy and autofocus flags
- **Variants** href creates a link. Preview mode keeps a compact Back link intact when moved into a dialog. Default button never submits. Explicit submit posts, cancel closes a dialog, destructive confirms a POST.
- **States** Enabled, disabled, busy with stable name
- **Constraints** Use cancel only inside a dialog. Links are always active. Use an explicit type on raw buttons because omitted type submits inside forms.
- **Alternatives** Use primary-action or secondary-action directly for native markup.
- **Example** [components/choice_sheet.html:72](../app/frontend/templates/components/choice_sheet.html#L72)
- [Local gallery](http://127.0.0.1:8023/#action) · [Scenario](gallery/action.html) · Button, Link, Submit, Disabled, Busy, Destructive, Cancel
- **Consumers** [_account.html:105](../app/frontend/templates/_account.html#L105), [_hold_preferences.html:14](../app/frontend/templates/_hold_preferences.html#L14), [_weight_step.html:14](../app/frontend/templates/_weight_step.html#L14), [components/choice_sheet.html:72](../app/frontend/templates/components/choice_sheet.html#L72), [components/choice_sheet.html:73](../app/frontend/templates/components/choice_sheet.html#L73), [components/collections.html:74](../app/frontend/templates/components/collections.html#L74), [components/draft_actions.html:79](../app/frontend/templates/components/draft_actions.html#L79), [components/forms.html:91](../app/frontend/templates/components/forms.html#L91), [components/input_dialog.html:20](../app/frontend/templates/components/input_dialog.html#L20), [components/preferences.html:45](../app/frontend/templates/components/preferences.html#L45), [components/preview_sheet.html:81](../app/frontend/templates/components/preview_sheet.html#L81), [components/publication.html:16](../app/frontend/templates/components/publication.html#L16), [components/publication.html:17](../app/frontend/templates/components/publication.html#L17), [exercises/_management.html:46](../app/frontend/templates/exercises/_management.html#L46), [exercises/_management.html:88](../app/frontend/templates/exercises/_management.html#L88), [programs/_details.html:8](../app/frontend/templates/programs/_details.html#L8), [programs/_details.html:84](../app/frontend/templates/programs/_details.html#L84), [programs/_follow_actions.html:21](../app/frontend/templates/programs/_follow_actions.html#L21), [programs/_preferences.html:4](../app/frontend/templates/programs/_preferences.html#L4), [programs/restart_options.html:73](../app/frontend/templates/programs/restart_options.html#L73), [progress/_controls_script.html:8](../app/frontend/templates/progress/_controls_script.html#L8), [progress/_filters.html:74](../app/frontend/templates/progress/_filters.html#L74), [progress/_filters.html:77](../app/frontend/templates/progress/_filters.html#L77), [sessions/_review.html:86](../app/frontend/templates/sessions/_review.html#L86)
- **Verify** `e2e/test_ui_gallery.py::test_gallery_form_actions`

### action-label

Explain a choice with an icon, title, hint and arrow

- components/choice_sheet.html · current · [components/choice_sheet.html:90](../app/frontend/templates/components/choice_sheet.html#L90)
- **Inputs** Symbol, text and optional hint id
- **Variants** Create, scheduled training, Run history or reminder options
- **States** Available link or submit
- **Constraints** Keep the destination and accessible description on the native action.
- **Alternatives** Sheet-heading dismisses the sheet.
- **Example** [home/_reminders.html:39](../app/frontend/templates/home/_reminders.html#L39)
- No live example
- **Consumers** [components/create.html:16](../app/frontend/templates/components/create.html#L16), [home/_reminders.html:39](../app/frontend/templates/home/_reminders.html#L39), [home/_reminders.html:47](../app/frontend/templates/home/_reminders.html#L47), [home/_reminders.html:51](../app/frontend/templates/home/_reminders.html#L51), [home/_reminders.html:59](../app/frontend/templates/home/_reminders.html#L59), [home/_week.html:51](../app/frontend/templates/home/_week.html#L51), [programs/_runs.html:34](../app/frontend/templates/programs/_runs.html#L34)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### active-training

Show saved effort progress for each Active Session

- home/_suggestions.html · current · [home/_suggestions.html:10](../app/frontend/templates/home/_suggestions.html#L10)
- **Inputs** Attempts, saved and total efforts and Resume controls
- **Variants** Program or independent cover
- **States** No efforts, partial or complete
- **Constraints** Omit progress without a denominator.
- **Alternatives** Resume-links uses compact elapsed links.
- **Example** [home/_training.html:4](../app/frontend/templates/home/_training.html#L4)
- No live example
- **Consumers** [home/_training.html:4](../app/frontend/templates/home/_training.html#L4)
- **Verify** `e2e/test_training_propagation.py::test_training_propagation`

### activity-bars

Open a specific week in Progress

- home/_dashboard.html · current · [home/_dashboard.html:65](../app/frontend/templates/home/_dashboard.html#L65)
- **Inputs** Monday totals and inclusive date span
- **Variants** Bars with alternating dates
- **States** Populated or empty weeks
- **Constraints** Bound bars to 0–96 pixels with a nonzero denominator.
- **Alternatives** Goal-ring compares one week to a target.
- **Example** [home/_dashboard.html:60](../app/frontend/templates/home/_dashboard.html#L60)
- No live example
- **Consumers** [home/_dashboard.html:60](../app/frontend/templates/home/_dashboard.html#L60)
- **Verify** `e2e/test_weekly_goal.py::test_weekly_goal_and_day_links`

### activity-date

Open one calendar date by keyboard or pointer

- Progress · current · [progress/_calendar.html:78](../app/frontend/templates/progress/_calendar.html#L78)
- **Inputs** Date, count, focus and calendar URL
- **Variants** Current day or another date
- **States** Empty, completed or selected
- **Constraints** Announce date and count, highlight only the active tile.
- **Alternatives** Period stepper moves from an open selection.
- **Example** [progress/_calendar.html:78](../app/frontend/templates/progress/_calendar.html#L78)
- No live example
- **Consumers** [progress/_calendar.html:78](../app/frontend/templates/progress/_calendar.html#L78)
- **Verify** `e2e/test_progress_visuals.py::test_calendar_returns_to_chosen_finish`

### activity-day

Encode daily activity in a calendar square

- Progress · current · [progress/_calendar.html:92](../app/frontend/templates/progress/_calendar.html#L92)
- **Inputs** Week, weekday and capped intensity
- **Variants** Four fill levels
- **States** Zero through three or more finishes
- **Constraints** Use the account-local finish date.
- **Alternatives** Legend shows the scale.
- **Example** [progress/_calendar.html:92](../app/frontend/templates/progress/_calendar.html#L92)
- No live example
- **Consumers** [progress/_calendar.html:92](../app/frontend/templates/progress/_calendar.html#L92)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### activity-legend

Identify an intensity by session count

- Progress · current · [progress/_calendar.html:35](../app/frontend/templates/progress/_calendar.html#L35)
- **Inputs** Level from zero to three
- **Variants** Four swatches
- **States** Empty through three or more
- **Constraints** Repeat the same four colors as day tiles.
- **Alternatives** Activity day fills an SVG tile.
- **Example** [progress/_calendar.html:35](../app/frontend/templates/progress/_calendar.html#L35)
- No live example
- **Consumers** [progress/_calendar.html:35](../app/frontend/templates/progress/_calendar.html#L35)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### activity-preview

Check the current streak and open Progress

- home/_dashboard.html · current · [home/_dashboard.html:38](../app/frontend/templates/home/_dashboard.html#L38)
- **Inputs** Weekly totals, streak and date span
- **Variants** Year or default Progress links
- **States** Zero, one or several weeks
- **Constraints** Keep streak duration distinct from session counts.
- **Alternatives** Week-summary shows the current week.
- **Example** [home/_dashboard.html:32](../app/frontend/templates/home/_dashboard.html#L32)
- No live example
- **Consumers** [home/_dashboard.html:32](../app/frontend/templates/home/_dashboard.html#L32)
- **Verify** `e2e/test_weekly_goal.py::test_weekly_goal_and_day_links`

### activity-scale

Read the activity intensity scale

- Progress · current · [progress/_calendar.html:29](../app/frontend/templates/progress/_calendar.html#L29)
- **Inputs** Four counts
- **Variants** Above or below the calendar
- **States** Wide or compact
- **Constraints** Include both scale endpoints.
- **Alternatives** Activity legend draws each sample.
- **Example** [progress/_calendar.html:29](../app/frontend/templates/progress/_calendar.html#L29)
- No live example
- **Consumers** [progress/_calendar.html:29](../app/frontend/templates/progress/_calendar.html#L29)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### add-exercises

Enable Add exercises when the draft is ready

- Planning · bindAddChoice() in static/workout-draft.js · current · [static/workout-draft.js:286](../app/frontend/static/workout-draft.js#L286)
- **Inputs** Add exercises trigger
- **Variants** Direct or nested editor
- **States** Disabled until bound
- **Constraints** Always open in ordered mode.
- **Alternatives** Replacing a choice starts in single mode.
- **Example** [static/workout-draft.js:31](../app/frontend/static/workout-draft.js#L31)
- No live example
- **Consumers** [static/workout-draft.js:31](../app/frontend/static/workout-draft.js#L31)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### adjust-effort

Apply the saved weight increment to entry and correction

- static/active-session.js · current · [static/active-session.js:1224](../app/frontend/static/active-session.js#L1224)
- **Inputs** Increment form and step controls
- **Variants** Kg or unit steps
- **States** Unsaved, saved, rejected or disabled
- **Constraints** Respect typed values and minimums.
- **Alternatives** Period stepper changes dates.
- **Example** [static/active-session.js:743](../app/frontend/static/active-session.js#L743)
- No live example
- **Consumers** [static/active-session.js:743](../app/frontend/static/active-session.js#L743)
- **Verify** `e2e/test_active_session_js.py::test_adjust_strength_and_rest`

### analysis-layout

Arrange the plot and record panel

- Progress · current · [progress.css:213](../app/frontend/progress.css#L213)
- **Inputs** Chart and highlights
- **Variants** Two columns or stacked
- **States** Wide or narrow
- **Constraints** Allow both panels to shrink.
- **Alternatives** Metric grid aligns summary cards.
- **Example** [progress/_exercise.html:160](../app/frontend/templates/progress/_exercise.html#L160)
- No live example
- **Consumers** [progress/_exercise.html:160](../app/frontend/templates/progress/_exercise.html#L160), [progress/_overview.html:12](../app/frontend/templates/progress/_overview.html#L12), [progress/_programs.html:50](../app/frontend/templates/progress/_programs.html#L50), [progress/_workouts.html:34](../app/frontend/templates/progress/_workouts.html#L34)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### anatomy

Show worked muscles with a legend or compact illustration

- Shared foundation · current · [base.css:224](../app/frontend/base.css#L224)
- **Inputs** muscle_colors, named_muscles, guide_roles and thumbnail
- **Variants** Full card and thumbnail with front and rear regions
- **States** No card without muscle data, optional role names
- **Constraints** Keep role colors distinct from action fills. Pair the decorative SVG with a text legend in full views.
- **Alternatives** Use icon for fixed symbols.
- **Example** [components/anatomy_card.html:4](../app/frontend/templates/components/anatomy_card.html#L4)
- No live example
- **Consumers** [components/anatomy_card.html:4](../app/frontend/templates/components/anatomy_card.html#L4)
- **Verify** `e2e/test_workout_publication.py::test_workout_preview_alternatives`

### archive-expansion

Expand archived Workouts in place

- static/program-detail.js · current · [static/program-detail.js:83](../app/frontend/static/program-detail.js#L83)
- **Inputs** Archive link and server rotation
- **Variants** Inline or direct link
- **States** Loading, expanded, collapsed or fallback
- **Constraints** Keep modified clicks and fall back to navigation on failure.
- **Alternatives** Collection-paging adds search results.
- **Example** [static/program-detail.js:107](../app/frontend/static/program-detail.js#L107)
- No live example
- **Consumers** [static/program-detail.js:107](../app/frontend/static/program-detail.js#L107)
- **Verify** `e2e/test_run_journey.py::test_placement_return_and_week`

### archived-copies

Choose an archived Program copy to restore

- Library and Discover · current · [programs/_preview.html:58](../app/frontend/templates/programs/_preview.html#L58)
- **Inputs** Personal copies, ending runs and listing ID
- **Variants** Open or restore
- **States** Empty, one or several
- **Constraints** Keep the selected run guard.
- **Alternatives** Follow-actions offers a fresh start.
- **Example** [programs/_preview.html:21](../app/frontend/templates/programs/_preview.html#L21)
- No live example
- **Consumers** [programs/_preview.html:21](../app/frontend/templates/programs/_preview.html#L21)
- **Verify** `e2e/test_catalog_journeys.py::test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop`

### assign-workout

Add an editable copy to a Program

- workouts/_details.html · current · [workouts/_details.html:109](../app/frontend/templates/workouts/_details.html#L109)
- **Inputs** Library Workout and available destination Programs
- **Variants** Regular or Supplementary
- **States** No destinations, required choice or submitting
- **Constraints** Use the selected destination route and source ID.
- **Alternatives** Copy fields starts from a known Program.
- **Example** [workouts/detail.html:28](../app/frontend/templates/workouts/detail.html#L28)
- No live example
- **Consumers** [workouts/detail.html:28](../app/frontend/templates/workouts/detail.html#L28)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### assignment-sources

Add an editable copy to an existing Program

- Planning editors · current · [components/workout_editor.html:71](../app/frontend/templates/components/workout_editor.html#L71)
- **Inputs** Program, collection URL and Library choices
- **Variants** Library and Discover
- **States** Empty Library or available copies
- **Constraints** Keep the copy form outside the new Workout form.
- **Alternatives** Workout picker selects several unsaved placements.
- **Example** [components/workout_editor.html:162](../app/frontend/templates/components/workout_editor.html#L162)
- No live example
- **Consumers** [components/workout_editor.html:162](../app/frontend/templates/components/workout_editor.html#L162)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### attempt-clock

Update elapsed time for one attempt

- static/active-session.js · current · [static/active-session.js:11](../app/frontend/static/active-session.js#L11)
- **Inputs** Server start timestamp
- **Variants** Header or review
- **States** Running or resumed
- **Constraints** Use the same clock for both.
- **Alternatives** Elapsed clock scans Resume links.
- **Example** [static/active-session.js:20](../app/frontend/static/active-session.js#L20)
- No live example
- **Consumers** [static/active-session.js:20](../app/frontend/static/active-session.js#L20), [static/active-session.js:824](../app/frontend/static/active-session.js#L824)
- **Verify** `e2e/test_active_session_js.py::test_training_options_and_resume`

### attempt-dates

Label attempt dates without collisions

- Progress · current · [progress/_dates.html:1](../app/frontend/templates/progress/_dates.html#L1)
- **Inputs** Rows and date field
- **Variants** Local date or Exercise date
- **States** Sparse or crowded
- **Constraints** Reserve room for the latest date.
- **Alternatives** Period dates label grouped bars.
- **Example** [progress/_series.html:32](../app/frontend/templates/progress/_series.html#L32)
- No live example
- **Consumers** [progress/_series.html:32](../app/frontend/templates/progress/_series.html#L32)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### attempt-details

Inspect the selected Finished Session below a chart

- Progress · current · [progress/_attempt.html:5](../app/frontend/templates/progress/_attempt.html#L5)
- **Inputs** Subject and measure
- **Variants** Workout or Exercise
- **States** Hidden, selected or closed
- **Constraints** Reuse saved table details and the report link.
- **Alternatives** Focused sessions lists a period.
- **Example** [progress/_exercise.html:190](../app/frontend/templates/progress/_exercise.html#L190)
- No live example
- **Consumers** [progress/_exercise.html:190](../app/frontend/templates/progress/_exercise.html#L190), [progress/_workouts.html:58](../app/frontend/templates/progress/_workouts.html#L58)
- **Verify** `e2e/test_progress_workout_journey.py::test_progress_steps_through_filtered_attempts`

### attempt-plot

Draw a responsive line chart of Finished Sessions

- Progress · current · [progress/_series.html:2](../app/frontend/templates/progress/_series.html#L2)
- **Inputs** Ordered samples, chart unit and selected measure
- **Variants** Workout or Exercise
- **States** Sparse, crowded or missing
- **Constraints** Bound width from sample count and retain missing positions.
- **Alternatives** Period plot groups sessions by date.
- **Example** [progress/_exercise.html:176](../app/frontend/templates/progress/_exercise.html#L176)
- No live example
- **Consumers** [progress/_exercise.html:176](../app/frontend/templates/progress/_exercise.html#L176), [progress/_workouts.html:48](../app/frontend/templates/progress/_workouts.html#L48)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### attempt-selection

Reveal and focus a chart selection on navigation

- Progress · current · [static/progress.js:428](../app/frontend/static/progress.js#L428)
- **Inputs** View, table rows, hash and history links
- **Variants** Efforts, sets or attempts
- **States** Selected, revisited, closed or replaced
- **Constraints** Copy existing detail nodes and detach the old hash listener on swap.
- **Alternatives** Progress navigation reloads filter URLs.
- **Example** [static/progress.js:84](../app/frontend/static/progress.js#L84)
- No live example
- **Consumers** [static/progress.js:84](../app/frontend/static/progress.js#L84)
- **Verify** `e2e/test_cardio_exercise_progress.py::test_cardio_exercise_chart_selection_and_drilldown`

### attempt-steps

Step between individual attempts

- Progress · current · [progress/_attempt.html:30](../app/frontend/templates/progress/_attempt.html#L30)
- **Inputs** Short measure label and selected value
- **Variants** Previous and next
- **States** Disabled at each end
- **Constraints** Keep gaps in chronological order.
- **Alternatives** Period stepper changes dates.
- **Example** [progress/_attempt.html:8](../app/frontend/templates/progress/_attempt.html#L8)
- No live example
- **Consumers** [progress/_attempt.html:8](../app/frontend/templates/progress/_attempt.html#L8), [progress/_attempt.html:30](../app/frontend/templates/progress/_attempt.html#L30)
- **Verify** `e2e/test_progress_workout_journey.py::test_progress_steps_through_filtered_attempts`

### attempt-table

Read elapsed time and results for each Workout

- Progress · current · [progress/_workouts.html:95](../app/frontend/templates/progress/_workouts.html#L95)
- **Inputs** Attempts, prescriptions and report links
- **Variants** Wide or stacked rows
- **States** Selected or available
- **Constraints** Preserve anchors for no-script navigation.
- **Alternatives** Exercise table separates positions.
- **Example** [progress/_workouts.html:95](../app/frontend/templates/progress/_workouts.html#L95)
- No live example
- **Consumers** [progress/_workouts.html:95](../app/frontend/templates/progress/_workouts.html#L95)
- **Verify** `e2e/test_progress_propagation.py::test_attempt_without_javascript`

### attempt-target

Size the hit area for a single attempt

- Progress · current · [progress/_controls.html:242](../app/frontend/templates/progress/_controls.html#L242)
- **Inputs** Chart x position and attempt count
- **Variants** Workout or Exercise
- **States** Selected or available
- **Constraints** Divide the series span by the complete count.
- **Alternatives** Period bars include their own target.
- **Example** [progress/_exercise.html:21](../app/frontend/templates/progress/_exercise.html#L21)
- No live example
- **Consumers** [progress/_exercise.html:21](../app/frontend/templates/progress/_exercise.html#L21), [progress/_workout_points.html:12](../app/frontend/templates/progress/_workout_points.html#L12)
- **Verify** `e2e/test_progress_workout_journey.py::test_progress_steps_through_filtered_attempts`

### attempt-title

Minimize training and identify this attempt

- sessions/_navigation.html · current · [sessions/_navigation.html:1](../app/frontend/templates/sessions/_navigation.html#L1)
- **Inputs** Workout Session
- **Variants** Regular or Supplementary
- **States** Elapsed time since start
- **Constraints** Minimize to Dashboard without finishing.
- **Alternatives** Resume links enter training.
- **Example** [sessions/active.html:11](../app/frontend/templates/sessions/active.html#L11)
- No live example
- **Consumers** [sessions/active.html:11](../app/frontend/templates/sessions/active.html#L11)
- **Verify** `e2e/test_active_session_js.py::test_training_options_and_resume`

### availability

Explain why training cannot be paused or archived

- components/resume.html · current · [components/resume.html:49](../app/frontend/templates/components/resume.html#L49)
- **Inputs** Active attempts and Program identities
- **Variants** Program or Workout
- **States** Blocked, dismissed or returning to training
- **Constraints** Use the captured attempt name.
- **Alternatives** Start conflict compares a new request.
- **Example** [base.html:55](../app/frontend/templates/base.html#L55)
- No live example
- **Consumers** [base.html:55](../app/frontend/templates/base.html#L55)
- **Verify** `e2e/test_resume_link.py::test_active_program_offers_resume_before_changing_availability`

### availability-guard

Check active training before changing availability

- static/session-dialogs.js · current · [static/session-dialogs.js:268](../app/frontend/static/session-dialogs.js#L268)
- **Inputs** Guarded triggers and active identities
- **Variants** Pause or archive
- **States** Allowed or blocked
- **Constraints** Keep server checks authoritative.
- **Alternatives** Confirmations ask for a decision.
- **Example** [static/session-dialogs.js:296](../app/frontend/static/session-dialogs.js#L296)
- No live example
- **Consumers** [static/session-dialogs.js:296](../app/frontend/static/session-dialogs.js#L296)
- **Verify** `e2e/test_resume_link.py::test_active_program_offers_resume_before_changing_availability`

### award-label

Label recent records with dates

- Progress · current · [progress.css:82](../app/frontend/progress.css#L82)
- **Inputs** Rendered progress-awards content
- **Variants** Secondary text beside a record
- **States** Personal or recent
- **Constraints** Keep the label associated with its result.
- **Alternatives** Progress switch shows a fixed set of choices.
- **Example** [progress/_highlights.html:59](../app/frontend/templates/progress/_highlights.html#L59)
- No live example
- **Consumers** [progress/_efforts.html:14](../app/frontend/templates/progress/_efforts.html#L14), [progress/_highlights.html:59](../app/frontend/templates/progress/_highlights.html#L59), [progress/_highlights.html:78](../app/frontend/templates/progress/_highlights.html#L78)
- **Verify** `e2e/test_progress_visuals.py::test_progress_controls_and_scoped_records`

### benefit

Describe one landing benefit with an icon

- components/ui.html · current · [components/ui.html:16](../app/frontend/templates/components/ui.html#L16)
- **Inputs** Label, symbol and description
- **Variants** Program, Workout or Exercise
- **States** Visible on public entry
- **Constraints** Use a decorative icon and a visible heading.
- **Alternatives** Collection cards link to actual plans.
- **Example** [home/landing.html:26](../app/frontend/templates/home/landing.html#L26)
- No live example
- **Consumers** [home/landing.html:26](../app/frontend/templates/home/landing.html#L26), [home/landing.html:27](../app/frontend/templates/home/landing.html#L27), [home/landing.html:28](../app/frontend/templates/home/landing.html#L28)
- **Verify** `e2e/test_main_navigation.py::test_landing_and_shell_layout`

### benefits

Explain the three training collections

- home/landing.html · current · [home/landing.html:23](../app/frontend/templates/home/landing.html#L23)
- **Inputs** Public benefit descriptions
- **Variants** Single column or three across
- **States** Phone or desktop
- **Constraints** Keep descriptions public.
- **Alternatives** Use Main for signed-in navigation.
- **Example** [home/landing.html:5](../app/frontend/templates/home/landing.html#L5)
- No live example
- **Consumers** [home/landing.html:5](../app/frontend/templates/home/landing.html#L5)
- **Verify** `e2e/test_main_navigation.py::test_landing_and_shell_layout`

### bookmark-button

Show bookmark state on result cards and previews

- Library and Discover · current · [components/bookmark.html:12](../app/frontend/templates/components/bookmark.html#L12)
- **Inputs** Accessible label, saved flag, title and card flag
- **Variants** Card button or form submit
- **States** Pressed, unpressed, pending
- **Constraints** Keep the pressed state explicit.
- **Alternatives** Use action for ordinary submissions.
- **Example** [components/catalog_card.html:197](../app/frontend/templates/components/catalog_card.html#L197)
- No live example
- **Consumers** [components/bookmark.html:8](../app/frontend/templates/components/bookmark.html#L8), [components/catalog_card.html:197](../app/frontend/templates/components/catalog_card.html#L197), [components/catalog_card.html:208](../app/frontend/templates/components/catalog_card.html#L208)
- **Verify** `e2e/test_catalog_journeys.py::test_forward_restores_current_bookmark`

### bookmark-sync

Synchronize a bookmark with the source card and history

- Library and Discover · current · [static/preview.js:128](../app/frontend/static/preview.js#L128)
- **Inputs** Dialog, preview stack and active depth
- **Variants** Result toggle or preview submission
- **States** Pending, rejected, removed, saved or author disabled
- **Constraints** Trust the returned form and retain focus.
- **Alternatives** Saved removals use native navigation.
- **Example** [static/preview.js:6](../app/frontend/static/preview.js#L6)
- No live example
- **Consumers** [static/preview.js:6](../app/frontend/static/preview.js#L6)
- **Verify** `e2e/test_catalog_journeys.py::test_forward_restores_current_bookmark`

### breadcrumbs

Show a slash-separated path back to a parent

- components/shell.html · current · [components/shell.html:29](../app/frontend/templates/components/shell.html#L29)
- **Inputs** Ordered label and URL pairs, collection and editor flags
- **Variants** Collection paths mark the current page with aria-current. Editor paths wrap long names beside the template action.
- **States** Current, hover, wrapped
- **Constraints** Use a missing URL for the final item.
- **Alternatives** Main navigation changes section.
- **Example** [settings.html:10](../app/frontend/templates/settings.html#L10)
- [Local gallery](http://127.0.0.1:8023/#breadcrumbs) · [Scenario](gallery/breadcrumbs.html) · Settings, Detail
- **Consumers** [components/collections.html:39](../app/frontend/templates/components/collections.html#L39), [components/collections.html:89](../app/frontend/templates/components/collections.html#L89), [components/preview_sheet.html:80](../app/frontend/templates/components/preview_sheet.html#L80), [exercises/_navigation.html:9](../app/frontend/templates/exercises/_navigation.html#L9), [exercises/_navigation.html:11](../app/frontend/templates/exercises/_navigation.html#L11), [exercises/_navigation.html:13](../app/frontend/templates/exercises/_navigation.html#L13), [exercises/_navigation.html:17](../app/frontend/templates/exercises/_navigation.html#L17), [home/dashboard.html:6](../app/frontend/templates/home/dashboard.html#L6), [programs/private_exercises.html:9](../app/frontend/templates/programs/private_exercises.html#L9), [programs/publish.html:8](../app/frontend/templates/programs/publish.html#L8), [settings.html:10](../app/frontend/templates/settings.html#L10), [workouts/_publication.html:4](../app/frontend/templates/workouts/_publication.html#L4)
- **Verify** `e2e/test_access_and_dashboard.py::test_local_sign_in_sign_out_navigation_and_theme`

### calendar-grid

Locate dates by weekday and month

- Progress · current · [progress/_calendar.html:42](../app/frontend/templates/progress/_calendar.html#L42)
- **Inputs** Week count, month labels and days
- **Variants** Scrollable SVG with fixed weekdays
- **States** Current or scrolled
- **Constraints** Keep local weekdays aligned to Monday.
- **Alternatives** Day table lists nonempty dates.
- **Example** [progress/_calendar.html:42](../app/frontend/templates/progress/_calendar.html#L42)
- No live example
- **Consumers** [progress/_calendar.html:42](../app/frontend/templates/progress/_calendar.html#L42)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### card-bindings

Connect a selected Exercise to its controls

- static/active-session.js · current · [static/active-session.js:443](../app/frontend/static/active-session.js#L443)
- **Inputs** Card and restored row
- **Variants** Choice, strength or Cardio
- **States** Initial, switched or restored
- **Constraints** Initialize only the restored row on undo.
- **Alternatives** Switch request replaces the card contents.
- **Example** [static/active-session.js:433](../app/frontend/static/active-session.js#L433)
- No live example
- **Consumers** [static/active-session.js:433](../app/frontend/static/active-session.js#L433), [static/active-session.js:481](../app/frontend/static/active-session.js#L481), [static/active-session.js:665](../app/frontend/static/active-session.js#L665)
- **Verify** `e2e/test_exercise_alternatives.py::test_exercise_guide_and_picker`

### cardio-entry

Compare previous Cardio and record one effort

- sessions/_cardio.html · current · [sessions/_cardio.html:74](../app/frontend/templates/sessions/_cardio.html#L74)
- **Inputs** Cardio card, session and occurrence
- **Variants** With or without Use last
- **States** Blank, saving, rejected or saved
- **Constraints** Keep prior notes separate from the new effort.
- **Alternatives** Cardio outcome is read-only.
- **Example** [sessions/active.html:54](../app/frontend/templates/sessions/active.html#L54)
- No live example
- **Consumers** [sessions/active.html:54](../app/frontend/templates/sessions/active.html#L54)
- **Verify** `e2e/test_cardio_session.py::test_use_last_preserves_cardio_timer_and_validates_metres`

### cardio-field

Enter duration, distance or a supported measurement

- sessions/_cardio.html · current · [sessions/_cardio.html:16](../app/frontend/templates/sessions/_cardio.html#L16)
- **Inputs** Field and occurrence ID
- **Variants** Hours, minutes and seconds or unit-labelled quantity
- **States** Blank, zero, edited or invalid
- **Constraints** Cap minutes and seconds at 59.
- **Alternatives** Step controls change a single strength value.
- **Example** [sessions/_cardio.html:304](../app/frontend/templates/sessions/_cardio.html#L304)
- No live example
- **Consumers** [sessions/_cardio.html:304](../app/frontend/templates/sessions/_cardio.html#L304), [sessions/_cardio.html:322](../app/frontend/templates/sessions/_cardio.html#L322)
- **Verify** `e2e/test_effort_timers.py::test_effort_timer_propagation`

### cardio-fields

Enter or correct Cardio measurements and notes

- sessions/_cardio.html · current · [sessions/_cardio.html:295](../app/frontend/templates/sessions/_cardio.html#L295)
- **Inputs** Cardio card and occurrence ID
- **Variants** Expanded prescription or optional More details
- **States** Editable, pending, hidden or invalid
- **Constraints** Keep pace units and previous rates separate.
- **Alternatives** Set fields pair strength values.
- **Example** [sessions/_cardio.html:124](../app/frontend/templates/sessions/_cardio.html#L124)
- No live example
- **Consumers** [sessions/_cardio.html:124](../app/frontend/templates/sessions/_cardio.html#L124)
- **Verify** `e2e/test_effort_timers.py::test_effort_timer_propagation`

### cardio-fields-form

Set applicable cardio measurements

- workouts/_prescribe.html · current · [workouts/_prescribe.html:300](../app/frontend/templates/workouts/_prescribe.html#L300)
- **Inputs** Cardio fields and submitted values
- **Variants** Duration, distance and activity-specific values
- **States** Hidden, restored or editable
- **Constraints** Disable unsupported measurements.
- **Alternatives** Target fields reviews existing values.
- **Example** [workouts/_prescribe.html:141](../app/frontend/templates/workouts/_prescribe.html#L141)
- No live example
- **Consumers** [workouts/_prescribe.html:141](../app/frontend/templates/workouts/_prescribe.html#L141)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### cardio-lines

Inspect the recorded Cardio occurrences

- Progress · current · [progress/_efforts.html:47](../app/frontend/templates/progress/_efforts.html#L47)
- **Inputs** Point, effort rows and awards
- **Variants** Recorded measurements and notes
- **States** Repeated or single
- **Constraints** Use the saved units and link awards by occurrence.
- **Alternatives** Strength lines show sets and sides.
- **Example** [progress/_exercise.html:259](../app/frontend/templates/progress/_exercise.html#L259)
- No live example
- **Consumers** [progress/_exercise.html:259](../app/frontend/templates/progress/_exercise.html#L259)
- **Verify** `e2e/test_cardio_exercise_progress.py::test_cardio_exercise_chart_selection_and_drilldown`

### cardio-measurement

Display one saved measurement or target

- sessions/_cardio.html · current · [sessions/_cardio.html:1](../app/frontend/templates/sessions/_cardio.html#L1)
- **Inputs** Label and formatted value
- **Variants** Static row or live template
- **States** Recorded, corrected or restored
- **Constraints** Use the same template for client updates.
- **Alternatives** Cardio field collects actuals.
- **Example** [sessions/_cardio.html:146](../app/frontend/templates/sessions/_cardio.html#L146)
- No live example
- **Consumers** [sessions/_cardio.html:11](../app/frontend/templates/sessions/_cardio.html#L11), [sessions/_cardio.html:146](../app/frontend/templates/sessions/_cardio.html#L146)
- **Verify** `e2e/test_effort_timers.py::test_effort_timer_propagation`

### cardio-measures

Read measurements with their saved units

- sessions/_cardio.html · current · [sessions/_cardio.html:8](../app/frontend/templates/sessions/_cardio.html#L8)
- **Inputs** Formatted rows
- **Variants** Target or result
- **States** Recorded or absent
- **Constraints** Retain measured zeros.
- **Alternatives** Actual fields collect input.
- **Example** [sessions/_cardio.html:67](../app/frontend/templates/sessions/_cardio.html#L67)
- No live example
- **Consumers** [sessions/_cardio.html:67](../app/frontend/templates/sessions/_cardio.html#L67), [sessions/_cardio.html:143](../app/frontend/templates/sessions/_cardio.html#L143), [workouts/_positions.html:337](../app/frontend/templates/workouts/_positions.html#L337), [workouts/next_targets.html:40](../app/frontend/templates/workouts/next_targets.html#L40)
- **Verify** `e2e/test_cardio_exercise_progress.py::test_saved_result_propagation`

### cardio-outcome

Compare a Cardio occurrence with its target

- sessions/_cardio.html · current · [sessions/_cardio.html:159](../app/frontend/templates/sessions/_cardio.html#L159)
- **Inputs** Cardio card
- **Variants** Active review or finished result
- **States** Skipped or recorded
- **Constraints** Retain units and effort notes.
- **Alternatives** Report sets handles strength.
- **Example** [sessions/_results.html:143](../app/frontend/templates/sessions/_results.html#L143)
- No live example
- **Consumers** [sessions/_results.html:143](../app/frontend/templates/sessions/_results.html#L143), [sessions/active.html:61](../app/frontend/templates/sessions/active.html#L61)
- **Verify** `e2e/test_cardio_exercise_progress.py::test_saved_result_propagation`

### cardio-prescription

Read captured Cardio targets

- sessions/_cardio.html · current · [sessions/_cardio.html:64](../app/frontend/templates/sessions/_cardio.html#L64)
- **Inputs** Target measurements and notes
- **Variants** Measurements or notes
- **States** Known or omitted
- **Constraints** Only use captured facts.
- **Alternatives** Report dose describes strength.
- **Example** [sessions/_cardio.html:162](../app/frontend/templates/sessions/_cardio.html#L162)
- No live example
- **Consumers** [sessions/_cardio.html:162](../app/frontend/templates/sessions/_cardio.html#L162), [static/workout-draft.js:454](../app/frontend/static/workout-draft.js#L454)
- **Verify** `e2e/test_cardio_exercise_progress.py::test_saved_result_propagation`

### cardio-rate

Preview average pace and speed

- static/active-session.js · current · [static/active-session.js:257](../app/frontend/static/active-session.js#L257)
- **Inputs** Distance, duration and activity units
- **Variants** Metres or kilometres
- **States** Incomplete, invalid or calculated
- **Constraints** Match saved rounding.
- **Alternatives** Reports use accepted values.
- **Example** [static/active-session.js:239](../app/frontend/static/active-session.js#L239)
- No live example
- **Consumers** [static/active-session.js:239](../app/frontend/static/active-session.js#L239), [static/active-session.js:278](../app/frontend/static/active-session.js#L278), [static/active-session.js:297](../app/frontend/static/active-session.js#L297)
- **Verify** `e2e/test_cardio_session.py::test_use_last_preserves_cardio_timer_and_validates_metres`

### cardio-save

Use last, save or retry a Cardio result

- static/active-session.js · current · [static/active-session.js:290](../app/frontend/static/active-session.js#L290)
- **Inputs** Occurrence form and current selection
- **Variants** Initial save or correction
- **States** Pending, rejected, retry, saved or finished
- **Constraints** Preserve drafts after unrelated timer updates.
- **Alternatives** Set save handles strength.
- **Example** [static/active-session.js:471](../app/frontend/static/active-session.js#L471)
- No live example
- **Consumers** [static/active-session.js:471](../app/frontend/static/active-session.js#L471)
- **Verify** `e2e/test_cardio_session.py::test_mobile_mixed_session_records_repeated_cardio_and_strength`

### cardio-target

Read a compact Cardio target during logging

- sessions/_cardio.html · current · [sessions/_cardio.html:282](../app/frontend/templates/sessions/_cardio.html#L282)
- **Inputs** Captured summary and notes
- **Variants** Duration, distance or both
- **States** Prescribed or open
- **Constraints** Keep prescribed notes above actuals.
- **Alternatives** Cardio prescription lists each measure in reports.
- **Example** [sessions/_cardio.html:78](../app/frontend/templates/sessions/_cardio.html#L78)
- No live example
- **Consumers** [sessions/_cardio.html:78](../app/frontend/templates/sessions/_cardio.html#L78)
- **Verify** `e2e/test_cardio_session.py::test_mobile_mixed_session_records_repeated_cardio_and_strength`

### catalog-actions

Choose a scheduled Workout, destination Program or existing copy

- Library and Discover · current · [workouts/_catalog_actions.html:2](../app/frontend/templates/workouts/_catalog_actions.html#L2)
- **Inputs** Matches, copies, owner, role and availability
- **Variants** Scheduled start, add, create or open copy
- **States** Empty, eligible, own or retired
- **Constraints** Only explicit schedule choices get credit.
- **Alternatives** Workout-start runs independently.
- **Example** [workouts/_preview.html:27](../app/frontend/templates/workouts/_preview.html#L27)
- No live example
- **Consumers** [workouts/_preview.html:27](../app/frontend/templates/workouts/_preview.html#L27)
- **Verify** `e2e/test_workout_publication.py::test_catalog_workout_actions`

### catalog-choice

Pick one filter value or All

- Discover · current · [components/catalog_filters.html:1](../app/frontend/templates/components/catalog_filters.html#L1)
- **Inputs** Name, label, options, selected value, option kind, compatible and selected types, optional labels
- **Variants** Value-label pairs, enum or text
- **States** All, selected, hidden and disabled
- **Constraints** Type-specific controls must be disabled when hidden.
- **Alternatives** Select field is for a form value without All or type dependencies.
- **Example** [components/discovery.html:43](../app/frontend/templates/components/discovery.html#L43)
- No live example
- **Consumers** [components/discovery.html:43](../app/frontend/templates/components/discovery.html#L43), [components/discovery.html:49](../app/frontend/templates/components/discovery.html#L49), [components/discovery.html:51](../app/frontend/templates/components/discovery.html#L51), [exercises/_filters.html:4](../app/frontend/templates/exercises/_filters.html#L4), [exercises/_filters.html:5](../app/frontend/templates/exercises/_filters.html#L5), [exercises/_filters.html:6](../app/frontend/templates/exercises/_filters.html#L6), [exercises/_filters.html:7](../app/frontend/templates/exercises/_filters.html#L7), [exercises/_filters.html:8](../app/frontend/templates/exercises/_filters.html#L8), [exercises/_filters.html:9](../app/frontend/templates/exercises/_filters.html#L9), [exercises/_filters.html:10](../app/frontend/templates/exercises/_filters.html#L10), [exercises/_filters.html:11](../app/frontend/templates/exercises/_filters.html#L11)
- **Verify** `e2e/test_catalog_journeys.py::test_switch_exercise_type_from_filtered_results`

### catalog-cover

Choose a listing cover or fallback

- Library and Discover · current · [components/catalog_card.html:1](../app/frontend/templates/components/catalog_card.html#L1)
- **Inputs** Listing
- **Variants** Program or Workout
- **States** Selected or missing
- **Constraints** Use the catalog cover lookup.
- **Alternatives** Exercise art uses anatomy.
- **Example** [components/catalog_card.html:156](../app/frontend/templates/components/catalog_card.html#L156)
- No live example
- **Consumers** [components/catalog_card.html:156](../app/frontend/templates/components/catalog_card.html#L156), [components/preview_banner.html:6](../app/frontend/templates/components/preview_banner.html#L6)
- **Verify** `e2e/test_library_navigation.py::test_collection_card_hover_and_list_art`

### catalog-filters

Search the catalog and preview combined filters in a dialog

- Discover · current · [components/discovery.html:1](../app/frontend/templates/components/discovery.html#L1)
- **Inputs** Catalog, filters, total and available choices
- **Variants** Programs, Workouts or Exercises
- **States** Open, draft count, applied, canceled, no matches
- **Constraints** Keep the destination Program or explicit page size through reset.
- **Alternatives** Library search preserves private criteria without a dialog.
- **Example** [programs/discover.html:9](../app/frontend/templates/programs/discover.html#L9)
- No live example
- **Consumers** [exercises/discover.html:11](../app/frontend/templates/exercises/discover.html#L11), [programs/discover.html:9](../app/frontend/templates/programs/discover.html#L9), [workouts/discover.html:9](../app/frontend/templates/workouts/discover.html#L9)
- **Verify** `e2e/test_catalog_journeys.py::test_catalog_draft_count_and_empty_reset`

### catalog-grid

Browse public results in a responsive grid or list

- Discover · current · [components/discovery.html:115](../app/frontend/templates/components/discovery.html#L115)
- **Inputs** Catalog, listings and filtered suffix
- **Variants** Programs, Workouts or Exercises
- **States** Empty, populated or appended
- **Constraints** Keep each bookmark separate from its preview link.
- **Alternatives** Personal grid links to private items.
- **Example** [programs/discover.html:11](../app/frontend/templates/programs/discover.html#L11)
- No live example
- **Consumers** [exercises/discover.html:13](../app/frontend/templates/exercises/discover.html#L13), [programs/discover.html:11](../app/frontend/templates/programs/discover.html#L11), [workouts/discover.html:11](../app/frontend/templates/workouts/discover.html#L11)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### catalog-scopes

Choose a source or Exercise type directly

- Discover · current · [components/discovery.html:95](../app/frontend/templates/components/discovery.html#L95)
- **Inputs** Catalog and applied filters
- **Variants** Official or Community, Strength or Cardio
- **States** All or one pressed option
- **Constraints** Show only the scope appropriate for this catalog.
- **Alternatives** Use catalog filters for combined criteria.
- **Example** [components/discovery.html:78](../app/frontend/templates/components/discovery.html#L78)
- No live example
- **Consumers** [components/discovery.html:78](../app/frontend/templates/components/discovery.html#L78)
- **Verify** `e2e/test_catalog_journeys.py::test_discover_scopes_and_return`

### chart-action

Switch between a trend and its accessible table

- Progress · current · [progress/_controls.html:204](../app/frontend/templates/progress/_controls.html#L204)
- **Inputs** Local target, accessible label and glyph
- **Variants** Show chart or table
- **States** Focused or activated
- **Constraints** Use a real fragment destination for native navigation.
- **Alternatives** Attempt steps move through sessions.
- **Example** [progress/_controls.html:225](../app/frontend/templates/progress/_controls.html#L225)
- No live example
- **Consumers** [progress/_controls.html:225](../app/frontend/templates/progress/_controls.html#L225), [progress/_exercise.html:203](../app/frontend/templates/progress/_exercise.html#L203), [progress/_overview.html:26](../app/frontend/templates/progress/_overview.html#L26), [progress/_overview.html:27](../app/frontend/templates/progress/_overview.html#L27), [progress/_programs.html:80](../app/frontend/templates/progress/_programs.html#L80), [progress/_workouts.html:68](../app/frontend/templates/progress/_workouts.html#L68)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### checkbox

Toggle a checkbox independently

- Shared controls · current · [components/ui.html:25](../app/frontend/templates/components/ui.html#L25)
- **Inputs** Name, value, label, checked, compact and disabled flags
- **Variants** Independent or repeated under a legend. Schedule uses plain rows in a private reminder. Compact wraps long equipment and measurement lists.
- **States** Checked, unchecked, hover and keyboard focus
- **Constraints** Use a shared name for multiple values.
- **Alternatives** choice-group for exclusive selection
- **Example** [components/catalog_filters.html:48](../app/frontend/templates/components/catalog_filters.html#L48)
- [Local gallery](http://127.0.0.1:8023/#checkbox) · [Scenario](gallery/checkbox.html) · Checked, Unchecked
- **Consumers** [components/catalog_filters.html:48](../app/frontend/templates/components/catalog_filters.html#L48), [components/exercise_editor.html:76](../app/frontend/templates/components/exercise_editor.html#L76), [exercises/_requirements.html:24](../app/frontend/templates/exercises/_requirements.html#L24), [programs/_publication.html:60](../app/frontend/templates/programs/_publication.html#L60), [workouts/_reminder.html:111](../app/frontend/templates/workouts/_reminder.html#L111)
- **Verify** `e2e/test_ui_gallery.py::test_gallery_form_actions`

### choice-group

Choose one radio option by keyboard

- Shared controls · current · [components/forms.html:156](../app/frontend/templates/components/forms.html#L156)
- **Inputs** Name, legend, value-label-hint triples and selected value
- **Variants** Single native fieldset for Program role or Exercise type
- **States** Selected, unselected, arrow key focus
- **Constraints** Use one name for the group.
- **Alternatives** checkbox for independent choices
- **Example** [components/forms.html:180](../app/frontend/templates/components/forms.html#L180)
- [Local gallery](http://127.0.0.1:8023/#choice-group) · [Scenario](gallery/choice-group.html) · Regular, Supplementary
- **Consumers** [components/exercise_editor.html:206](../app/frontend/templates/components/exercise_editor.html#L206), [components/forms.html:180](../app/frontend/templates/components/forms.html#L180)
- **Verify** `e2e/test_ui_regressions.py::test_shared_form_controls`

### choice-label

Identify a movement beside its thumbnail

- Standalone and nested Workout drafts · current · [static/workout-draft.js:388](../app/frontend/static/workout-draft.js#L388)
- **Inputs** Selection and subtitle
- **Variants** Dose or Exercise details
- **States** Collapsed or expanded
- **Constraints** Keep the selected identity and attribution.
- **Alternatives** Exercise choice facts supplies the subtitle.
- **Example** [static/workout-draft.js:412](../app/frontend/static/workout-draft.js#L412)
- No live example
- **Consumers** [static/workout-draft.js:412](../app/frontend/static/workout-draft.js#L412), [static/workout-draft.js:444](../app/frontend/static/workout-draft.js#L444)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### choice-order

Move, remove and undo a position or one of its alternatives

- Standalone and nested Workout drafts · current · [static/workout-draft.js:349](../app/frontend/static/workout-draft.js#L349)
- **Inputs** Group, position index and optional choice index
- **Variants** Whole position or individual choice
- **States** Boundaries disabled, removed or restored
- **Constraints** Move the existing choice with its own fields.
- **Alternatives** Draft order owns the buttons.
- **Example** [static/workout-draft.js:453](../app/frontend/static/workout-draft.js#L453)
- No live example
- **Consumers** [static/workout-draft.js:453](../app/frontend/static/workout-draft.js#L453), [static/workout-draft.js:463](../app/frontend/static/workout-draft.js#L463)
- **Verify** `e2e/test_workout_creation.py::test_mixed_draft`

### choose-program

Find or build the first Program

- home/_suggestions.html · current · [home/_suggestions.html:36](../app/frontend/templates/home/_suggestions.html#L36)
- **Inputs** No followed plans
- **Variants** Discover and Create links
- **States** Empty or all unfollowed
- **Constraints** Leave other Library destinations available.
- **Alternatives** Library-empty clears collection filters.
- **Example** [home/_training.html:71](../app/frontend/templates/home/_training.html#L71)
- No live example
- **Consumers** [home/_training.html:71](../app/frontend/templates/home/_training.html#L71)
- **Verify** `e2e/test_training_propagation.py::test_training_propagation`

### clear-exercise-filters

Clear criteria on older personal Exercise links

- Library · current · [components/library_cards.html:116](../app/frontend/templates/components/library_cards.html#L116)
- **Inputs** Archive flag
- **Variants** Unarchived or Archived
- **States** Filtered
- **Constraints** Keep the active list.
- **Alternatives** Discover filters include an editable dialog.
- **Example** [exercises/list.html:15](../app/frontend/templates/exercises/list.html#L15)
- No live example
- **Consumers** [exercises/list.html:15](../app/frontend/templates/exercises/list.html#L15)
- **Verify** `e2e/test_library_navigation.py::test_clear_private_exercise_filters_keeps_view`

### clock-start

Start the Active Session elapsed clock

- static/active-session.js · current · [static/active-session.js:19](../app/frontend/static/active-session.js#L19)
- **Inputs** Attempt start time
- **Variants** Initial and per-second update
- **States** Loaded or resumed
- **Constraints** Refresh both clock displays together.
- **Alternatives** Resume links have separate page lifetimes.
- **Example** [static/active-session.js:23](../app/frontend/static/active-session.js#L23)
- No live example
- **Consumers** [static/active-session.js:23](../app/frontend/static/active-session.js#L23)
- **Verify** `e2e/test_active_session_js.py::test_training_options_and_resume`

### collection-heading

Identify a collection or its parent section above an item, report or preview

- Library, Discover, Sessions and Progress · current · [components/collections.html:30](../app/frontend/templates/components/collections.html#L30)
- **Inputs** Section label and root URL, remaining breadcrumb label and URL pairs, variant, optional action, href, label and Exercise query suffix
- **Variants** Page (h1), detail and preview (section label). Actions: create, new, edit, return, report or progress.
- **States** Current, filtered, archived, Saved, Published, direct preview and loaded dialog
- **Constraints** End the trail with a missing URL. Keep level one for the detail subject. Loaded previews retain only navigation. See the [route inventory](ui-guide.md#collection-headings).
- **Alternatives** Use breadcrumbs alone for paths without a section title. Site header provides global navigation.
- **Example** [programs/_navigation.html:4](../app/frontend/templates/programs/_navigation.html#L4)
- [Local gallery](http://127.0.0.1:8023/#collection-heading) · [Scenario](gallery/collection-heading.html) · Current, Catalog, Detail, Preview, Progress, Sessions
- **Consumers** [components/collections.html:94](../app/frontend/templates/components/collections.html#L94), [exercises/detail.html:18](../app/frontend/templates/exercises/detail.html#L18), [programs/_navigation.html:4](../app/frontend/templates/programs/_navigation.html#L4), [programs/detail.html:8](../app/frontend/templates/programs/detail.html#L8), [programs/preview.html:8](../app/frontend/templates/programs/preview.html#L8), [progress/_header.html:20](../app/frontend/templates/progress/_header.html#L20), [sessions/detail.html:16](../app/frontend/templates/sessions/detail.html#L16), [sessions/list.html:5](../app/frontend/templates/sessions/list.html#L5), [workouts/detail.html:16](../app/frontend/templates/workouts/detail.html#L16), [workouts/publication.html:10](../app/frontend/templates/workouts/publication.html#L10)
- **Verify** `e2e/test_collection_heading.py::test_collection_heading_propagation`

### collection-layout

Remember the selected result layout

- Library and Discover · current · [static/results.js:13](../app/frontend/static/results.js#L13)
- **Inputs** Layout key and two pressed buttons
- **Variants** Grid or List
- **States** Stored preference or storage unavailable
- **Constraints** Share by Library collection and separate Discover paths.
- **Alternatives** Collection paging changes visible quantity.
- **Example** [static/results.js:39](../app/frontend/static/results.js#L39)
- No live example
- **Consumers** [static/results.js:39](../app/frontend/static/results.js#L39)
- **Verify** `e2e/test_library_navigation.py::test_collection_card_hover_and_list_art`

### collection-links

Reveal Exercise editing or return to the originating list from a report

- Detail actions in collection-heading · current · [static/account.js:225](../app/frontend/static/account.js#L225)
- **Inputs** Edit Exercise fragment or Back to Sessions link and same-origin referrer
- **Variants** Open disclosure, return through history
- **States** Direct visit, linked report, modified click
- **Constraints** Keep native destinations with no script. Use history only for known sections.
- **Alternatives** Other heading actions use native links or the Create menu.
- **Example** [static/account.js:253](../app/frontend/static/account.js#L253)
- No live example
- **Consumers** [static/account.js:253](../app/frontend/static/account.js#L253)
- **Verify** `e2e/test_collection_heading.py::test_collection_heading_keyboard`

### collection-paging

Reveal more rows or append fetched result cards and restore focus

- Library and Discover · current · [static/results.js:41](../app/frontend/static/results.js#L41)
- **Inputs** Rendered grids, total and pagination links
- **Variants** Local reveal, fetched Exercise batch or explicit page
- **States** Loading, retry, remaining count, complete, restored
- **Constraints** Insert server cards only. Preserve the query and focus the first new action.
- **Alternatives** Exercise pagination provides native page links.
- **Example** [static/results.js:165](../app/frontend/static/results.js#L165)
- No live example
- **Consumers** [static/results.js:165](../app/frontend/static/results.js#L165)
- **Verify** `e2e/test_library_navigation.py::test_library_reveals_twelve_at_a_time_and_restores_result`

### collection-search

Search a selected collection

- Library and Discover · current · [components/collections.html:178](../app/frontend/templates/components/collections.html#L178)
- **Inputs** Collection, query and optional Library reset URL
- **Variants** Library with reset or Discover inside filter form
- **States** Blank, typed or submitted
- **Constraints** Only Discover Workouts uses q.
- **Alternatives** Entry fields edit a draft without a search action.
- **Example** [components/collections.html:203](../app/frontend/templates/components/collections.html#L203)
- No live example
- **Consumers** [components/collections.html:203](../app/frontend/templates/components/collections.html#L203), [components/discovery.html:18](../app/frontend/templates/components/discovery.html#L18)
- **Verify** `e2e/test_library_navigation.py::test_all_library_views_keep_search_and_fit`

### collection-tabs

Switch destinations or views and show the current one

- Library, Discover and Progress · current · [components/collections.html:1](../app/frontend/templates/components/collections.html#L1)
- **Inputs** Navigation label, label and URL pairs, current label, segmented flag
- **Variants** Underlined destinations, period navigation with a separate range switch or segmented Library views
- **States** Active, inactive or horizontally overflowing
- **Constraints** Provide exactly one current label.
- **Alternatives** Main navigation changes site section.
- **Example** [programs/_navigation.html:6](../app/frontend/templates/programs/_navigation.html#L6)
- No live example
- **Consumers** [components/collections.html:96](../app/frontend/templates/components/collections.html#L96), [programs/_navigation.html:6](../app/frontend/templates/programs/_navigation.html#L6), [programs/_navigation.html:10](../app/frontend/templates/programs/_navigation.html#L10), [progress/_header.html:26](../app/frontend/templates/progress/_header.html#L26), [static/draft-picker.js:22](../app/frontend/static/draft-picker.js#L22), [static/draft-picker.js:23](../app/frontend/static/draft-picker.js#L23)
- **Verify** `e2e/test_library_navigation.py::test_all_library_views_keep_search_and_fit`

### collection-tile

Read a result title, source and facts in one shared card

- Library and Discover · current · [components/catalog_card.html:97](../app/frontend/templates/components/catalog_card.html#L97)
- **Inputs** Name, source, registered label and facts, cover or Exercise art, author, launch flag and optional search match
- **Variants** Grid and List for personal, Saved, Published and Discover results
- **States** Official, Community, archived, unavailable or withdrawn
- **Constraints** Use cover 0 to 5. Disable launch without a destination. Follow the [consumer map](ui-guide.md#collection-results).
- **Alternatives** Listing card adds navigation and bookmarks. Published tile selects a management destination.
- **Example** [components/library_cards.html:42](../app/frontend/templates/components/library_cards.html#L42)
- No live example
- **Consumers** [components/catalog_card.html:137](../app/frontend/templates/components/catalog_card.html#L137), [components/catalog_card.html:179](../app/frontend/templates/components/catalog_card.html#L179), [components/catalog_card.html:190](../app/frontend/templates/components/catalog_card.html#L190), [components/library_cards.html:42](../app/frontend/templates/components/library_cards.html#L42), [components/library_cards.html:44](../app/frontend/templates/components/library_cards.html#L44), [components/library_cards.html:86](../app/frontend/templates/components/library_cards.html#L86)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### comparison-tag

Compare a result with a previous attempt

- Progress · current · [progress/_direction.html:1](../app/frontend/templates/progress/_direction.html#L1)
- **Inputs** Server direction and change label
- **Variants** Increase, decrease or neutral
- **States** Prior result present
- **Constraints** Use text as well as color.
- **Alternatives** Card comparisons describe date ranges.
- **Example** [workouts/_positions.html:324](../app/frontend/templates/workouts/_positions.html#L324)
- No live example
- **Consumers** [sessions/_results.html:128](../app/frontend/templates/sessions/_results.html#L128), [workouts/_positions.html:324](../app/frontend/templates/workouts/_positions.html#L324)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### completed-exercise

Lock and move a completed Exercise

- static/active-session.js · current · [static/active-session.js:200](../app/frontend/static/active-session.js#L200)
- **Inputs** Accepted result and index
- **Variants** Set or Cardio
- **States** Partial or complete
- **Constraints** Remove Switch on first save. Preserve sequence on late replies.
- **Alternatives** Order save only moves unfinished cards.
- **Example** [static/active-session.js:190](../app/frontend/static/active-session.js#L190)
- No live example
- **Consumers** [static/active-session.js:190](../app/frontend/static/active-session.js#L190), [static/active-session.js:371](../app/frontend/static/active-session.js#L371)
- **Verify** `e2e/test_workout_order.py::test_choice_and_completion_while_drag_and_first_set_replies_wait`

### completed-run

Choose what to do after completing a Run

- programs/_details.html · current · [programs/_details.html:126](../app/frontend/templates/programs/_details.html#L126)
- **Inputs** Completed outcome
- **Variants** Discover or Done
- **States** Only after completion
- **Constraints** Leave Run again in the cover.
- **Alternatives** Run-history lists all attempts.
- **Example** [programs/detail.html:17](../app/frontend/templates/programs/detail.html#L17)
- No live example
- **Consumers** [programs/detail.html:17](../app/frontend/templates/programs/detail.html#L17)
- **Verify** `e2e/test_run_journey.py::test_past_programs`

### completed-today

Open today’s scheduled finish

- home/_program.html · current · [home/_program.html:1](../app/frontend/templates/home/_program.html#L1)
- **Inputs** Finished Session and Current flag
- **Variants** Compact or with elapsed time
- **States** Finished today
- **Constraints** Link the actual attempt, including after a rotation change.
- **Alternatives** Recent-sessions includes unscheduled finishes.
- **Example** [home/_choices.html:4](../app/frontend/templates/home/_choices.html#L4)
- No live example
- **Consumers** [home/_choices.html:4](../app/frontend/templates/home/_choices.html#L4), [home/_training.html:47](../app/frontend/templates/home/_training.html#L47)
- **Verify** `e2e/test_dashboard_visit.py::test_dashboard_visit`

### completion-order

Read accepted completion order

- static/active-session.js · current · [static/active-session.js:196](../app/frontend/static/active-session.js#L196)
- **Inputs** Save response
- **Variants** Set or Cardio
- **States** Pending or complete
- **Constraints** Use the server sequence.
- **Alternatives** Order save handles unfinished entries.
- **Example** [static/active-session.js:144](../app/frontend/static/active-session.js#L144)
- No live example
- **Consumers** [static/active-session.js:144](../app/frontend/static/active-session.js#L144), [static/active-session.js:371](../app/frontend/static/active-session.js#L371)
- **Verify** `e2e/test_workout_order.py::test_choice_and_completion_while_drag_and_first_set_replies_wait`

### confirm-exercise

Confirm a reviewed Exercise under its original identity

- Community publication and review · current · [exercises/_publication.html:39](../app/frontend/templates/exercises/_publication.html#L39)
- **Inputs** Release and return suffix
- **Variants** Direct or Published
- **States** New, update or republish
- **Constraints** Carry the reviewed author and digest.
- **Alternatives** Manage publication prepares the preview.
- **Example** [exercises/publish.html:7](../app/frontend/templates/exercises/publish.html#L7)
- No live example
- **Consumers** [exercises/publish.html:7](../app/frontend/templates/exercises/publish.html#L7)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### confirm-program

Submit Program details with the reviewed snapshot

- Community publication and review · current · [programs/_publication.html:111](../app/frontend/templates/programs/_publication.html#L111)
- **Inputs** Preview, publication and withdrawal state
- **Variants** With or without bundled releases
- **States** Publish, correct, update or republish
- **Constraints** Preserve reviewed author on bundled releases.
- **Alternatives** Workout confirmation takes no audience fields.
- **Example** [programs/_publication.html:131](../app/frontend/templates/programs/_publication.html#L131)
- No live example
- **Consumers** [programs/_publication.html:131](../app/frontend/templates/programs/_publication.html#L131)
- **Verify** `e2e/test_catalog_journeys.py::test_publish_preview_journey_on_phone_and_desktop`

### confirm-workout

Publish reviewed Workout advice and choices

- Community publication and review · current · [workouts/_publication.html:67](../app/frontend/templates/workouts/_publication.html#L67)
- **Inputs** Workout ID, preview, listing and return suffix
- **Variants** Personal or Published
- **States** Publish, update or republish
- **Constraints** Keep advice frozen through confirmation.
- **Alternatives** Program confirmation collects goals.
- **Example** [workouts/publish_preview.html:7](../app/frontend/templates/workouts/publish_preview.html#L7)
- No live example
- **Consumers** [workouts/publish_preview.html:7](../app/frontend/templates/workouts/publish_preview.html#L7)
- **Verify** `e2e/test_workout_publication.py::test_publish_workout_variation_on_phone`

### confirmation

Confirm or cancel a consequential action

- Shared controls · current · [components/choice_sheet.html:29](../app/frontend/templates/components/choice_sheet.html#L29)
- **Inputs** Dialog id, question, destination, verb and consequences as text
- **Variants** Archive, remove, stop or complete. Use reset for a named reminder reset and delete_finished for Cancel focus, trash icon and the mandatory deletion intent.
- **States** Cancel without POST or confirm once
- **Constraints** Use a specific verb and state the consequence.
- **Alternatives** sheet-heading for a plain dismissal
- **Example** [programs/_runs.html:76](../app/frontend/templates/programs/_runs.html#L76)
- [Local gallery](http://127.0.0.1:8023/#confirmation) · [Scenario](gallery/confirmation.html) · Open
- **Consumers** [exercises/_preview.html:151](../app/frontend/templates/exercises/_preview.html#L151), [programs/_runs.html:75](../app/frontend/templates/programs/_runs.html#L75), [programs/_runs.html:76](../app/frontend/templates/programs/_runs.html#L76), [programs/_runs.html:79](../app/frontend/templates/programs/_runs.html#L79), [sessions/detail.html:25](../app/frontend/templates/sessions/detail.html#L25), [workouts/_details.html:282](../app/frontend/templates/workouts/_details.html#L282), [workouts/_details.html:285](../app/frontend/templates/workouts/_details.html#L285), [workouts/_reminder.html:215](../app/frontend/templates/workouts/_reminder.html#L215)
- **Verify** `e2e/test_application_journeys.py::test_plans_can_be_archived_and_restored_from_planning`

### copy-fields

Choose a Workout to copy and its role

- Planning editor · current · [components/editor_fields.html:224](../app/frontend/templates/components/editor_fields.html#L224)
- **Inputs** Selected role and optional Library choices
- **Variants** Inline Library source and role or role alone
- **States** Regular or Supplementary
- **Constraints** Submit the role and selected source with the copy.
- **Alternatives** Placement fields edit an existing draft row.
- **Example** [components/workout_editor.html:85](../app/frontend/templates/components/workout_editor.html#L85)
- No live example
- **Consumers** [components/workout_editor.html:85](../app/frontend/templates/components/workout_editor.html#L85), [workouts/_role.html:2](../app/frontend/templates/workouts/_role.html#L2)
- **Verify** `e2e/test_ui_regressions.py::test_shared_field_spacing`

### correction-dialog

Coordinate saved result review and keyboard retry

- static/session-review.js · current · [static/session-review.js:51](../app/frontend/static/session-review.js#L51)
- **Inputs** Correction handlers and refresh callback
- **Variants** List, result or rating
- **States** Dirty, pending, failed, retried or finished
- **Constraints** Focus Retry changes after a failed set or Cardio request. Keep validation editable and retry a failed rating independently.
- **Alternatives** Log updates the focused row directly.
- **Example** [static/active-session.js:750](../app/frontend/static/active-session.js#L750)
- No live example
- **Consumers** [static/active-session.js:750](../app/frontend/static/active-session.js#L750)
- **Verify** `e2e/test_focused_training.py::test_retry_last_result_correction`

### correction-fields

Create a draft from the real effort fields

- static/session-review.js · current · [static/session-review.js:28](../app/frontend/static/session-review.js#L28)
- **Inputs** Selected row
- **Variants** Set or Cardio
- **States** Saved or already edited
- **Constraints** Relabel cloned controls and remove suggestions.
- **Alternatives** Inline edits reuse original fields.
- **Example** [static/session-review.js:107](../app/frontend/static/session-review.js#L107)
- No live example
- **Consumers** [static/session-review.js:107](../app/frontend/static/session-review.js#L107)
- **Verify** `e2e/test_focused_training.py::test_retry_last_result_correction`

### create-menu

Create a personal Program, Workout or Exercise

- components/create.html · current · [components/create.html:1](../app/frontend/templates/components/create.html#L1)
- **Inputs** Primary flag
- **Variants** Inline counts or Library heading
- **States** Disclosure or enhanced sheet
- **Constraints** Preserve all three native links without scripts.
- **Alternatives** New collection actions skip the chooser.
- **Example** [home/_dashboard.html:16](../app/frontend/templates/home/_dashboard.html#L16)
- No live example
- **Consumers** [components/collections.html:47](../app/frontend/templates/components/collections.html#L47), [home/_dashboard.html:16](../app/frontend/templates/home/_dashboard.html#L16)
- **Verify** `e2e/test_training_propagation.py::test_training_propagation`

### create-sheet

Open Create as a modal choice sheet

- static/training.js · current · [static/training.js:1](../app/frontend/static/training.js#L1)
- **Inputs** Create disclosure and template
- **Variants** Dashboard or Library
- **States** Opened before or after script load, dismissed or native fallback
- **Constraints** Move the original links and restore the trigger.
- **Alternatives** Account menu manages preferences.
- **Example** [static/training.js:33](../app/frontend/static/training.js#L33)
- No live example
- **Consumers** [static/training.js:33](../app/frontend/static/training.js#L33)
- **Verify** `e2e/test_training_propagation.py::test_training_propagation`

### created-exercise

Return a newly created Exercise to its caller

- Private Exercise creation · current · [exercises/_picker.html:9](../app/frontend/templates/exercises/_picker.html#L9)
- **Inputs** Server selection with identity and supported targets
- **Variants** Selection response with detail link
- **States** Created
- **Constraints** Use the persisted identity even when names match.
- **Alternatives** Picker result prompts for a selection.
- **Example** [exercises/_selected.html:2](../app/frontend/templates/exercises/_selected.html#L2)
- No live example
- **Consumers** [exercises/_selected.html:2](../app/frontend/templates/exercises/_selected.html#L2)
- **Verify** `e2e/test_exercise_editor.py::test_exercise_editor_propagates_shared_designs`

### current-effort

Reconcile Exercise progress and selection

- static/active-session.js · current · [static/active-session.js:1043](../app/frontend/static/active-session.js#L1043)
- **Inputs** Active card and accepted effort states
- **Variants** Strength, Cardio or choice
- **States** Pending, active or reviewing
- **Constraints** Preserve focus while saves settle.
- **Alternatives** Queue refresh only renders the list.
- **Example** [static/active-session.js:854](../app/frontend/static/active-session.js#L854)
- No live example
- **Consumers** [static/active-session.js:854](../app/frontend/static/active-session.js#L854), [static/active-session.js:954](../app/frontend/static/active-session.js#L954), [static/active-session.js:1153](../app/frontend/static/active-session.js#L1153), [static/active-session.js:1162](../app/frontend/static/active-session.js#L1162), [static/active-session.js:1167](../app/frontend/static/active-session.js#L1167), [static/active-session.js:1211](../app/frontend/static/active-session.js#L1211), [static/active-session.js:1218](../app/frontend/static/active-session.js#L1218)
- **Verify** `e2e/test_workout_order.py::test_choice_and_completion_while_drag_and_first_set_replies_wait`

### current-exercise

Inspect the current Exercise and open its guide

- sessions/_exercise.html · current · [sessions/_exercise.html:112](../app/frontend/templates/sessions/_exercise.html#L112)
- **Inputs** Card, prescription, choices and Cardio data
- **Variants** Pending, selected or removed
- **States** Guide or switch available
- **Constraints** Preserve occurrence identity in both launchers.
- **Alternatives** Exercise factsheet is a separate destination.
- **Example** [sessions/_exercise.html:274](../app/frontend/templates/sessions/_exercise.html#L274)
- No live example
- **Consumers** [sessions/_exercise.html:274](../app/frontend/templates/sessions/_exercise.html#L274)
- **Verify** `e2e/test_exercise_alternatives.py::test_exercise_guide_and_picker`

### custom-dates

Enter From and Through dates

- Progress · current · [progress/_controls.html:156](../app/frontend/templates/progress/_controls.html#L156)
- **Inputs** Start and end dates, dialog flag
- **Variants** Native GET or required dialog pair
- **States** Empty, applied or editing
- **Constraints** Use ISO local dates. Disable inactive fields only after enhancement.
- **Alternatives** Input dialog accepts just one value.
- **Example** [progress/_controls_script.html:6](../app/frontend/templates/progress/_controls_script.html#L6)
- [Local gallery](http://127.0.0.1:8023/#custom-dates) · [Scenario](gallery/custom-dates.html) · Ready, Required
- **Consumers** [progress/_controls_script.html:6](../app/frontend/templates/progress/_controls_script.html#L6), [progress/_filters.html:72](../app/frontend/templates/progress/_filters.html#L72)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

### custom-range

Apply a custom training period in a dialog

- Progress · current · [progress/_controls_script.html:3](../app/frontend/templates/progress/_controls_script.html#L3)
- **Inputs** Applied dates
- **Variants** Two required date fields
- **States** Open, invalid, dismissed or applied
- **Constraints** Closing must not submit or change the current view.
- **Alternatives** Recovery asks for one scalar.
- **Example** [progress/_controls_script.html:3](../app/frontend/templates/progress/_controls_script.html#L3)
- No live example
- **Consumers** [progress/_controls_script.html:3](../app/frontend/templates/progress/_controls_script.html#L3)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

### dashboard-columns

Arrange current training beside weekly activity

- home/_dashboard.html · current · [home/_dashboard.html:23](../app/frontend/templates/home/_dashboard.html#L23)
- **Inputs** Training, history and activity context
- **Variants** Two columns or ordered phone stack
- **States** Empty, featured or active
- **Constraints** Keep the goal before additional Programs on phones.
- **Alternatives** Current uses the Library grid.
- **Example** [home/dashboard.html:8](../app/frontend/templates/home/dashboard.html#L8)
- No live example
- **Consumers** [home/dashboard.html:8](../app/frontend/templates/home/dashboard.html#L8)
- **Verify** `e2e/test_access_and_dashboard.py::test_dashboard_shortcuts_and_empty_state`

### dashboard-heading

Greet the signed-in person on their local date

- home/_dashboard.html · current · [home/_dashboard.html:1](../app/frontend/templates/home/_dashboard.html#L1)
- **Inputs** Account name, date and counts
- **Variants** Wide or wrapped
- **States** New or returning account
- **Constraints** Show the first name and keep Create reachable.
- **Alternatives** Collection-heading supplies section navigation.
- **Example** [home/dashboard.html:7](../app/frontend/templates/home/dashboard.html#L7)
- No live example
- **Consumers** [home/dashboard.html:7](../app/frontend/templates/home/dashboard.html#L7)
- **Verify** `e2e/test_access_and_dashboard.py::test_dashboard_shortcuts_and_empty_state`

### day-selection

Restore the selected day through browser history

- static/training.js · current · [static/training.js:35](../app/frontend/static/training.js#L35)
- **Inputs** Date buttons and paired dialogs
- **Variants** Keyboard, pointer or Back
- **States** Selected, open or returning
- **Constraints** Restore focus after fragment navigation.
- **Alternatives** Schedule links focus weekday fields.
- **Example** [static/training.js:75](../app/frontend/static/training.js#L75)
- No live example
- **Consumers** [static/training.js:75](../app/frontend/static/training.js#L75)
- **Verify** `e2e/test_weekly_goal.py::test_weekly_goal_and_day_links`

### day-table

Inspect dates and counts in a dialog

- Progress · current · [progress/_calendar.html:124](../app/frontend/templates/progress/_calendar.html#L124)
- **Inputs** Activity bounds, time zone and days
- **Variants** Newest qualifying dates first
- **States** Closed, open or selected
- **Constraints** Omit zero days and use the same local calendar links.
- **Alternatives** Calendar grid includes empty days.
- **Example** [progress/_calendar.html:23](../app/frontend/templates/progress/_calendar.html#L23)
- No live example
- **Consumers** [progress/_calendar.html:23](../app/frontend/templates/progress/_calendar.html#L23), [progress/_calendar.html:124](../app/frontend/templates/progress/_calendar.html#L124)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### delete-link

Request removal of a Finished Session

- sessions/_report.html · current · [sessions/_report.html:248](../app/frontend/templates/sessions/_report.html#L248)
- **Inputs** Confirmation destination
- **Variants** Secondary destructive trigger
- **States** Ready or dialog open
- **Constraints** Only open confirmation.
- **Alternatives** Confirmation owns the POST.
- **Example** [sessions/detail.html:23](../app/frontend/templates/sessions/detail.html#L23)
- No live example
- **Consumers** [sessions/detail.html:23](../app/frontend/templates/sessions/detail.html#L23)
- **Verify** `e2e/test_session_history.py::test_finished_report`

### discard-attempt

Discard one Active Session and its saved results

- sessions/_options.html · current · [sessions/_options.html:77](../app/frontend/templates/sessions/_options.html#L77)
- **Inputs** Active Session ID and live count
- **Variants** Workout options
- **States** Waiting for saves or Undo, review, cancel or confirm
- **Constraints** Wait for accepted totals before opening. Explain what remains. Post only the chosen attempt.
- **Alternatives** Finished Session deletion requires a different intent.
- **Example** [sessions/_options.html:97](../app/frontend/templates/sessions/_options.html#L97)
- No live example
- **Consumers** [sessions/_options.html:97](../app/frontend/templates/sessions/_options.html#L97)
- **Verify** `e2e/test_focused_training.py::test_discard_waits_for_saved_count`

### discomfort

Rate an Exercise privately from zero to ten

- sessions/_sets.html · current · [sessions/_sets.html:186](../app/frontend/templates/sessions/_sets.html#L186)
- **Inputs** Session and Exercise card
- **Variants** Original or cloned select
- **States** Unset, draft, pending, saved or rejected
- **Constraints** Keep zero distinct from clearing the rating.
- **Alternatives** Set notes are specific to one effort.
- **Example** [sessions/active.html:95](../app/frontend/templates/sessions/active.html#L95)
- No live example
- **Consumers** [sessions/active.html:95](../app/frontend/templates/sessions/active.html#L95)
- **Verify** `e2e/test_set_controls.py::test_set_control_propagation`

### discover-navigation

Open the selected catalog and its personal creation action

- Discover · current · [components/collections.html:92](../app/frontend/templates/components/collections.html#L92)
- **Inputs** Collection and optional Exercise search suffix
- **Variants** Programs, Workouts or Exercises
- **States** Selected destination
- **Constraints** Only pass through Exercise query parameters.
- **Alternatives** Library navigation includes Current and private views.
- **Example** [programs/discover.html:8](../app/frontend/templates/programs/discover.html#L8)
- No live example
- **Consumers** [exercises/discover.html:10](../app/frontend/templates/exercises/discover.html#L10), [programs/discover.html:8](../app/frontend/templates/programs/discover.html#L8), [workouts/discover.html:8](../app/frontend/templates/workouts/discover.html#L8)
- **Verify** `e2e/test_catalog_journeys.py::test_discover_scopes_and_return`

### discover-shortcuts

Browse available plans and movements

- home/_dashboard.html · current · [home/_dashboard.html:90](../app/frontend/templates/home/_dashboard.html#L90)
- **Inputs** Counts keyed by collection
- **Variants** Programs, Workouts and Exercises
- **States** Empty or populated
- **Constraints** Link the corresponding catalog.
- **Alternatives** Training-counts opens private collections.
- **Example** [home/_dashboard.html:33](../app/frontend/templates/home/_dashboard.html#L33)
- No live example
- **Consumers** [home/_dashboard.html:33](../app/frontend/templates/home/_dashboard.html#L33)
- **Verify** `e2e/test_access_and_dashboard.py::test_dashboard_shortcuts_and_empty_state`

### dock-events

Route numbered set selection and sticky Log

- static/active-session.js · current · [static/active-session.js:1148](../app/frontend/static/active-session.js#L1148)
- **Inputs** Active selection and available actions
- **Variants** Set, hold or Cardio
- **States** Enabled, busy or finished
- **Constraints** Ignore repeat clicks while saving.
- **Alternatives** Order jumps between Exercises.
- **Example** [static/active-session.js:1191](../app/frontend/static/active-session.js#L1191)
- No live example
- **Consumers** [static/active-session.js:1191](../app/frontend/static/active-session.js#L1191)
- **Verify** `e2e/test_application_journeys.py::test_active_workout_logs_set_and_finishes_session`

### draft-actions

Keep save, cancel, feedback and optional undo together in a sticky draft footer

- Planning editors and Exercise creation · current · [components/draft_actions.html:63](../app/frontend/templates/components/draft_actions.html#L63)
- **Inputs** Editor kind, save label, cancel URL or embedded dismissal, optional error and archive notice
- **Variants** Program, Workout or Exercise, standalone or embedded
- **States** Ready, undo available, error and saving
- **Constraints** The Workout submit targets the external form. A nested Cancel must never submit. Pair with draft-clearance.
- **Alternatives** action for a single control without sticky placement or draft state
- **Example** [components/workout_editor.html:164](../app/frontend/templates/components/workout_editor.html#L164)
- No live example
- **Consumers** [components/exercise_editor.html:214](../app/frontend/templates/components/exercise_editor.html#L214), [components/program_editor.html:67](../app/frontend/templates/components/program_editor.html#L67), [components/workout_editor.html:164](../app/frontend/templates/components/workout_editor.html#L164)
- **Verify** `e2e/test_workout_creation.py::test_draft_actions_stay_clear_of_scrollable_fields`

### draft-clearance

Reserve scroll space for a wrapping draft footer

- Signed-in editors · current · [static/account.js:206](../app/frontend/static/account.js#L206)
- **Inputs** The rendered draft-actions footer
- **Variants** Program, Workout and Exercise footers with or without Undo.
- **States** Initial layout and resized footer
- **Constraints** Observe one footer per document.
- **Alternatives** page-frame aligns ordinary content without fixed actions.
- **Example** [static/account.js:215](../app/frontend/static/account.js#L215)
- No live example
- **Consumers** [static/account.js:215](../app/frontend/static/account.js#L215)
- **Verify** `e2e/test_workout_creation.py::test_draft_actions_stay_clear_of_scrollable_fields`

### draft-covers

Choose one of six cover images

- Program and Workout editors and Workout settings · current · [workouts/_covers.html:1](../app/frontend/templates/workouts/_covers.html#L1)
- **Inputs** Selected cover number
- **Variants** Header or settings
- **States** Checked, unchecked and keyboard focused
- **Constraints** Use native radios with distinct labels.
- **Alternatives** Choice group labels text options.
- **Example** [workouts/_settings.html:33](../app/frontend/templates/workouts/_settings.html#L33)
- No live example
- **Consumers** [components/workout_editor.html:39](../app/frontend/templates/components/workout_editor.html#L39), [workouts/_settings.html:33](../app/frontend/templates/workouts/_settings.html#L33)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### draft-disclosure

Align the heading and arrow of an expandable editor section

- Program planning · current · [plans.css:455](../app/frontend/plans.css#L455)
- **Inputs** Native details and summary with leading and trailing icons
- **Variants** Schedule and recovery or Exercise equipment
- **States** Collapsed and expanded
- **Constraints** Keep the summary keyboard accessible.
- **Alternatives** Draft rows add ordering controls.
- **Example** [components/program_editor.html:5](../app/frontend/templates/components/program_editor.html#L5)
- No live example
- **Consumers** [components/exercise_editor.html:92](../app/frontend/templates/components/exercise_editor.html#L92), [components/program_editor.html:5](../app/frontend/templates/components/program_editor.html#L5)
- **Verify** `e2e/test_draft_feedback.py::test_draft_feedback`

### draft-empty

Explain how to start an empty Program or Workout draft

- Planning editors · current · [components/draft_actions.html:1](../app/frontend/templates/components/draft_actions.html#L1)
- **Inputs** Symbol, title and guidance
- **Variants** Build a rotation in [Program](../app/frontend/templates/components/program_editor.html#L65) or choose the first Exercise in [Workout](../app/frontend/templates/components/workout_editor.html#L149)
- **States** Shown when the adjacent draft list is empty, including after removal. Hidden on add, undo or restore.
- **Constraints** Use within [draft-items](#draft-items) immediately before the list.
- **Alternatives** library-empty offers navigation or search reset outside the editor.
- **Example** [components/draft_actions.html:55](../app/frontend/templates/components/draft_actions.html#L55)
- [Local gallery](http://127.0.0.1:8023/#draft-empty) · [Scenario](gallery/draft-empty.html) · Program, Workout
- **Consumers** [components/draft_actions.html:55](../app/frontend/templates/components/draft_actions.html#L55), [components/draft_actions.html:57](../app/frontend/templates/components/draft_actions.html#L57)
- **Verify** `e2e/test_ui_regressions.py::test_shared_empty_draft_change`

### draft-heading

Navigate from the draft and open a template

- Planning editors · current · [components/workout_editor.html:1](../app/frontend/templates/components/workout_editor.html#L1)
- **Inputs** Current label, Program context and editing mode
- **Variants** Program, Workout or nested trail
- **States** Creating or editing
- **Constraints** Hide the trigger on existing Programs.
- **Alternatives** Plan breadcrumb has no template action.
- **Example** [components/workout_editor.html:159](../app/frontend/templates/components/workout_editor.html#L159)
- No live example
- **Consumers** [components/program_editor.html:36](../app/frontend/templates/components/program_editor.html#L36), [components/workout_editor.html:159](../app/frontend/templates/components/workout_editor.html#L159)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### draft-hero

Preview the name, workload and selected cover

- Planning editors · current · [components/workout_editor.html:25](../app/frontend/templates/components/workout_editor.html#L25)
- **Inputs** Kind, name, cover and plan flag
- **Variants** Program or Workout
- **States** Empty, titled and long names
- **Constraints** Keep live counts beside the title.
- **Alternatives** Workout cover summarizes a saved plan.
- **Example** [components/workout_editor.html:145](../app/frontend/templates/components/workout_editor.html#L145)
- No live example
- **Consumers** [components/program_editor.html:61](../app/frontend/templates/components/program_editor.html#L61), [components/workout_editor.html:145](../app/frontend/templates/components/workout_editor.html#L145)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### draft-items

Show the draft count, first-item prompt and controls for adding items

- Planning editors · current · [components/draft_actions.html:9](../app/frontend/templates/components/draft_actions.html#L9)
- **Inputs** program or workout
- **Variants** Create or import a Workout, or pick Exercises and toggle targets
- **States** Empty, populated, removed or restored
- **Constraints** The editor fills the list and manages count and focus. [draft-empty](#draft-empty) follows the list contents.
- **Alternatives** picker-row presents one match inside a picker.
- **Example** [components/program_editor.html:65](../app/frontend/templates/components/program_editor.html#L65)
- No live example
- **Consumers** [components/program_editor.html:65](../app/frontend/templates/components/program_editor.html#L65), [components/workout_editor.html:149](../app/frontend/templates/components/workout_editor.html#L149)
- **Verify** `e2e/test_workout_creation.py::test_empty_draft_transitions`

### draft-order

Move or remove a draft item by keyboard

- Planning editors · current · [components/workout_editor.html:43](../app/frontend/templates/components/workout_editor.html#L43)
- **Inputs** Item kind
- **Variants** Placement, position or choice
- **States** Enabled or unavailable at the ends
- **Constraints** Use a separate group for each item.
- **Alternatives** Draft actions operate on the entire form.
- **Example** [components/workout_editor.html:171](../app/frontend/templates/components/workout_editor.html#L171)
- No live example
- **Consumers** [components/program_editor.html:96](../app/frontend/templates/components/program_editor.html#L96), [components/workout_editor.html:171](../app/frontend/templates/components/workout_editor.html#L171)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### draft-picker

Add existing Workouts or choose Exercises without leaving a draft

- Planning · draft_picker() in components/draft_picker.html · current · [components/draft_picker.html:1](../app/frontend/templates/components/draft_picker.html#L1)
- **Inputs** Workouts with Library and Discover options or Exercises with thumbnail data
- **Variants** Ordered selection or single immediate choice
- **States** Open, cancelled, pending, selected, retry or empty
- **Constraints** Use picker-row to bind the search and selection. Exercise scopes and private creation only apply to Exercises.
- **Alternatives** Template-picker previews a replacement.
- **Example** [programs/new.html:11](../app/frontend/templates/programs/new.html#L11)
- No live example
- **Consumers** [programs/new.html:11](../app/frontend/templates/programs/new.html#L11), [workouts/new.html:14](../app/frontend/templates/workouts/new.html#L14)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### draft-rotation

Number Regular placements and populate weekday choices

- Program planning · current · [static/program-draft.js:52](../app/frontend/static/program-draft.js#L52)
- **Inputs** Ordered rows, roles and days
- **Variants** Distinct or duplicate names
- **States** Flexible, assigned or outside rotation
- **Constraints** Preserve day ownership when the order changes.
- **Alternatives** Draft summary counts every placement.
- **Example** [static/program-draft.js:119](../app/frontend/static/program-draft.js#L119)
- No live example
- **Consumers** [static/program-draft.js:119](../app/frontend/static/program-draft.js#L119), [static/program-draft.js:170](../app/frontend/static/program-draft.js#L170)
- **Verify** `e2e/test_program_edit.py::test_program_rotation_and_schedule`

### draft-row

Group a draft item with its expandable details

- Shared draft layout · current · [editors.css:257](../app/frontend/editors.css#L257)
- **Inputs** A placement or position with summary and actions
- **Variants** Program placement or Workout position
- **States** Expanded and collapsed
- **Constraints** Keep the summary keyboard accessible.
- **Alternatives** draft-items for the entire collection
- **Example** [components/program_editor.html:76](../app/frontend/templates/components/program_editor.html#L76)
- No live example
- **Consumers** [components/program_editor.html:76](../app/frontend/templates/components/program_editor.html#L76), [static/workout-draft.js:461](../app/frontend/static/workout-draft.js#L461)
- **Verify** `e2e/test_workout_creation.py::test_empty_draft_transitions`

### draft-summary

Update the Program cover, title, workload and recovery preview

- Program planning · current · [static/program-draft.js:23](../app/frontend/static/program-draft.js#L23)
- **Inputs** Name, cover, weeks, rest days and placement count
- **Variants** Short or long name
- **States** Open-ended, timed or invalid
- **Constraints** Count both roles toward the workload.
- **Alternatives** Draft rotation numbers only Regular placements.
- **Example** [static/program-draft.js:14](../app/frontend/static/program-draft.js#L14)
- No live example
- **Consumers** [static/program-draft.js:14](../app/frontend/static/program-draft.js#L14), [static/program-draft.js:94](../app/frontend/static/program-draft.js#L94)
- **Verify** `e2e/test_draft_feedback.py::test_draft_feedback`

### draft-symbols

Supply order controls and icons for browser-created choices

- Planning editors · current · [components/workout_editor.html:168](../app/frontend/templates/components/workout_editor.html#L168)
- **Inputs** Versioned Workout asset
- **Variants** Position and alternative templates
- **States** Ready to clone
- **Constraints** Use only named icons and the registered module.
- **Alternatives** Icon draws one symbol.
- **Example** [workouts/new.html:19](../app/frontend/templates/workouts/new.html#L19)
- No live example
- **Consumers** [workouts/new.html:19](../app/frontend/templates/workouts/new.html#L19)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### draft-targets

Prescribe targets and coaching notes for one Workout choice

- Planning editor · current · [static/workout-draft.js:115](../app/frontend/static/workout-draft.js#L115)
- **Inputs** Exercise selection and retained fields
- **Variants** Reps, timed strength or activity-specific measurements
- **States** Blank, retained or legacy
- **Constraints** Use target density for measurements and draft for notes.
- **Alternatives** Exercise choice facts describes the movement.
- **Example** [static/workout-draft.js:454](../app/frontend/static/workout-draft.js#L454)
- No live example
- **Consumers** [static/workout-draft.js:454](../app/frontend/static/workout-draft.js#L454)
- **Verify** `e2e/test_ui_regressions.py::test_shared_field_spacing`

### draft-tools

Align the controls for one draft item

- Shared draft layout · current · [editors.css:258](../app/frontend/editors.css#L258)
- **Inputs** Item label and available controls
- **Variants** Placement, position or choice
- **States** Populated, with unavailable moves disabled
- **Constraints** Allow wrapping and keep controls reachable by keyboard.
- **Alternatives** draft-actions saves or cancels the entire draft.
- **Example** [components/workout_editor.html:45](../app/frontend/templates/components/workout_editor.html#L45)
- No live example
- **Consumers** [components/workout_editor.html:45](../app/frontend/templates/components/workout_editor.html#L45), [static/workout-draft.js:441](../app/frontend/static/workout-draft.js#L441)
- **Verify** `e2e/test_workout_creation.py::test_empty_draft_transitions`

### duration-entry

Fill a stopped or previous duration

- static/active-session.js · current · [static/active-session.js:234](../app/frontend/static/active-session.js#L234)
- **Inputs** Form and elapsed seconds
- **Variants** Manual or timer input
- **States** Editable or restored
- **Constraints** Fill all three parts and refresh rates.
- **Alternatives** Timer duration formats the live clock.
- **Example** [static/active-session.js:246](../app/frontend/static/active-session.js#L246)
- No live example
- **Consumers** [static/active-session.js:246](../app/frontend/static/active-session.js#L246), [static/active-session.js:301](../app/frontend/static/active-session.js#L301)
- **Verify** `e2e/test_cardio_session.py::test_mobile_mixed_session_records_repeated_cardio_and_strength`

### duration-label

Display a compact planned duration

- Standalone and nested Workout drafts · current · [static/workout-draft.js:65](../app/frontend/static/workout-draft.js#L65)
- **Inputs** Seconds
- **Variants** Whole minutes or clock
- **States** Minute, partial minute or hour
- **Constraints** Keep seconds when present.
- **Alternatives** Workout clock reads the field.
- **Example** [static/workout-draft.js:94](../app/frontend/static/workout-draft.js#L94)
- No live example
- **Consumers** [static/workout-draft.js:94](../app/frontend/static/workout-draft.js#L94), [static/workout-draft.js:321](../app/frontend/static/workout-draft.js#L321)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### edit-exercise-details

Correct personal guidance and demo URL

- exercises/_management.html · current · [exercises/_management.html:12](../app/frontend/templates/exercises/_management.html#L12)
- **Inputs** Exercise details, query and edit error
- **Variants** Private correction
- **States** Closed, invalid with values, submitting
- **Constraints** Changes cannot redefine the movement.
- **Alternatives** Exercise builder creates a new identity.
- **Example** [exercises/_management.html:4](../app/frontend/templates/exercises/_management.html#L4)
- No live example
- **Consumers** [exercises/_management.html:4](../app/frontend/templates/exercises/_management.html#L4)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### edit-exercise-equipment

Correct category and equipment requirements together

- exercises/_management.html · current · [exercises/_management.html:52](../app/frontend/templates/exercises/_management.html#L52)
- **Inputs** Equipment options, saved selection, requirements and error
- **Variants** Strength requires a category, cardio permits none
- **States** Closed, invalid or submitting
- **Constraints** Retain the return query.
- **Alternatives** Equipment requirements omits the filter category.
- **Example** [exercises/_management.html:5](../app/frontend/templates/exercises/_management.html#L5)
- No live example
- **Consumers** [exercises/_management.html:5](../app/frontend/templates/exercises/_management.html#L5)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### effort-layout

Group saved measurements and notes within a selection

- Progress · current · [progress.css:618](../app/frontend/progress.css#L618)
- **Inputs** Effort lines, positions and records
- **Variants** Sets or Cardio efforts
- **States** Table or selected detail
- **Constraints** Keep notes with their own occurrence.
- **Alternatives** History entries summarize an entire attempt.
- **Example** [progress/_efforts.html:48](../app/frontend/templates/progress/_efforts.html#L48)
- No live example
- **Consumers** [progress/_efforts.html:48](../app/frontend/templates/progress/_efforts.html#L48), [progress/_efforts.html:68](../app/frontend/templates/progress/_efforts.html#L68)
- **Verify** `e2e/test_cardio_exercise_progress.py::test_cardio_exercise_chart_selection_and_drilldown`

### effort-name

Name the effort in review and the saved bar

- static/session-review.js · current · [static/session-review.js:1](../app/frontend/static/session-review.js#L1)
- **Inputs** Effort row
- **Variants** Set, side or Cardio
- **States** Recorded
- **Constraints** Keep the side in the name.
- **Alternatives** Exercise titles label the whole card.
- **Example** [static/session-review.js:23](../app/frontend/static/session-review.js#L23)
- No live example
- **Consumers** [static/session-review.js:23](../app/frontend/static/session-review.js#L23), [static/session-review.js:105](../app/frontend/static/session-review.js#L105), [static/session-review.js:219](../app/frontend/static/session-review.js#L219)
- **Verify** `e2e/test_focused_training.py::test_review_all_logged`

### effort-notes

Read private notes and discomfort ratings

- Progress · current · [progress/_efforts.html:38](../app/frontend/templates/progress/_efforts.html#L38)
- **Inputs** Effort and whether to show the rating
- **Variants** Note, rating or both
- **States** Absent or recorded
- **Constraints** Keep line breaks and avoid repeated ratings.
- **Alternatives** Set summary omits notes.
- **Example** [progress/_efforts.html:58](../app/frontend/templates/progress/_efforts.html#L58)
- No live example
- **Consumers** [progress/_efforts.html:58](../app/frontend/templates/progress/_efforts.html#L58), [progress/_efforts.html:92](../app/frontend/templates/progress/_efforts.html#L92)
- **Verify** `e2e/test_progress_workout_journey.py::test_repeated_hold_attempt_keeps_positions_sides_and_notes`

### effort-records

Match record badges to individual efforts

- Progress · current · [progress/_efforts.html:10](../app/frontend/templates/progress/_efforts.html#L10)
- **Inputs** Records and previous best
- **Variants** Cardio occurrence or strength result
- **States** Baseline or improved
- **Constraints** Only show the winning occurrence.
- **Alternatives** Record highlights link to full reports.
- **Example** [progress/_efforts.html:60](../app/frontend/templates/progress/_efforts.html#L60)
- No live example
- **Consumers** [progress/_efforts.html:60](../app/frontend/templates/progress/_efforts.html#L60), [progress/_exercise.html:295](../app/frontend/templates/progress/_exercise.html#L295)
- **Verify** `e2e/test_cardio_exercise_progress.py::test_cardio_exercise_chart_selection_and_drilldown`

### effort-stepper

Adjust weight, reps or seconds beside a typed value

- sessions/_sets.html · current · [sessions/_sets.html:112](../app/frontend/templates/sessions/_sets.html#L112)
- **Inputs** Set, quantity, value, suggestion and comparison flag
- **Variants** Decimal kg or whole counts
- **States** Blank, suggested, zero, edited or locked
- **Constraints** Preserve explicit zero and use suggestions as placeholders.
- **Alternatives** A single input cannot adjust in the saved weight increment.
- **Example** [sessions/_sets.html:157](../app/frontend/templates/sessions/_sets.html#L157)
- No live example
- **Consumers** [sessions/_sets.html:157](../app/frontend/templates/sessions/_sets.html#L157), [sessions/_sets.html:158](../app/frontend/templates/sessions/_sets.html#L158)
- **Verify** `e2e/test_set_controls.py::test_set_control_propagation`

### effort-timer

Start, pause, resume or stop a Hold or Cardio timer

- sessions/_cardio.html · current · [sessions/_cardio.html:168](../app/frontend/templates/sessions/_cardio.html#L168)
- **Inputs** Target seconds and optional set, side and preparation
- **Variants** Hold countdown or Cardio stopwatch
- **States** Ready, preparing, running, paused, overtime, stopped or failed
- **Constraints** Use the set status for Hold and a local status for Cardio.
- **Alternatives** Rest actions count time between sets.
- **Example** [sessions/active.html:84](../app/frontend/templates/sessions/active.html#L84)
- No live example
- **Consumers** [sessions/_cardio.html:112](../app/frontend/templates/sessions/_cardio.html#L112), [sessions/active.html:84](../app/frontend/templates/sessions/active.html#L84)
- **Verify** `e2e/test_effort_timers.py::test_effort_timer_propagation`

### elapsed-clock

Refresh elapsed training time

- static/session-dialogs.js · current · [static/session-dialogs.js:298](../app/frontend/static/session-dialogs.js#L298)
- **Inputs** Offset start timestamps
- **Variants** Minutes or hours
- **States** Shell before page content, main at DOMContentLoaded, each second and pageshow
- **Constraints** Do not start a timer without a clock.
- **Alternatives** Elapsed-time supplies the no-script value.
- **Example** [static/session-dialogs.js:334](../app/frontend/static/session-dialogs.js#L334)
- No live example
- **Consumers** [static/session-dialogs.js:334](../app/frontend/static/session-dialogs.js#L334)
- **Verify** `e2e/test_resume_link.py::test_resume_from_training_pages`

### elapsed-time

Show when training began

- components/resume.html · current · [components/resume.html:1](../app/frontend/templates/components/resume.html#L1)
- **Inputs** Session start and user time zone
- **Variants** Dashboard cover or Resume strip
- **States** Started time or elapsed clock
- **Constraints** Keep the offset when handing off to the clock.
- **Alternatives** Session Set timers measure individual efforts.
- **Example** [home/_suggestions.html:16](../app/frontend/templates/home/_suggestions.html#L16)
- No live example
- **Consumers** [components/resume.html:31](../app/frontend/templates/components/resume.html#L31), [home/_suggestions.html:16](../app/frontend/templates/home/_suggestions.html#L16)
- **Verify** `e2e/test_resume_link.py::test_resume_from_training_pages`

### embedded-creation

Submit a private Exercise without losing the parent draft

- Private Exercise creation · current · [static/private-editor.js:1](../app/frontend/static/private-editor.js#L1)
- **Inputs** Selection callback and search term
- **Variants** Initial frame or rejected response
- **States** Saving, retry, selection or cancellation
- **Constraints** Replace only the child document on rejection. Return one saved identity.
- **Alternatives** Exercise controls manage the form inside the frame.
- **Example** [exercises/_picker.html:5](../app/frontend/templates/exercises/_picker.html#L5)
- No live example
- **Consumers** [exercises/_picker.html:5](../app/frontend/templates/exercises/_picker.html#L5)
- **Verify** `e2e/test_exercise_editor.py::test_exercise_editor_propagates_shared_designs`

### empty-measure

Explain an unavailable Exercise measurement

- Progress · current · [progress/_exercise.html:182](../app/frontend/templates/progress/_exercise.html#L182)
- **Inputs** Selected metric label
- **Variants** Missing measurements
- **States** No chart values
- **Constraints** Keep incomplete sessions in the table.
- **Alternatives** Progress empty handles no qualifying sessions.
- **Example** [progress/_exercise.html:182](../app/frontend/templates/progress/_exercise.html#L182)
- No live example
- **Consumers** [progress/_exercise.html:182](../app/frontend/templates/progress/_exercise.html#L182)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### entry-field

Enter a labeled text, number or multiline value

- Shared controls · current · [components/forms.html:97](../app/frontend/templates/components/forms.html#L97)
- **Inputs** Name, label, value, placeholder, kind, required, limit, minimum, maximum, validate, error, autofocus, draft
- **Variants** Text, bounded number or two-row multiline. Use draft=true for responsive stacked fields.
- **States** Blank, retained value, required, optional and invalid
- **Constraints** Provide bounds for numbers. Use validate for inline text and number errors.
- **Alternatives** select-field for fixed values
- **Example** [components/forms.html:144](../app/frontend/templates/components/forms.html#L144)
- [Local gallery](http://127.0.0.1:8023/#entry-field) · [Scenario](gallery/entry-field.html) · Text, Number, Multiline, Invalid
- **Consumers** [components/forms.html:144](../app/frontend/templates/components/forms.html#L144), [components/forms.html:147](../app/frontend/templates/components/forms.html#L147), [components/forms.html:150](../app/frontend/templates/components/forms.html#L150), [components/forms.html:177](../app/frontend/templates/components/forms.html#L177), [components/forms.html:178](../app/frontend/templates/components/forms.html#L178), [components/input_dialog.html:16](../app/frontend/templates/components/input_dialog.html#L16)
- **Verify** `e2e/test_ui_regressions.py::test_shared_form_controls`

### equipment-alternatives

Inspect missing equipment and preselected alternatives

- programs/_equipment.html · current · [programs/_equipment.html:21](../app/frontend/templates/programs/_equipment.html#L21)
- **Inputs** Workout, requirements, prescribed option and targets
- **Variants** Missing or automatic
- **States** No matches, open or collapsed
- **Constraints** Keep reviewed names and target units.
- **Alternatives** Setup-contents lists equipment.
- **Example** [programs/_equipment.html:98](../app/frontend/templates/programs/_equipment.html#L98)
- No live example
- **Consumers** [programs/_equipment.html:98](../app/frontend/templates/programs/_equipment.html#L98)
- **Verify** `e2e/test_equipment_setups.py::test_discover_and_train_with_setup`

### equipment-disclosure

Review required equipment without opening the whole list

- Private Exercise creation · current · [components/exercise_editor.html:87](../app/frontend/templates/components/exercise_editor.html#L87)
- **Inputs** Errors and equipment requirements
- **Variants** Collapsed summary or open choices
- **States** Unspecified, selected, invalid
- **Constraints** Open on a requirement error.
- **Alternatives** Equipment requirements alone serves inline editing.
- **Example** [components/exercise_editor.html:210](../app/frontend/templates/components/exercise_editor.html#L210)
- No live example
- **Consumers** [components/exercise_editor.html:210](../app/frontend/templates/components/exercise_editor.html#L210)
- **Verify** `e2e/test_exercise_editor.py::test_exercise_editor_propagates_shared_designs`

### equipment-form

Inspect coverage before changing equipment

- programs/_equipment.html · current · [programs/_equipment.html:84](../app/frontend/templates/programs/_equipment.html#L84)
- **Inputs** Private setup and previews
- **Variants** Per setup or manual choice
- **States** Empty, partial or full coverage
- **Constraints** Do not change saved preferences until submission.
- **Alternatives** Equipment-setup selects the key.
- **Example** [programs/_preferences.html:23](../app/frontend/templates/programs/_preferences.html#L23)
- No live example
- **Consumers** [programs/_preferences.html:23](../app/frontend/templates/programs/_preferences.html#L23)
- **Verify** `e2e/test_equipment_setups.py::test_discover_and_train_with_setup`

### equipment-preview

Reveal the chosen equipment preview

- static/program-detail.js · current · [static/program-detail.js:61](../app/frontend/static/program-detail.js#L61)
- **Inputs** Setup selector and matching server previews
- **Variants** Manual or fixed equipment
- **States** Initial, changed or reset
- **Constraints** Reveal only one matching preview.
- **Alternatives** Rest-preview calculates dates.
- **Example** [static/program-detail.js:75](../app/frontend/static/program-detail.js#L75)
- No live example
- **Consumers** [static/program-detail.js:75](../app/frontend/static/program-detail.js#L75)
- **Verify** `e2e/test_equipment_setups.py::test_discover_and_train_with_setup`

### equipment-requirements

Choose required equipment and accessories

- Private Exercise creation · current · [exercises/_requirements.html:1](../app/frontend/templates/exercises/_requirements.html#L1)
- **Inputs** Equipment choices, defaults, retained selection and collapsible flag
- **Variants** Inline management or compact creation
- **States** Unknown, no extra equipment or selected items
- **Constraints** Keep individual items distinct from the category.
- **Alternatives** Classification chooses only a category.
- **Example** [components/exercise_editor.html:102](../app/frontend/templates/components/exercise_editor.html#L102)
- No live example
- **Consumers** [components/exercise_editor.html:102](../app/frontend/templates/components/exercise_editor.html#L102), [exercises/_management.html:86](../app/frontend/templates/exercises/_management.html#L86)
- **Verify** `e2e/test_exercise_editor.py::test_exercise_editor_propagates_shared_designs`

### equipment-setup

Choose private equipment for a Program

- programs/_setup.html · current · [programs/_setup.html:7](../app/frontend/templates/programs/_setup.html#L7)
- **Inputs** Setup key, labels and optional previews
- **Variants** Before following or in personal settings
- **States** No preference or selected
- **Constraints** Associate with setup-form even in a fetched preview.
- **Alternatives** Select-field uses identical option labels and values.
- **Example** [programs/_preview.html:16](../app/frontend/templates/programs/_preview.html#L16)
- No live example
- **Consumers** [programs/_equipment.html:89](../app/frontend/templates/programs/_equipment.html#L89), [programs/_preview.html:16](../app/frontend/templates/programs/_preview.html#L16)
- **Verify** `e2e/test_equipment_setups.py::test_discover_and_train_with_setup`

### equipment-suggestions

Suggest required items and summarize checked accessories

- Private Exercise creation · current · [static/exercise-equipment.js:1](../app/frontend/static/exercise-equipment.js#L1)
- **Inputs** Category defaults, alternatives and checkboxes
- **Variants** Inline or live summary
- **States** Suggested, manually selected, cleared
- **Constraints** Keep manually selected accessories when the category changes.
- **Alternatives** Exercise controls manage type and muscle roles.
- **Example** [exercises/_requirements.html:30](../app/frontend/templates/exercises/_requirements.html#L30)
- No live example
- **Consumers** [exercises/_requirements.html:30](../app/frontend/templates/exercises/_requirements.html#L30)
- **Verify** `e2e/test_exercise_editor.py::test_exercise_editor_propagates_shared_designs`

### error-notice

Explain a failed request and status

- error.html · current · [error.html:7](../app/frontend/templates/error.html#L7)
- **Inputs** Status code, title, explanation and recovery data
- **Variants** Full page
- **States** Login required, missing, conflict, unavailable
- **Constraints** Only render public details to visitors.
- **Alternatives** feedback for field errors.
- **Example** [error.html:4](../app/frontend/templates/error.html#L4)
- No live example
- **Consumers** [error.html:4](../app/frontend/templates/error.html#L4)
- **Verify** `e2e/test_access_and_dashboard.py::test_local_sign_in_sign_out_navigation_and_theme`

### exercise-actions

Track, archive, copy or reopen an Exercise

- Library and Discover · current · [exercises/_preview.html:122](../app/frontend/templates/exercises/_preview.html#L122)
- **Inputs** Personal ownership, revision and existing copy
- **Variants** Personal tracking or adoption
- **States** Archived, current, absent or unavailable
- **Constraints** Confirm archival.
- **Alternatives** Use follow-actions for Programs.
- **Example** [components/preview_sheet.html:54](../app/frontend/templates/components/preview_sheet.html#L54)
- No live example
- **Consumers** [components/preview_sheet.html:54](../app/frontend/templates/components/preview_sheet.html#L54)
- **Verify** `e2e/test_catalog_journeys.py::test_exercise_bookmark_and_filtered_return`

### exercise-anatomy

Inspect muscles or supported cardio measurements

- Library and Discover · current · [exercises/_preview.html:69](../app/frontend/templates/exercises/_preview.html#L69)
- **Inputs** Exercise, muscle roles and supported measurements
- **Variants** Anatomy card or measurement labels
- **States** Known or unspecified activity
- **Constraints** Use anatomy only for strength.
- **Alternatives** Preview-muscles combines a whole Workout.
- **Example** [exercises/_preview.html:3](../app/frontend/templates/exercises/_preview.html#L3)
- No live example
- **Consumers** [exercises/_preview.html:3](../app/frontend/templates/exercises/_preview.html#L3)
- **Verify** `e2e/test_catalog_journeys.py::test_exercise_bookmark_and_filtered_return`

### exercise-art

Illustrate an Exercise without repeating its name

- Library, Discover and Progress · current · [components/catalog_card.html:5](../app/frontend/templates/components/catalog_card.html#L5)
- **Inputs** Exercise and muscle palette
- **Variants** Cardio pulse or muscle map, compact for Progress selectors
- **States** Grid thumbnail or compact list
- **Constraints** Keep the graphic decorative.
- **Alternatives** Catalog covers illustrate plans.
- **Example** [components/catalog_card.html:155](../app/frontend/templates/components/catalog_card.html#L155)
- No live example
- **Consumers** [components/catalog_card.html:155](../app/frontend/templates/components/catalog_card.html#L155), [components/library_cards.html:44](../app/frontend/templates/components/library_cards.html#L44), [components/library_cards.html:96](../app/frontend/templates/components/library_cards.html#L96), [progress/_controls.html:36](../app/frontend/templates/progress/_controls.html#L36)
- **Verify** `e2e/test_library_navigation.py::test_exercise_art_is_decorative`

### exercise-artwork

Identify an Exercise at a glance

- sessions/_exercise.html · current · [sessions/_exercise.html:5](../app/frontend/templates/sessions/_exercise.html#L5)
- **Inputs** Guide and Cardio flag
- **Variants** Map, pulse or lift
- **States** Known muscles or fallback
- **Constraints** Use the registered anatomy thumbnail.
- **Alternatives** Full anatomy includes region names.
- **Example** [sessions/_exercise.html:52](../app/frontend/templates/sessions/_exercise.html#L52)
- No live example
- **Consumers** [sessions/_exercise.html:52](../app/frontend/templates/sessions/_exercise.html#L52), [sessions/_exercise.html:154](../app/frontend/templates/sessions/_exercise.html#L154), [sessions/_exercise.html:209](../app/frontend/templates/sessions/_exercise.html#L209)
- **Verify** `e2e/test_active_navigation.py::test_active_navigation_propagation`

### exercise-author

Identify a shared Exercise and reach its public actions

- Library and Discover · current · [exercises/_preview.html:95](../app/frontend/templates/exercises/_preview.html#L95)
- **Inputs** Author, saved state, report state and installation
- **Variants** Official or Community
- **States** Installed, missing or own listing
- **Constraints** Use preview-credit for attribution.
- **Alternatives** Management is private.
- **Example** [exercises/_preview.html:4](../app/frontend/templates/exercises/_preview.html#L4)
- No live example
- **Consumers** [exercises/_preview.html:4](../app/frontend/templates/exercises/_preview.html#L4)
- **Verify** `e2e/test_catalog_journeys.py::test_exercise_bookmark_and_filtered_return`

### exercise-builder

Create a private Exercise in Library or inside a Workout

- Private Exercise creation · current · [components/exercise_editor.html:179](../app/frontend/templates/components/exercise_editor.html#L179)
- **Inputs** Embedded flag and server draft, options and errors
- **Variants** Standalone or embedded form
- **States** Strength, timed hold, Cardio, invalid and resubmitted
- **Constraints** Compose classification, guidance, role assignment and draft actions. Preserve the return query.
- **Alternatives** Exercise picker selects existing results.
- **Example** [exercises/new.html:7](../app/frontend/templates/exercises/new.html#L7)
- No live example
- **Consumers** [exercises/new.html:7](../app/frontend/templates/exercises/new.html#L7)
- **Verify** `e2e/test_exercise_editor.py::test_exercise_editor_propagates_shared_designs`

### exercise-card

Anchor an Exercise by prescribed occurrence

- sessions/active.html · current · [sessions/active.html:35](../app/frontend/templates/sessions/active.html#L35)
- **Inputs** Ordered cards and selection revision
- **Variants** Pending, Strength or Cardio
- **States** Active, hidden or completed
- **Constraints** Retain the same position while replacing content.
- **Alternatives** Queue row jumps to this card.
- **Example** [sessions/active.html:35](../app/frontend/templates/sessions/active.html#L35)
- No live example
- **Consumers** [sessions/active.html:35](../app/frontend/templates/sessions/active.html#L35)
- **Verify** `e2e/test_exercise_alternatives.py::test_exercise_guide_and_picker`

### exercise-cards

Find Exercises in current performance order

- static/active-session.js · current · [static/active-session.js:477](../app/frontend/static/active-session.js#L477)
- **Inputs** Exercise list
- **Variants** Unfinished and completed
- **States** Initial or reordered
- **Constraints** Read occurrence order from the active list.
- **Alternatives** Queue rows are a projection.
- **Example** [static/active-session.js:481](../app/frontend/static/active-session.js#L481)
- No live example
- **Consumers** [static/active-session.js:209](../app/frontend/static/active-session.js#L209), [static/active-session.js:481](../app/frontend/static/active-session.js#L481), [static/active-session.js:490](../app/frontend/static/active-session.js#L490), [static/active-session.js:492](../app/frontend/static/active-session.js#L492), [static/active-session.js:507](../app/frontend/static/active-session.js#L507), [static/active-session.js:519](../app/frontend/static/active-session.js#L519), [static/active-session.js:681](../app/frontend/static/active-session.js#L681), [static/active-session.js:766](../app/frontend/static/active-session.js#L766), [static/active-session.js:937](../app/frontend/static/active-session.js#L937), [static/active-session.js:1044](../app/frontend/static/active-session.js#L1044), [static/active-session.js:1203](../app/frontend/static/active-session.js#L1203)
- **Verify** `e2e/test_workout_order.py::test_active_session_saves_rapid_moves_in_order`

### exercise-choice-facts

Identify an Exercise in a picker and draft

- Planning · describe() in static/workout-draft.js · current · [static/workout-draft.js:192](../app/frontend/static/workout-draft.js#L192)
- **Inputs** Exercise and timed label
- **Variants** Strength, hold or cardio
- **States** Private, Official or Community
- **Constraints** Include available equipment and credit.
- **Alternatives** Workout-metrics summarizes positions.
- **Example** [static/workout-draft.js:237](../app/frontend/static/workout-draft.js#L237)
- No live example
- **Consumers** [static/workout-draft.js:237](../app/frontend/static/workout-draft.js#L237), [static/workout-draft.js:444](../app/frontend/static/workout-draft.js#L444)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### exercise-choices

Choose or Switch a prescribed Exercise

- sessions/_exercise.html · current · [sessions/_exercise.html:16](../app/frontend/templates/sessions/_exercise.html#L16)
- **Inputs** Options and previous position ID
- **Variants** Pending or switch form
- **States** Current, available, saving or failed
- **Constraints** Submit option ID even for identical labels.
- **Alternatives** Exercise picker searches the catalog.
- **Example** [sessions/_exercise.html:107](../app/frontend/templates/sessions/_exercise.html#L107)
- No live example
- **Consumers** [sessions/_exercise.html:107](../app/frontend/templates/sessions/_exercise.html#L107), [sessions/_exercise.html:128](../app/frontend/templates/sessions/_exercise.html#L128)
- **Verify** `e2e/test_active_navigation.py::test_active_navigation_propagation`

### exercise-classification

Classify a private Exercise

- Planning editor · current · [components/editor_fields.html:75](../app/frontend/templates/components/editor_fields.html#L75)
- **Inputs** Form, errors, type flags, activity selection and labels, activity, equipment and category choices
- **Variants** Strength unit and category or Cardio activity
- **States** New, selected or invalid
- **Constraints** Keep equipment available for both types.
- **Alternatives** Select field describes one Settings choice.
- **Example** [components/exercise_editor.html:208](../app/frontend/templates/components/exercise_editor.html#L208)
- No live example
- **Consumers** [components/exercise_editor.html:208](../app/frontend/templates/components/exercise_editor.html#L208)
- **Verify** `e2e/test_ui_regressions.py::test_shared_field_spacing`

### exercise-consent

Approve publishing each private Exercise and alternative

- Community publication and review · current · [components/private_exercises.html:1](../app/frontend/templates/components/private_exercises.html#L1)
- **Inputs** Parent and drafts
- **Variants** Program or Workout
- **States** Unchecked, incomplete or ready
- **Constraints** Require explicit consent for every movement.
- **Alternatives** Replacement links keep a movement private.
- **Example** [components/private_exercises.html:68](../app/frontend/templates/components/private_exercises.html#L68)
- No live example
- **Consumers** [components/private_exercises.html:68](../app/frontend/templates/components/private_exercises.html#L68)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### exercise-controls

Update Exercise previews and dynamic muscle inputs

- Private Exercise creation · current · [static/exercise-editor.js:1](../app/frontend/static/exercise-editor.js#L1)
- **Inputs** Server role palette, indexed rows and current field values
- **Variants** Standalone or embedded form
- **States** Type changes, role toggle, cancellation and focused error
- **Constraints** Use only server roles and rendered muscle controls for dynamic values.
- **Alternatives** Equipment suggestions govern accessories.
- **Example** [components/exercise_editor.html:219](../app/frontend/templates/components/exercise_editor.html#L219)
- No live example
- **Consumers** [components/exercise_editor.html:219](../app/frontend/templates/components/exercise_editor.html#L219)
- **Verify** `e2e/test_exercise_editor.py::test_exercise_editor_propagates_shared_designs`

### exercise-facts

Show equipment and category for an Exercise

- Library and Discover · current · [components/catalog_card.html:34](../app/frontend/templates/components/catalog_card.html#L34)
- **Inputs** Exercise
- **Variants** Timed or counted
- **States** Named equipment or none
- **Constraints** Include timing when measured in seconds.
- **Alternatives** Exercise focus names the activity.
- **Example** [components/catalog_card.html:162](../app/frontend/templates/components/catalog_card.html#L162)
- No live example
- **Consumers** [components/catalog_card.html:162](../app/frontend/templates/components/catalog_card.html#L162), [components/library_cards.html:44](../app/frontend/templates/components/library_cards.html#L44), [components/library_cards.html:101](../app/frontend/templates/components/library_cards.html#L101)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### exercise-factsheet

Read movement details, instructions and equipment

- Library and Discover · current · [exercises/_preview.html:1](../app/frontend/templates/exercises/_preview.html#L1)
- **Inputs** Exercise, requirements, measurements and access context
- **Variants** Strength or cardio
- **States** Shared, private, missing or archived
- **Constraints** Expose management only for personal Exercises.
- **Alternatives** Exercise-facts gives short card text.
- **Example** [components/preview_sheet.html:45](../app/frontend/templates/components/preview_sheet.html#L45)
- No live example
- **Consumers** [components/preview_sheet.html:45](../app/frontend/templates/components/preview_sheet.html#L45)
- **Verify** `e2e/test_catalog_journeys.py::test_exercise_bookmark_and_filtered_return`

### exercise-filters

Narrow Exercise results by equipment, muscles or activity

- Discover Exercises · current · [exercises/_filters.html:1](../app/frontend/templates/exercises/_filters.html#L1)
- **Inputs** Exercise filters and available options
- **Variants** Strength, Cardio or all types
- **States** Compatible, hidden or reset
- **Constraints** Never show on Library Exercises.
- **Alternatives** Catalog scopes change type directly.
- **Example** [components/discovery.html:54](../app/frontend/templates/components/discovery.html#L54)
- No live example
- **Consumers** [components/discovery.html:54](../app/frontend/templates/components/discovery.html#L54)
- **Verify** `e2e/test_catalog_journeys.py::test_switch_exercise_type_from_filtered_results`

### exercise-focus

Identify the main activity or muscles

- Library and Discover · current · [components/catalog_card.html:22](../app/frontend/templates/components/catalog_card.html#L22)
- **Inputs** Exercise
- **Variants** Cardio or strength
- **States** Known or unspecified
- **Constraints** Use primary muscles only.
- **Alternatives** Exercise facts describe equipment.
- **Example** [components/catalog_card.html:161](../app/frontend/templates/components/catalog_card.html#L161)
- No live example
- **Consumers** [components/catalog_card.html:161](../app/frontend/templates/components/catalog_card.html#L161), [components/library_cards.html:44](../app/frontend/templates/components/library_cards.html#L44)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### exercise-guidance

Describe a movement and how to perform it

- Planning editor · current · [components/editor_fields.html:175](../app/frontend/templates/components/editor_fields.html#L175)
- **Inputs** Retained form
- **Variants** Description, instructions and video URL
- **States** Empty or populated
- **Constraints** Keep each instruction on its own line.
- **Alternatives** Entry field asks for a single value.
- **Example** [components/exercise_editor.html:212](../app/frontend/templates/components/exercise_editor.html#L212)
- No live example
- **Consumers** [components/exercise_editor.html:212](../app/frontend/templates/components/exercise_editor.html#L212)
- **Verify** `e2e/test_ui_regressions.py::test_shared_field_spacing`

### exercise-header

Identify private creation and return without saving

- Private Exercise creation · current · [components/exercise_editor.html:1](../app/frontend/templates/components/exercise_editor.html#L1)
- **Inputs** Embedded flag and collection query
- **Variants** Library trail or Workout return
- **States** Private, cancel
- **Constraints** Keep the parent Workout open.
- **Alternatives** Breadcrumbs alone cannot dismiss the embedded editor.
- **Example** [exercises/new.html:6](../app/frontend/templates/exercises/new.html#L6)
- No live example
- **Consumers** [exercises/new.html:6](../app/frontend/templates/exercises/new.html#L6)
- **Verify** `e2e/test_exercise_editor.py::test_exercise_editor_propagates_shared_designs`

### exercise-identity

Preview the Exercise name, type, equipment and live anatomy

- Private Exercise creation · current · [components/exercise_editor.html:18](../app/frontend/templates/components/exercise_editor.html#L18)
- **Inputs** Retained form, type flags and muscle palette
- **Variants** Strength diagram or Cardio pulse
- **States** Unnamed, typed, timed and populated
- **Constraints** Keep the illustration separate from the editable muscle grid.
- **Alternatives** Exercise anatomy describes an already saved movement.
- **Example** [components/exercise_editor.html:193](../app/frontend/templates/components/exercise_editor.html#L193)
- No live example
- **Consumers** [components/exercise_editor.html:193](../app/frontend/templates/components/exercise_editor.html#L193)
- **Verify** `e2e/test_exercise_editor.py::test_exercise_editor_propagates_shared_designs`

### exercise-instructions

Read instructions and equipment during training

- sessions/_exercise.html · current · [sessions/_exercise.html:189](../app/frontend/templates/sessions/_exercise.html#L189)
- **Inputs** Card, prescription, target and Cardio data
- **Variants** Library or Discover link when accessible
- **States** Open, dismissed or missing instructions
- **Constraints** Preserve current training inputs and scroll the body independently.
- **Alternatives** Full Exercise page leaves the attempt.
- **Example** [sessions/_exercise.html:275](../app/frontend/templates/sessions/_exercise.html#L275)
- No live example
- **Consumers** [sessions/_exercise.html:275](../app/frontend/templates/sessions/_exercise.html#L275)
- **Verify** `e2e/test_exercise_alternatives.py::test_exercise_guide_and_picker`

### exercise-jump

Focus an Exercise without leaving training

- static/active-session.js · current · [static/active-session.js:949](../app/frontend/static/active-session.js#L949)
- **Inputs** Card and optional effort
- **Variants** Queue, upcoming or timer
- **States** Pending or selected
- **Constraints** Close order before focusing.
- **Alternatives** Workout links navigate to a different page.
- **Example** [static/active-session.js:980](../app/frontend/static/active-session.js#L980)
- No live example
- **Consumers** [static/active-session.js:724](../app/frontend/static/active-session.js#L724), [static/active-session.js:980](../app/frontend/static/active-session.js#L980), [static/active-session.js:1110](../app/frontend/static/active-session.js#L1110), [static/active-session.js:1119](../app/frontend/static/active-session.js#L1119)
- **Verify** `e2e/test_active_session_js.py::test_move_unfinished_by_keyboard`

### exercise-label

Distinguish same-named Exercises by author

- exercises/_source.html · current · [exercises/_source.html:1](../app/frontend/templates/exercises/_source.html#L1)
- **Inputs** Prescribed name and optional public author
- **Variants** Plain or attributed text
- **States** Private, Official or Community
- **Constraints** Use the name and credit from the displayed revision.
- **Alternatives** Exercise link also navigates.
- **Example** [components/private_exercises.html:58](../app/frontend/templates/components/private_exercises.html#L58)
- No live example
- **Consumers** [components/private_exercises.html:58](../app/frontend/templates/components/private_exercises.html#L58), [exercises/_source.html:50](../app/frontend/templates/exercises/_source.html#L50), [progress/_controls.html:73](../app/frontend/templates/progress/_controls.html#L73), [progress/_controls.html:113](../app/frontend/templates/progress/_controls.html#L113), [progress/_exercise.html:72](../app/frontend/templates/progress/_exercise.html#L72), [progress/_exercise.html:91](../app/frontend/templates/progress/_exercise.html#L91), [progress/_highlights.html:10](../app/frontend/templates/progress/_highlights.html#L10), [sessions/_exercise.html:57](../app/frontend/templates/sessions/_exercise.html#L57), [sessions/_results.html:92](../app/frontend/templates/sessions/_results.html#L92), [workouts/_positions.html:92](../app/frontend/templates/workouts/_positions.html#L92), [workouts/review.html:46](../app/frontend/templates/workouts/review.html#L46)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### exercise-link

Open the prescribed Exercise by identity

- exercises/_source.html · current · [exercises/_source.html:32](../app/frontend/templates/exercises/_source.html#L32)
- **Inputs** Exercise, attributed label, routine-name or live-name and launch flag
- **Variants** Workout preview or live Session
- **States** Private, shared or unavailable
- **Constraints** Archived public movements have no link.
- **Alternatives** Exercise label alone is for non-interactive text.
- **Example** [exercises/_source.html:50](../app/frontend/templates/exercises/_source.html#L50)
- No live example
- **Consumers** [exercises/_source.html:50](../app/frontend/templates/exercises/_source.html#L50), [workouts/_positions.html:101](../app/frontend/templates/workouts/_positions.html#L101)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### exercise-marker

Mark an Exercise record on a line chart

- Progress · current · [progress/_exercise.html:20](../app/frontend/templates/progress/_exercise.html#L20)
- **Inputs** Point and matching records
- **Variants** Gold star or dot
- **States** Baseline, tied or improved
- **Constraints** Only replace the dot for a record in this measure.
- **Alternatives** Workout points flag prescription changes.
- **Example** [progress/_exercise_points.html:23](../app/frontend/templates/progress/_exercise_points.html#L23)
- No live example
- **Consumers** [progress/_exercise_points.html:23](../app/frontend/templates/progress/_exercise_points.html#L23), [progress/_exercise_points.html:37](../app/frontend/templates/progress/_exercise_points.html#L37)
- **Verify** `e2e/test_progress_workout_journey.py::test_personal_records_agree_across_exercise_overview_and_finished_session`

### exercise-match

Render a selectable match with attribution and equipment

- static/workout-details.js · current · [static/workout-details.js:60](../app/frontend/static/workout-details.js#L60)
- **Inputs** Search response item and selection callback
- **Variants** Private, public, strength or cardio
- **States** Newly loaded or replaced
- **Constraints** Clone the registered search button and bind by identity.
- **Alternatives** Picker result handles staged selections.
- **Example** [static/workout-details.js:116](../app/frontend/static/workout-details.js#L116)
- No live example
- **Consumers** [static/workout-details.js:116](../app/frontend/static/workout-details.js#L116)
- **Verify** `e2e/test_workout_details.py::test_exercise_search_keyboard`

### exercise-measurements

Select additional supported Cardio measurements

- Private Exercise creation · current · [components/exercise_editor.html:65](../app/frontend/templates/components/exercise_editor.html#L65)
- **Inputs** Activity flags, options, selection and errors
- **Variants** Other activity or hidden
- **States** Checked, disabled or invalid
- **Constraints** Duration always applies. Disable optional measurements for other activities.
- **Alternatives** Exercise classification selects a single activity.
- **Example** [components/exercise_editor.html:209](../app/frontend/templates/components/exercise_editor.html#L209)
- No live example
- **Consumers** [components/exercise_editor.html:209](../app/frontend/templates/components/exercise_editor.html#L209)
- **Verify** `e2e/test_exercise_editor.py::test_exercise_editor_propagates_shared_designs`

### exercise-name

Name a Personal Exercise

- Private Exercise creation · current · [components/exercise_editor.html:44](../app/frontend/templates/components/exercise_editor.html#L44)
- **Inputs** Form and validation errors
- **Variants** Draft text field with separate label
- **States** Empty, prefilled, required and duplicate
- **Constraints** Use input-field draft density without the stacked gap.
- **Alternatives** Entry field uses an enclosing label with stacked spacing.
- **Example** [components/exercise_editor.html:205](../app/frontend/templates/components/exercise_editor.html#L205)
- No live example
- **Consumers** [components/exercise_editor.html:205](../app/frontend/templates/components/exercise_editor.html#L205)
- **Verify** `e2e/test_exercise_editor.py::test_exercise_editor_propagates_shared_designs`

### exercise-navigation

Recover the running effort and announce order changes

- sessions/_navigation.html · current · [sessions/_navigation.html:46](../app/frontend/templates/sessions/_navigation.html#L46)
- **Inputs** Current attempt
- **Variants** Timer link or live order feedback
- **States** Hidden, running, saved or failed
- **Constraints** Keep the live region during moves.
- **Alternatives** Order link opens the lineup.
- **Example** [sessions/active.html:22](../app/frontend/templates/sessions/active.html#L22)
- No live example
- **Consumers** [sessions/active.html:22](../app/frontend/templates/sessions/active.html#L22)
- **Verify** `e2e/test_active_session_js.py::test_move_unfinished_by_keyboard`

### exercise-pages

Page through Exercise results using native links

- Library and Discover · current · [exercises/_pagination.html:1](../app/frontend/templates/exercises/_pagination.html#L1)
- **Inputs** Filters, offset, limit, total and available directions
- **Variants** Prev and Next
- **States** First, intermediate or last page
- **Constraints** Preserve criteria and honor explicit offset or limit.
- **Alternatives** Collection paging enhances the default page.
- **Example** [exercises/list.html:20](../app/frontend/templates/exercises/list.html#L20)
- No live example
- **Consumers** [exercises/discover.html:14](../app/frontend/templates/exercises/discover.html#L14), [exercises/list.html:20](../app/frontend/templates/exercises/list.html#L20)
- **Verify** `e2e/test_application_journeys.py::test_exercise_filters_persist_across_catalog_pages`

### exercise-picker

Find Exercises by scope and supported measurements or start private creation

- Planning · choose() in static/workout-draft.js · current · [static/workout-draft.js:219](../app/frontend/static/workout-draft.js#L219)
- **Inputs** Optional position and choice index
- **Variants** Append, add alternative or replace
- **States** Loading, paged, failed, retried or committed
- **Constraints** Pass the query to private creation and preserve ID and revision.
- **Alternatives** Workout-picker selects a complete Workout.
- **Example** [static/workout-draft.js:287](../app/frontend/static/workout-draft.js#L287)
- No live example
- **Consumers** [static/workout-draft.js:287](../app/frontend/static/workout-draft.js#L287), [static/workout-draft.js:448](../app/frontend/static/workout-draft.js#L448), [static/workout-draft.js:458](../app/frontend/static/workout-draft.js#L458)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### exercise-points

Link a measured Exercise point to its recorded details

- Progress · current · [progress/_exercise_points.html:4](../app/frontend/templates/progress/_exercise_points.html#L4)
- **Inputs** Session date, metric and matching records
- **Variants** Individual effort or set tooltip
- **States** Gap, baseline or record
- **Constraints** Keep the aggregate separate from individual records.
- **Alternatives** Workout points show prescription changes.
- **Example** [progress/_series.html:20](../app/frontend/templates/progress/_series.html#L20)
- No live example
- **Consumers** [progress/_series.html:20](../app/frontend/templates/progress/_series.html#L20)
- **Verify** `e2e/test_cardio_exercise_progress.py::test_cardio_exercise_chart_selection_and_drilldown`

### exercise-publication

Manage a personal Exercise publication

- Community publication and review · current · [exercises/_publication.html:1](../app/frontend/templates/exercises/_publication.html#L1)
- **Inputs** Exercise identity, listing, origin and search suffix
- **Variants** New or returning author
- **States** Private, published or withdrawn
- **Constraints** Use the source identity for management.
- **Alternatives** Plan tiles link to separate publication forms.
- **Example** [exercises/_management.html:9](../app/frontend/templates/exercises/_management.html#L9)
- No live example
- **Consumers** [exercises/_management.html:9](../app/frontend/templates/exercises/_management.html#L9)
- **Verify** `e2e/test_published_cards.py::test_published_card_opens_listing_or_management`

### exercise-release

Inspect the exact Exercise revision before publishing

- Community publication and review · current · [exercises/_release.html:1](../app/frontend/templates/exercises/_release.html#L1)
- **Inputs** Reviewed release with author and movement
- **Variants** Cardio or Strength
- **States** New, update or republish
- **Constraints** Show only reviewed details.
- **Alternatives** Exercise factsheet links to existing releases.
- **Example** [components/publication.html:172](../app/frontend/templates/components/publication.html#L172)
- No live example
- **Consumers** [components/publication.html:172](../app/frontend/templates/components/publication.html#L172), [exercises/_publication.html:43](../app/frontend/templates/exercises/_publication.html#L43)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### exercise-releases

Review all Exercise publications with a plan

- Community publication and review · current · [components/publication.html:168](../app/frontend/templates/components/publication.html#L168)
- **Inputs** Reviewed releases
- **Variants** Program or Workout
- **States** Empty or populated
- **Constraints** Keep all alternatives visible.
- **Alternatives** Exercise release displays one change.
- **Example** [workouts/_publication.html:63](../app/frontend/templates/workouts/_publication.html#L63)
- No live example
- **Consumers** [programs/_publication.html:45](../app/frontend/templates/programs/_publication.html#L45), [workouts/_publication.html:63](../app/frontend/templates/workouts/_publication.html#L63)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### exercise-replacements

Replace a private or retired Exercise before sharing

- Community publication and review · current · [components/private_exercises.html:42](../app/frontend/templates/components/private_exercises.html#L42)
- **Inputs** Choices and optional Program ID
- **Variants** Standalone or nested
- **States** One or multiple choices
- **Constraints** Link to the exact option.
- **Alternatives** Consent offers publication instead.
- **Example** [components/private_exercises.html:69](../app/frontend/templates/components/private_exercises.html#L69)
- No live example
- **Consumers** [components/private_exercises.html:69](../app/frontend/templates/components/private_exercises.html#L69)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### exercise-role-guide

Explain primary, secondary and tertiary muscle roles

- Private Exercise creation · current · [components/exercise_editor.html:107](../app/frontend/templates/components/exercise_editor.html#L107)
- **Inputs** Fixed role descriptions
- **Variants** One row or stacked pairs
- **States** Visible for Strength
- **Constraints** Keep each label beside its meaning.
- **Alternatives** Anatomy shows selected muscles instead of definitions.
- **Example** [components/exercise_editor.html:175](../app/frontend/templates/components/exercise_editor.html#L175)
- No live example
- **Consumers** [components/exercise_editor.html:175](../app/frontend/templates/components/exercise_editor.html#L175)
- **Verify** `e2e/test_exercise_editor.py::test_exercise_editor_propagates_shared_designs`

### exercise-scroll

Reveal the start of the active Exercise

- static/active-session.js · current · [static/active-session.js:944](../app/frontend/static/active-session.js#L944)
- **Inputs** Logger and viewport
- **Variants** Mobile or desktop
- **States** Scrolled or reset
- **Constraints** Restore both scroll containers on a jump.
- **Alternatives** Exercise jump also moves focus.
- **Example** [static/active-session.js:855](../app/frontend/static/active-session.js#L855)
- No live example
- **Consumers** [static/active-session.js:855](../app/frontend/static/active-session.js#L855), [static/active-session.js:957](../app/frontend/static/active-session.js#L957), [static/active-session.js:1209](../app/frontend/static/active-session.js#L1209)
- **Verify** `e2e/test_active_session_js.py::test_move_unfinished_by_keyboard`

### exercise-search

Search for one Exercise by name or author

- workouts/_prescribe.html · current · [workouts/_prescribe.html:1](../app/frontend/templates/workouts/_prescribe.html#L1)
- **Inputs** Search field and templates for matches and feedback
- **Variants** Immediate single choice
- **States** Idle, pending, empty, failed or matched
- **Constraints** Insert names and equipment as text.
- **Alternatives** Picker search stages ordered draft choices.
- **Example** [workouts/_prescribe.html:116](../app/frontend/templates/workouts/_prescribe.html#L116)
- No live example
- **Consumers** [workouts/_prescribe.html:116](../app/frontend/templates/workouts/_prescribe.html#L116)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### exercise-summary

Summarize the selected Exercise

- Progress · current · [progress/_exercise.html:137](../app/frontend/templates/progress/_exercise.html#L137)
- **Inputs** Best values, sessions and scoped records
- **Variants** Bodyweight, loaded, hold or Cardio
- **States** Populated or hidden
- **Constraints** Only offer applicable metrics.
- **Alternatives** Plan totals accumulate multiple Exercises.
- **Example** [progress/_exercise.html:137](../app/frontend/templates/progress/_exercise.html#L137)
- No live example
- **Consumers** [progress/_exercise.html:137](../app/frontend/templates/progress/_exercise.html#L137)
- **Verify** `e2e/test_progress_workout_journey.py::test_repeated_hold_attempt_keeps_positions_sides_and_notes`

### exercise-switch

Open a change of Exercise

- sessions/_exercise.html · current · [sessions/_exercise.html:88](../app/frontend/templates/sessions/_exercise.html#L88)
- **Inputs** Card and occurrence ID
- **Variants** Current or alternative
- **States** Canceled or submitted
- **Constraints** Offer only while the server allows switching.
- **Alternatives** Pending choices have no previous ID.
- **Example** [sessions/_exercise.html:140](../app/frontend/templates/sessions/_exercise.html#L140)
- No live example
- **Consumers** [sessions/_exercise.html:140](../app/frontend/templates/sessions/_exercise.html#L140)
- **Verify** `e2e/test_exercise_alternatives.py::test_exercise_guide_and_picker`

### exercise-table

Read Exercise history in an accessible table

- Progress · current · [progress/_exercise.html:196](../app/frontend/templates/progress/_exercise.html#L196)
- **Inputs** Session dates, metrics, results and links
- **Variants** Cardio, holds or repetitions
- **States** Targeted row or full table
- **Constraints** Use stable IDs for keyboard and no-script access.
- **Alternatives** Attempt table lists Workouts.
- **Example** [progress/_exercise.html:196](../app/frontend/templates/progress/_exercise.html#L196)
- No live example
- **Consumers** [progress/_exercise.html:196](../app/frontend/templates/progress/_exercise.html#L196), [workouts/_prescribe.html:13](../app/frontend/templates/workouts/_prescribe.html#L13)
- **Verify** `e2e/test_cardio_exercise_progress.py::test_cardio_exercise_chart_selection_and_drilldown`

### exercise-thumbnail

Illustrate an Exercise in results and choices

- Planning · thumbnail() in static/workout-draft.js · current · [static/workout-draft.js:207](../app/frontend/static/workout-draft.js#L207)
- **Inputs** Exercise type and muscle role colors
- **Variants** Pulse icon or muscle map
- **States** New or restored choice
- **Constraints** Clone the artwork for each occurrence.
- **Alternatives** Anatomy cards show the full legend.
- **Example** [static/workout-draft.js:235](../app/frontend/static/workout-draft.js#L235)
- No live example
- **Consumers** [static/workout-draft.js:235](../app/frontend/static/workout-draft.js#L235), [static/workout-draft.js:396](../app/frontend/static/workout-draft.js#L396)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### exercise-trail

Return from an Exercise or its publication preview

- Library and Discover · current · [exercises/_navigation.html:5](../app/frontend/templates/exercises/_navigation.html#L5)
- **Inputs** Label, Exercise, origin, search and return parameters
- **Variants** Shared or private
- **States** Personal, archived, Saved or Published
- **Constraints** Strip editor-only parameters from the Library return.
- **Alternatives** Use collection heading for section pages.
- **Example** [exercises/publish.html:6](../app/frontend/templates/exercises/publish.html#L6)
- No live example
- **Consumers** [exercises/publish.html:6](../app/frontend/templates/exercises/publish.html#L6)
- **Verify** `e2e/test_catalog_journeys.py::test_exercise_bookmark_and_filtered_return`

### exercise-trend

Compare Exercise results and inspect individual attempts

- Progress · current · [progress/_exercise.html:165](../app/frontend/templates/progress/_exercise.html#L165)
- **Inputs** Selected measure and chart values
- **Variants** Strength or Cardio
- **States** Available or incomplete
- **Constraints** Explain faster pace and preserve the table fallback.
- **Alternatives** Workout trend compares prescriptions.
- **Example** [progress/_exercise.html:165](../app/frontend/templates/progress/_exercise.html#L165)
- No live example
- **Consumers** [progress/_exercise.html:165](../app/frontend/templates/progress/_exercise.html#L165), [progress/_exercise.html:203](../app/frontend/templates/progress/_exercise.html#L203)
- **Verify** `e2e/test_cardio_exercise_progress.py::test_cardio_exercise_chart_selection_and_drilldown`

### exercise-value

Read the chosen Exercise result

- Progress · current · [progress/_exercise.html:7](../app/frontend/templates/progress/_exercise.html#L7)
- **Inputs** Point, selected key and unit
- **Variants** Cardio or strength
- **States** Measured or unavailable
- **Constraints** Use the same value in history and attempt details.
- **Alternatives** Week result aggregates sessions.
- **Example** [progress/_exercise.html:170](../app/frontend/templates/progress/_exercise.html#L170)
- No live example
- **Consumers** [progress/_exercise.html:170](../app/frontend/templates/progress/_exercise.html#L170), [progress/_exercise.html:227](../app/frontend/templates/progress/_exercise.html#L227), [progress/_history.html:27](../app/frontend/templates/progress/_history.html#L27)
- **Verify** `e2e/test_cardio_exercise_progress.py::test_cardio_exercise_chart_selection_and_drilldown`

### exercises-response

Compose the Exercises results fragment

- Progress · current · [progress/_exercise.html:46](../app/frontend/templates/progress/_exercise.html#L46)
- **Inputs** Server-selected filters and Exercise history and matches
- **Variants** Direct address or HTMX replacement
- **States** Empty or populated
- **Constraints** Keep a single progress-view target and use progress-filters when choices exist.
- **Alternatives** Progress header stays outside replacement content.
- **Example** [progress/exercises.html:7](../app/frontend/templates/progress/exercises.html#L7)
- No live example
- **Consumers** [progress/exercises.html:7](../app/frontend/templates/progress/exercises.html#L7)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

### feedback

Announce validation errors, retry, saving or success feedback

- Shared controls · current · [components/forms.html:27](../app/frontend/templates/components/forms.html#L27)
- **Inputs** Unique id (none for saving or compact-status), message, kind
- **Variants** Use compact-status for a neutral, locally scoped timer or effort message. Error alert, retry for a hidden embedded save failure, plain-error for inherited field text, warning for a highlighted conflict, status for polite updates, saving for a screen reader announcement during submission or receipt for a separate acknowledgement
- **States** Error, retry, saving and success
- **Constraints** Keep the live region mounted for asynchronous messages.
- **Alternatives** Native constraints for immediate invalid input
- **Example** [components/forms.html:84](../app/frontend/templates/components/forms.html#L84)
- [Local gallery](http://127.0.0.1:8023/#feedback) · [Scenario](gallery/feedback.html) · Error, Retry, Saving, Success
- **Consumers** [_account.html:104](../app/frontend/templates/_account.html#L104), [_hold_preferences.html:12](../app/frontend/templates/_hold_preferences.html#L12), [_weight_step.html:12](../app/frontend/templates/_weight_step.html#L12), [components/choice_sheet.html:75](../app/frontend/templates/components/choice_sheet.html#L75), [components/draft_actions.html:68](../app/frontend/templates/components/draft_actions.html#L68), [components/draft_actions.html:88](../app/frontend/templates/components/draft_actions.html#L88), [components/editor_fields.html:35](../app/frontend/templates/components/editor_fields.html#L35), [components/editor_fields.html:97](../app/frontend/templates/components/editor_fields.html#L97), [components/editor_fields.html:120](../app/frontend/templates/components/editor_fields.html#L120), [components/editor_fields.html:148](../app/frontend/templates/components/editor_fields.html#L148), [components/editor_fields.html:170](../app/frontend/templates/components/editor_fields.html#L170), [components/exercise_editor.html:61](../app/frontend/templates/components/exercise_editor.html#L61), [components/exercise_editor.html:82](../app/frontend/templates/components/exercise_editor.html#L82), [components/exercise_editor.html:101](../app/frontend/templates/components/exercise_editor.html#L101), [components/exercise_editor.html:133](../app/frontend/templates/components/exercise_editor.html#L133), [components/exercise_editor.html:196](../app/frontend/templates/components/exercise_editor.html#L196), [components/exercise_editor.html:207](../app/frontend/templates/components/exercise_editor.html#L207), [components/forms.html:84](../app/frontend/templates/components/forms.html#L84), [components/forms.html:136](../app/frontend/templates/components/forms.html#L136), [components/publication.html:25](../app/frontend/templates/components/publication.html#L25), [components/publication.html:159](../app/frontend/templates/components/publication.html#L159), [components/schedule.html:7](../app/frontend/templates/components/schedule.html#L7), [components/schedule.html:52](../app/frontend/templates/components/schedule.html#L52), [exercises/_management.html:18](../app/frontend/templates/exercises/_management.html#L18), [exercises/_management.html:47](../app/frontend/templates/exercises/_management.html#L47), [exercises/_management.html:63](../app/frontend/templates/exercises/_management.html#L63), [exercises/_management.html:90](../app/frontend/templates/exercises/_management.html#L90), [home/_reminders.html:30](../app/frontend/templates/home/_reminders.html#L30), [home/_reminders.html:89](../app/frontend/templates/home/_reminders.html#L89), [home/_reminders.html:108](../app/frontend/templates/home/_reminders.html#L108), [home/_schedule.html:69](../app/frontend/templates/home/_schedule.html#L69), [home/_workout_row.html:81](../app/frontend/templates/home/_workout_row.html#L81), [programs/_comparison.html:8](../app/frontend/templates/programs/_comparison.html#L8), [programs/_comparison.html:28](../app/frontend/templates/programs/_comparison.html#L28), [programs/_publication.html:64](../app/frontend/templates/programs/_publication.html#L64), [programs/_publication.html:83](../app/frontend/templates/programs/_publication.html#L83), [programs/_publication.html:104](../app/frontend/templates/programs/_publication.html#L104), [progress/_controls_script.html:2](../app/frontend/templates/progress/_controls_script.html#L2), [progress/_controls_script.html:9](../app/frontend/templates/progress/_controls_script.html#L9), [progress/_filters.html:80](../app/frontend/templates/progress/_filters.html#L80), [sessions/_cardio.html:132](../app/frontend/templates/sessions/_cardio.html#L132), [sessions/_cardio.html:241](../app/frontend/templates/sessions/_cardio.html#L241), [sessions/_cardio.html:263](../app/frontend/templates/sessions/_cardio.html#L263), [sessions/_options.html:93](../app/frontend/templates/sessions/_options.html#L93), [sessions/_visit.html:28](../app/frontend/templates/sessions/_visit.html#L28), [sessions/_visit.html:34](../app/frontend/templates/sessions/_visit.html#L34), [sessions/active.html:89](../app/frontend/templates/sessions/active.html#L89), [workouts/_details.html:48](../app/frontend/templates/workouts/_details.html#L48), [workouts/_details.html:86](../app/frontend/templates/workouts/_details.html#L86), [workouts/_details.html:158](../app/frontend/templates/workouts/_details.html#L158), [workouts/_positions.html:228](../app/frontend/templates/workouts/_positions.html#L228), [workouts/_positions.html:285](../app/frontend/templates/workouts/_positions.html#L285), [workouts/_prescribe.html:21](../app/frontend/templates/workouts/_prescribe.html#L21), [workouts/_prescribe.html:118](../app/frontend/templates/workouts/_prescribe.html#L118), [workouts/_prescribe.html:169](../app/frontend/templates/workouts/_prescribe.html#L169), [workouts/_reminder.html:178](../app/frontend/templates/workouts/_reminder.html#L178), [workouts/_settings.html:86](../app/frontend/templates/workouts/_settings.html#L86), [workouts/next_targets.html:133](../app/frontend/templates/workouts/next_targets.html#L133), [workouts/next_targets.html:229](../app/frontend/templates/workouts/next_targets.html#L229), [workouts/next_targets.html:249](../app/frontend/templates/workouts/next_targets.html#L249), [workouts/review.html:97](../app/frontend/templates/workouts/review.html#L97)
- **Verify** `e2e/test_ui_gallery.py::test_gallery_form_actions`

### field-label

Stack a compact label and control

- Shared controls · current · [base.css:282](../app/frontend/base.css#L282)
- **Inputs** Native label with a nested field
- **Variants** Compact grid for filters. Use data-scope for flexible Program, Workout and Run choices.
- **States** Visible label
- **Constraints** Keep the nested control labelable.
- **Alternatives** entry-field includes a full-size label.
- **Example** [progress/_filters.html:35](../app/frontend/templates/progress/_filters.html#L35)
- [Local gallery](http://127.0.0.1:8023/#field-label) · [Scenario](gallery/field-label.html) · Filter
- **Consumers** [progress/_controls.html:141](../app/frontend/templates/progress/_controls.html#L141), [progress/_controls.html:159](../app/frontend/templates/progress/_controls.html#L159), [progress/_filters.html:35](../app/frontend/templates/progress/_filters.html#L35), [progress/_filters.html:53](../app/frontend/templates/progress/_filters.html#L53), [progress/_filters.html:87](../app/frontend/templates/progress/_filters.html#L87), [progress/_filters.html:106](../app/frontend/templates/progress/_filters.html#L106), [progress/_filters.html:146](../app/frontend/templates/progress/_filters.html#L146), [progress/_filters.html:177](../app/frontend/templates/progress/_filters.html#L177), [progress/_filters.html:200](../app/frontend/templates/progress/_filters.html#L200)
- **Verify** `e2e/test_ui_gallery.py::test_gallery_form_actions`

### filter-behavior

Preview live counts, apply or dismiss Discover filters

- Discover · current · [static/discovery.js:40](../app/frontend/static/discovery.js#L40)
- **Inputs** Search form, dialog, dependent criteria and scope
- **Variants** Source or Exercise type
- **States** Draft, loading, count unavailable, applied or canceled
- **Constraints** Abort outdated counts. Restore the original selection on dismissal.
- **Alternatives** Library search has no draft filters.
- **Example** [static/discovery.js:141](../app/frontend/static/discovery.js#L141)
- No live example
- **Consumers** [static/discovery.js:141](../app/frontend/static/discovery.js#L141)
- **Verify** `e2e/test_catalog_journeys.py::test_catalog_draft_count_and_empty_reset`

### filter-chips

Show selected criteria and remove one without losing others

- Discover · current · [static/discovery.js:1](../app/frontend/static/discovery.js#L1)
- **Inputs** Form, scope, search and URL builder
- **Variants** Search, selection or checkbox
- **States** Active, removed or clear all
- **Constraints** Skip hidden fields and the separately visible scope.
- **Alternatives** Scope buttons switch type or source.
- **Example** [static/discovery.js:139](../app/frontend/static/discovery.js#L139)
- No live example
- **Consumers** [static/discovery.js:139](../app/frontend/static/discovery.js#L139)
- **Verify** `e2e/test_catalog_journeys.py::test_program_filters_keep_multiple_goals_and_equipment`

### filter-updates

Apply selection changes and recover from failed requests

- Progress · current · [static/progress.js:120](../app/frontend/static/progress.js#L120)
- **Inputs** Current filter form and period switch
- **Variants** HTMX or native GET
- **States** Ready, pending, failed or retried
- **Constraints** Restore the applied values on failure.
- **Alternatives** History behavior restores local Sessions searches.
- **Example** [static/progress.js:82](../app/frontend/static/progress.js#L82)
- No live example
- **Consumers** [static/progress.js:82](../app/frontend/static/progress.js#L82)
- **Verify** `e2e/test_progress_visuals.py::test_retry_chart_measure_after_failed_response`

### finish-done

Return to Dashboard after Finish

- sessions/_report.html · current · [sessions/_report.html:243](../app/frontend/templates/sessions/_report.html#L243)
- **Inputs** Dashboard destination
- **Variants** Centered primary action
- **States** Just finished
- **Constraints** Link without writing again.
- **Alternatives** Finish navigation offers a second destination.
- **Example** [sessions/detail.html:22](../app/frontend/templates/sessions/detail.html#L22)
- No live example
- **Consumers** [sessions/detail.html:22](../app/frontend/templates/sessions/detail.html#L22)
- **Verify** `e2e/test_application_journeys.py::test_session_history_links_summaries_deletion_and_empty_state`

### finish-launcher

Open review from the sticky training header

- sessions/_navigation.html · current · [sessions/_navigation.html:116](../app/frontend/templates/sessions/_navigation.html#L116)
- **Inputs** Active attempt
- **Variants** Header action
- **States** Disabled, waiting on saves or ready
- **Constraints** Open review before submitting the Finish form.
- **Alternatives** Minimize keeps the attempt open without a review.
- **Example** [sessions/active.html:12](../app/frontend/templates/sessions/active.html#L12)
- No live example
- **Consumers** [sessions/active.html:12](../app/frontend/templates/sessions/active.html#L12)
- **Verify** `e2e/test_active_session_js.py::test_review_unfinished_exercises_before_finishing`

### finish-navigation

Leave the completion report

- sessions/_report.html · current · [sessions/_report.html:1](../app/frontend/templates/sessions/_report.html#L1)
- **Inputs** Dashboard and Sessions destinations
- **Variants** Dashboard and All sessions
- **States** Just finished
- **Constraints** Keep the Dashboard destination separate from history.
- **Alternatives** Collection heading serves reopened reports.
- **Example** [sessions/detail.html:13](../app/frontend/templates/sessions/detail.html#L13)
- No live example
- **Consumers** [sessions/detail.html:13](../app/frontend/templates/sessions/detail.html#L13)
- **Verify** `e2e/test_ui_regressions.py::test_ui_screenshots_finish`

### finish-review

Review saved results and unsaved changes before Finish

- sessions/_review.html · current · [sessions/_review.html:95](../app/frontend/templates/sessions/_review.html#L95)
- **Inputs** Workout name
- **Variants** Finish early, Finish workout or notes only
- **States** Unfinished, warning or ready
- **Constraints** Show skipped Exercises and paused timer warnings before confirmation.
- **Alternatives** Timer decision asks about a running Cardio effort.
- **Example** [sessions/active.html:103](../app/frontend/templates/sessions/active.html#L103)
- No live example
- **Consumers** [sessions/active.html:103](../app/frontend/templates/sessions/active.html#L103)
- **Verify** `e2e/test_active_session_js.py::test_review_unfinished_exercises_before_finishing`

### finish-status

Announce a blocked Finish in training

- sessions/_review.html · current · [sessions/_review.html:119](../app/frontend/templates/sessions/_review.html#L119)
- **Inputs** Live recovery message
- **Variants** Polite status
- **States** Empty, waiting or failed
- **Constraints** Keep the message available outside the dialog.
- **Alternatives** Timer decision has its own status inside the modal.
- **Example** [sessions/active.html:15](../app/frontend/templates/sessions/active.html#L15)
- No live example
- **Consumers** [sessions/active.html:15](../app/frontend/templates/sessions/active.html#L15)
- **Verify** `e2e/test_exercise_alternatives.py::test_finish_refresh_after_another_tab_times_a_different_option`

### focus-follow

Follow the next Exercise on completion

- static/active-session.js · current · [static/active-session.js:1193](../app/frontend/static/active-session.js#L1193)
- **Inputs** Current selection and focus
- **Variants** Reorder or save
- **States** Moved or retained
- **Constraints** Leave focus alone when the user has moved on.
- **Alternatives** Exercise jump follows an explicit action.
- **Example** [static/active-session.js:1220](../app/frontend/static/active-session.js#L1220)
- No live example
- **Consumers** [static/active-session.js:1220](../app/frontend/static/active-session.js#L1220)
- **Verify** `e2e/test_workout_order.py::test_late_log_preserves_focus`

### focused-sessions

Inspect the contributing sessions for a period

- Progress · current · [progress/_focused.html:17](../app/frontend/templates/progress/_focused.html#L17)
- **Inputs** Selection, range, totals and session rows
- **Variants** Calendar day, chart period or Program week
- **States** Empty, one finish or multiple finishes
- **Constraints** Keep local dates and the selected finish when returning.
- **Alternatives** History sheet lists the whole range.
- **Example** [progress/_overview.html:84](../app/frontend/templates/progress/_overview.html#L84)
- No live example
- **Consumers** [progress/_overview.html:84](../app/frontend/templates/progress/_overview.html#L84), [progress/_programs.html:124](../app/frontend/templates/progress/_programs.html#L124)
- **Verify** `e2e/test_progress_visuals.py::test_calendar_returns_to_chosen_finish`

### follow-actions

Open or follow a Program from its preview

- Library and Discover · current · [programs/_follow_actions.html:2](../app/frontend/templates/programs/_follow_actions.html#L2)
- **Inputs** Ownership, existing copy and retirement
- **Variants** Open original, open copy, follow or start fresh
- **States** Following, author, archived or retired
- **Constraints** Keep Run decisions in Program details.
- **Alternatives** Archived-copies restores existing copies.
- **Example** [components/preview_sheet.html:56](../app/frontend/templates/components/preview_sheet.html#L56)
- No live example
- **Consumers** [components/preview_sheet.html:56](../app/frontend/templates/components/preview_sheet.html#L56)
- **Verify** `e2e/test_catalog_journeys.py::test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop`

### follow-personal

Resume following a personal Program

- programs/_details.html · current · [programs/_details.html:1](../app/frontend/templates/programs/_details.html#L1)
- **Inputs** Program ID and history flag
- **Variants** Cover or Run history
- **States** Stopped or saving
- **Constraints** Only for an unarchived original.
- **Alternatives** Follow-actions copies a publication.
- **Example** [programs/_runs.html:61](../app/frontend/templates/programs/_runs.html#L61)
- No live example
- **Consumers** [programs/_details.html:76](../app/frontend/templates/programs/_details.html#L76), [programs/_runs.html:61](../app/frontend/templates/programs/_runs.html#L61), [workouts/_details.html:56](../app/frontend/templates/workouts/_details.html#L56)
- **Verify** `e2e/test_run_journey.py::test_past_programs`

### followed-programs

Prioritize Followed Programs for training

- home/_training.html · current · [home/_training.html:9](../app/frontend/templates/home/_training.html#L9)
- **Inputs** Ordered plans, active attempts, visit and destination
- **Variants** Dashboard stack or Current grid
- **States** Empty, scheduled or next in rotation
- **Constraints** Feature at most one eligible Workout when no session or visit takes priority.
- **Alternatives** Collection tiles browse the whole Library.
- **Example** [home/_suggestions.html:3](../app/frontend/templates/home/_suggestions.html#L3)
- No live example
- **Consumers** [home/_suggestions.html:3](../app/frontend/templates/home/_suggestions.html#L3)
- **Verify** `e2e/test_training_propagation.py::test_training_propagation`

### frequency-table

Read training frequency without a chart

- Progress · current · [progress/_overview.html:41](../app/frontend/templates/progress/_overview.html#L41)
- **Inputs** Nonempty buckets, unit and session links
- **Variants** Day, week or month
- **States** Targeted or hidden
- **Constraints** Preserve the table fragment on session links.
- **Alternatives** Week table shows Program totals.
- **Example** [progress/_overview.html:26](../app/frontend/templates/progress/_overview.html#L26)
- No live example
- **Consumers** [progress/_overview.html:26](../app/frontend/templates/progress/_overview.html#L26), [progress/_overview.html:41](../app/frontend/templates/progress/_overview.html#L41), [progress/_overview.html:69](../app/frontend/templates/progress/_overview.html#L69)
- **Verify** `e2e/test_progress_workout_journey.py::test_progress_chart_and_table_keep_the_return_path`

### frequency-trend

Compare training frequency across periods

- Progress · current · [progress/_overview.html:17](../app/frontend/templates/progress/_overview.html#L17)
- **Inputs** Grouping, measure and qualifying totals
- **Variants** Daily, weekly or monthly
- **States** Populated or empty
- **Constraints** Keep grouping and table actions together.
- **Alternatives** Program trend uses local weeks.
- **Example** [progress/_overview.html:17](../app/frontend/templates/progress/_overview.html#L17)
- No live example
- **Consumers** [progress/_overview.html:17](../app/frontend/templates/progress/_overview.html#L17), [progress/_overview.html:21](../app/frontend/templates/progress/_overview.html#L21)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### goal-ring

Compare Qualifying Sessions with the weekly target

- home/_week.html · current · [home/_week.html:1](../app/frontend/templates/home/_week.html#L1)
- **Inputs** Current total and saved target
- **Variants** Full size or compact SVG
- **States** Below, at or over goal
- **Constraints** Cap the stroke at 100 percent and retain the full count.
- **Alternatives** Weekly-goal edits the saved value.
- **Example** [home/_week.html:70](../app/frontend/templates/home/_week.html#L70)
- No live example
- **Consumers** [home/_week.html:70](../app/frontend/templates/home/_week.html#L70)
- **Verify** `e2e/test_weekly_goal.py::test_weekly_goal_and_day_links`

### guide-bookmark

Save a guided Exercise and sync matching positions

- static/exercise-guide.js · current · [static/exercise-guide.js:20](../app/frontend/static/exercise-guide.js#L20)
- **Inputs** Bookmark button and Exercise URL
- **Variants** Save or remove
- **States** Pending, saved, unavailable or retry
- **Constraints** Keep keyboard focus during the request.
- **Alternatives** Preview sync uses server-rendered forms.
- **Example** [static/exercise-guide.js:15](../app/frontend/static/exercise-guide.js#L15)
- No live example
- **Consumers** [static/exercise-guide.js:15](../app/frontend/static/exercise-guide.js#L15)
- **Verify** `e2e/test_exercise_alternatives.py::test_exercise_guide_and_picker`

### guide-launch

Open guides on replacement cards

- static/exercise-guide.js · current · [static/exercise-guide.js:1](../app/frontend/static/exercise-guide.js#L1)
- **Inputs** Exercise list
- **Variants** Instructions or Switch
- **States** Open or dismissed
- **Constraints** Reset the body scroll after opening.
- **Alternatives** Preview navigation manages history.
- **Example** [static/exercise-guide.js:18](../app/frontend/static/exercise-guide.js#L18)
- No live example
- **Consumers** [static/exercise-guide.js:18](../app/frontend/static/exercise-guide.js#L18)
- **Verify** `e2e/test_exercise_alternatives.py::test_exercise_guide_and_picker`

### guide-source

Identify and save a guided Exercise

- sessions/_exercise.html · current · [sessions/_exercise.html:159](../app/frontend/templates/sessions/_exercise.html#L159)
- **Inputs** Exercise, guide and availability
- **Variants** Official, Community or private
- **States** Saved, unsaved or unavailable
- **Constraints** Only offer bookmarks for available shared work by others.
- **Alternatives** Preview bookmark submits a separate form.
- **Example** [sessions/_exercise.html:211](../app/frontend/templates/sessions/_exercise.html#L211)
- No live example
- **Consumers** [sessions/_exercise.html:211](../app/frontend/templates/sessions/_exercise.html#L211)
- **Verify** `e2e/test_exercise_alternatives.py::test_exercise_guide_and_picker`

### history-behavior

Restore history search, paging and focus

- static/history.js · current · [static/history.js:1](../app/frontend/static/history.js#L1)
- **Inputs** Current account and saved browser state
- **Variants** Filtered or complete
- **States** Reset, no matches, more or restored
- **Constraints** Match saved state to the current account.
- **Alternatives** Collection paging uses catalog result data.
- **Example** [static/history.js:94](../app/frontend/static/history.js#L94)
- No live example
- **Consumers** [static/history.js:94](../app/frontend/static/history.js#L94)
- **Verify** `e2e/test_application_journeys.py::test_session_history_shows_more_with_program_search`

### history-dialog

Choose a Finished Session in a filtered sheet

- Progress · current · [progress/_history.html:67](../app/frontend/templates/progress/_history.html#L67)
- **Inputs** Compact session rows
- **Variants** Program, Workout or Exercise
- **States** Open, dismissed or restored
- **Constraints** Return focus to the selected report link.
- **Alternatives** Record dialog lists personal records.
- **Example** [progress/_history.html:67](../app/frontend/templates/progress/_history.html#L67)
- No live example
- **Consumers** [progress/_history.html:67](../app/frontend/templates/progress/_history.html#L67)
- **Verify** `e2e/test_progress_visuals.py::test_progress_session_history_dialog`

### history-empty

Recover from empty history

- sessions/_history.html · current · [sessions/_history.html:31](../app/frontend/templates/sessions/_history.html#L31)
- **Inputs** Whether attempts exist
- **Variants** Clear filters or Go to Library
- **States** No matches or first visit
- **Constraints** Clear restores search focus. Library opens Current.
- **Alternatives** Library empty links reset server queries or create items.
- **Example** [sessions/list.html:9](../app/frontend/templates/sessions/list.html#L9)
- No live example
- **Consumers** [sessions/list.html:9](../app/frontend/templates/sessions/list.html#L9), [sessions/list.html:12](../app/frontend/templates/sessions/list.html#L12)
- **Verify** `e2e/test_application_journeys.py::test_session_history_links_summaries_deletion_and_empty_state`

### history-entry

Open a recent attempt or week

- Progress · current · [progress/_history.html:9](../app/frontend/templates/progress/_history.html#L9)
- **Inputs** Point, tab and metric
- **Variants** Week, Workout or Exercise
- **States** Recorded, changed or incomplete
- **Constraints** Use the same destination as the chart.
- **Alternatives** History link opens a report directly.
- **Example** [progress/_history.html:77](../app/frontend/templates/progress/_history.html#L77)
- No live example
- **Consumers** [progress/_history.html:77](../app/frontend/templates/progress/_history.html#L77), [progress/_history.html:83](../app/frontend/templates/progress/_history.html#L83)
- **Verify** `e2e/test_progress_workout_journey.py::test_progress_steps_through_filtered_attempts`

### history-filters

Search local history and filter attempts

- sessions/_history.html · current · [sessions/_history.html:1](../app/frontend/templates/sessions/_history.html#L1)
- **Inputs** Resume availability and account ID
- **Variants** All, Programs, Independent, Cardio, Records and optional Active or Finished
- **States** One pressed filter with an optional query
- **Constraints** Keep the query local to the account history entry.
- **Alternatives** Collection search submits a GET. These filters apply immediately to rendered attempts.
- **Example** [sessions/list.html:7](../app/frontend/templates/sessions/list.html#L7)
- No live example
- **Consumers** [sessions/list.html:7](../app/frontend/templates/sessions/list.html#L7)
- **Verify** `e2e/test_application_journeys.py::test_filter_session_history_and_return`

### history-link

Open a Workout Session from history or a completed day

- sessions/_row.html · current · [sessions/_row.html:9](../app/frontend/templates/sessions/_row.html#L9)
- **Inputs** Session, compact, focused and optional local finish time
- **Variants** Searchable history, recent, day with local time, compact period sheet with inset focus and focused period with date description
- **States** Active or finished
- **Constraints** Keep each destination tied to one attempt. Bound cover numbers to 0–5. Use the same row for the selected chart point.
- **Alternatives** Training-day supplies the date and scheduled placements. Progress history entries instead select a period or individual result.
- **Example** [home/_week.html:41](../app/frontend/templates/home/_week.html#L41)
- No live example
- **Consumers** [home/_recent.html:11](../app/frontend/templates/home/_recent.html#L11), [home/_week.html:41](../app/frontend/templates/home/_week.html#L41), [progress/_focused.html:67](../app/frontend/templates/progress/_focused.html#L67), [progress/_history.html:73](../app/frontend/templates/progress/_history.html#L73), [sessions/_history.html:66](../app/frontend/templates/sessions/_history.html#L66)
- **Verify** `e2e/test_session_history.py::test_session_row_propagation`

### history-month

Group attempts under their local month

- sessions/_history.html · current · [sessions/_history.html:56](../app/frontend/templates/sessions/_history.html#L56)
- **Inputs** Month label, rows and local date
- **Variants** Singular or plural
- **States** Visible, partially revealed or hidden
- **Constraints** Count matches beyond the visible page.
- **Alternatives** History link shows one attempt.
- **Example** [sessions/_history.html:76](../app/frontend/templates/sessions/_history.html#L76)
- No live example
- **Consumers** [sessions/_history.html:76](../app/frontend/templates/sessions/_history.html#L76)
- **Verify** `e2e/test_application_journeys.py::test_session_history_shows_more_with_program_search`

### history-photo

Recognize an attempt by its Workout cover

- sessions/_history.html · current · [sessions/_history.html:87](../app/frontend/templates/sessions/_history.html#L87)
- **Inputs** Cover number
- **Variants** Phone or wide crop
- **States** Numbered or default
- **Constraints** Bound the number to 0–5.
- **Alternatives** Catalog covers label plans, not attempts.
- **Example** [sessions/_row.html:32](../app/frontend/templates/sessions/_row.html#L32)
- No live example
- **Consumers** [sessions/_row.html:32](../app/frontend/templates/sessions/_row.html#L32)
- **Verify** `e2e/test_session_history.py::test_session_row_propagation`

### history-results

Reveal more matching attempts

- sessions/_history.html · current · [sessions/_history.html:72](../app/frontend/templates/sessions/_history.html#L72)
- **Inputs** Month groups and local date
- **Variants** Sixteen more with remaining count
- **States** Pending enhancement, visible or exhausted
- **Constraints** Leave all rows available without scripts.
- **Alternatives** Collection paging fetches or restores catalog cards.
- **Example** [sessions/list.html:10](../app/frontend/templates/sessions/list.html#L10)
- No live example
- **Consumers** [sessions/list.html:10](../app/frontend/templates/sessions/list.html#L10)
- **Verify** `e2e/test_application_journeys.py::test_session_history_shows_more_with_program_search`

### history-star

Highlight record counts and changes to a prescription

- sessions.css · current · [sessions.css:273](../app/frontend/sessions.css#L273)
- **Inputs** Decorative star with record count
- **Variants** Star and accessible count or a comparison label
- **States** Record present
- **Constraints** Keep accessible record wording next to the symbol.
- **Alternatives** Reminder-start uses a play icon.
- **Example** [sessions/_row.html:37](../app/frontend/templates/sessions/_row.html#L37)
- No live example
- **Consumers** [sessions/_report.html:215](../app/frontend/templates/sessions/_report.html#L215), [sessions/_row.html:37](../app/frontend/templates/sessions/_row.html#L37)
- **Verify** `e2e/test_session_history.py::test_session_row_propagation`

### history-status

Select one session filter

- sessions.css · current · [sessions.css:198](../app/frontend/sessions.css#L198)
- **Inputs** Pressed buttons
- **Variants** Wrapping row or compact controls
- **States** Selected or available
- **Constraints** Keep all choices visible before the first attempt.
- **Alternatives** Collection tabs navigate between routes.
- **Example** [sessions/_history.html:19](../app/frontend/templates/sessions/_history.html#L19)
- No live example
- **Consumers** [sessions/_history.html:19](../app/frontend/templates/sessions/_history.html#L19)
- **Verify** `e2e/test_application_journeys.py::test_filter_session_history_and_return`

### hold-clock

Show preparation and hold overtime

- static/cardio-timers.js · current · [static/cardio-timers.js:31](../app/frontend/static/cardio-timers.js#L31)
- **Inputs** Elapsed time, state and target
- **Variants** Countdown or positive overtime
- **States** Ready, preparing, paused, holding or stopped
- **Constraints** Exclude preparation from stopped time.
- **Alternatives** Cardio counts up.
- **Example** [static/cardio-timers.js:59](../app/frontend/static/cardio-timers.js#L59)
- No live example
- **Consumers** [static/cardio-timers.js:59](../app/frontend/static/cardio-timers.js#L59)
- **Verify** `e2e/test_hold_timer.py::test_mobile_hold_and_cardio`

### hold-cues

Save preparation and sound or vibration preferences

- static/active-session.js · current · [static/active-session.js:1321](../app/frontend/static/active-session.js#L1321)
- **Inputs** Hold preferences, target and rest events
- **Variants** Audio, haptic or visual only
- **States** Unsaved, enabled, unavailable or rejected
- **Constraints** Keep local preparation overrides.
- **Alternatives** Timer cue signals the boundary.
- **Example** [static/active-session.js:744](../app/frontend/static/active-session.js#L744)
- No live example
- **Consumers** [static/active-session.js:744](../app/frontend/static/active-session.js#L744)
- **Verify** `e2e/test_hold_timer.py::test_mobile_hold_and_cardio`

### hold-metrics

Show best holds and the winning side

- Progress · current · [progress/_exercise.html:10](../app/frontend/templates/progress/_exercise.html#L10)
- **Inputs** Point, keys, labels and units
- **Variants** Summary or attempt
- **States** Missing, timed or loaded
- **Constraints** Retain duration context and omit invented repetitions.
- **Alternatives** Metric card can change the measure.
- **Example** [progress/_exercise.html:154](../app/frontend/templates/progress/_exercise.html#L154)
- No live example
- **Consumers** [progress/_exercise.html:154](../app/frontend/templates/progress/_exercise.html#L154), [progress/_exercise.html:271](../app/frontend/templates/progress/_exercise.html#L271)
- **Verify** `e2e/test_progress_workout_journey.py::test_repeated_hold_attempt_keeps_positions_sides_and_notes`

### hold-preferences

Save hold countdown and cues

- _hold_preferences.html · current · [_hold_preferences.html:1](../app/frontend/templates/_hold_preferences.html#L1)
- **Inputs** User, validation feedback
- **Variants** Settings or training options
- **States** Saved, edited, saving, invalid
- **Constraints** Keep the live status for in-session saves.
- **Alternatives** account-sheet saves all preferences together.
- **Example** [_hold_preferences.html:20](../app/frontend/templates/_hold_preferences.html#L20)
- No live example
- **Consumers** [_hold_preferences.html:20](../app/frontend/templates/_hold_preferences.html#L20)
- **Verify** `tests/test_hold_preferences.py::test_private_hold_preferences`

### hold-review

Review resistance after qualifying holds

- Progress · current · [progress/_exercise.html:101](../app/frontend/templates/progress/_exercise.html#L101)
- **Inputs** Server eligibility and editable Workouts
- **Variants** Keep load or review a Workout
- **States** Eligible, dismissed or expanded
- **Constraints** Keep the prescription until explicit confirmation.
- **Alternatives** Next targets edits a particular Workout.
- **Example** [progress/_exercise.html:101](../app/frontend/templates/progress/_exercise.html#L101)
- No live example
- **Consumers** [progress/_exercise.html:101](../app/frontend/templates/progress/_exercise.html#L101)
- **Verify** `e2e/test_hold_progress.py::test_confirm_resistance_after_three_holds`

### icon

Add a decorative action or navigation icon

- Shared foundation · current · [components/icon.html:61](../app/frontend/templates/components/icon.html#L61)
- **Inputs** Choose a [path](../app/frontend/templates/components/icon.html#L1-L60) and a pixel size. Supported names include bars, Dashboard, Library, Progress, Sessions, Discover, clock, cal, lift, sets, arrow, up, moveUp, moveDown, next, check, close, plus, pulse, sun, book, pen, down, search, filter, save, back, list, medal, play, pause, stop, repeat, swap, more, target, flame, trophy, bell, minus, fast, timer, note, gear, trash, star, chain, moon, table, checkCircle, eye, logout, calendarRange, program, workout, exercise
- **Variants** Default 19px. Compact 13, 14, 15, 16, 17, 18. Navigation and actions 20, 21, 22, 23. Illustrations 26, 28, 32, 36, 45, 54.
- **States** Inherits currentColor, aligned inline by [.ui-icon](../app/frontend/base.css#L925), aria-hidden
- **Constraints** Keep a visible label or accessible name on the control. Use glyph in [navigation](../app/frontend/templates/components/ui.html#L10) for the same macro.
- **Alternatives** Use anatomy for data-driven muscle diagrams.
- **Example** [_account.html:14](../app/frontend/templates/_account.html#L14)
- No live example
- **Consumers** [_account.html:14](../app/frontend/templates/_account.html#L14), [_account.html:29](../app/frontend/templates/_account.html#L29), [_account.html:33](../app/frontend/templates/_account.html#L33), [_account.html:36](../app/frontend/templates/_account.html#L36), [_account.html:46](../app/frontend/templates/_account.html#L46), [_account.html:52](../app/frontend/templates/_account.html#L52), [_account.html:72](../app/frontend/templates/_account.html#L72), [_account.html:74](../app/frontend/templates/_account.html#L74), [_account.html:75](../app/frontend/templates/_account.html#L75), [components/bookmark.html:21](../app/frontend/templates/components/bookmark.html#L21), [components/catalog_card.html:13](../app/frontend/templates/components/catalog_card.html#L13), [components/catalog_card.html:109](../app/frontend/templates/components/catalog_card.html#L109), [components/catalog_card.html:114](../app/frontend/templates/components/catalog_card.html#L114), [components/catalog_card.html:131](../app/frontend/templates/components/catalog_card.html#L131), [components/catalog_filters.html:42](../app/frontend/templates/components/catalog_filters.html#L42), [components/choice_sheet.html:13](../app/frontend/templates/components/choice_sheet.html#L13), [components/choice_sheet.html:92](../app/frontend/templates/components/choice_sheet.html#L92), [components/choice_sheet.html:99](../app/frontend/templates/components/choice_sheet.html#L99), [components/collections.html:55](../app/frontend/templates/components/collections.html#L55), [components/collections.html:62](../app/frontend/templates/components/collections.html#L62), [components/collections.html:66](../app/frontend/templates/components/collections.html#L66), [components/collections.html:70](../app/frontend/templates/components/collections.html#L70), [components/collections.html:103](../app/frontend/templates/components/collections.html#L103), [components/collections.html:112](../app/frontend/templates/components/collections.html#L112), [components/collections.html:128](../app/frontend/templates/components/collections.html#L128), [components/collections.html:135](../app/frontend/templates/components/collections.html#L135), [components/collections.html:140](../app/frontend/templates/components/collections.html#L140), [components/collections.html:147](../app/frontend/templates/components/collections.html#L147), [components/collections.html:171](../app/frontend/templates/components/collections.html#L171), [components/collections.html:181](../app/frontend/templates/components/collections.html#L181), [components/collections.html:192](../app/frontend/templates/components/collections.html#L192), [components/create.html:6](../app/frontend/templates/components/create.html#L6), [components/discovery.html:27](../app/frontend/templates/components/discovery.html#L27), [components/discovery.html:37](../app/frontend/templates/components/discovery.html#L37), [components/discovery.html:82](../app/frontend/templates/components/discovery.html#L82), [components/draft_actions.html:4](../app/frontend/templates/components/draft_actions.html#L4), [components/draft_actions.html:28](../app/frontend/templates/components/draft_actions.html#L28), [components/draft_actions.html:31](../app/frontend/templates/components/draft_actions.html#L31), [components/draft_actions.html:42](../app/frontend/templates/components/draft_actions.html#L42), [components/draft_actions.html:50](../app/frontend/templates/components/draft_actions.html#L50), [components/draft_actions.html:75](../app/frontend/templates/components/draft_actions.html#L75), [components/draft_actions.html:101](../app/frontend/templates/components/draft_actions.html#L101), [components/draft_picker.html:22](../app/frontend/templates/components/draft_picker.html#L22), [components/draft_picker.html:26](../app/frontend/templates/components/draft_picker.html#L26), [components/draft_picker.html:68](../app/frontend/templates/components/draft_picker.html#L68), [components/exercise_editor.html:6](../app/frontend/templates/components/exercise_editor.html#L6), [components/exercise_editor.html:10](../app/frontend/templates/components/exercise_editor.html#L10), [components/exercise_editor.html:14](../app/frontend/templates/components/exercise_editor.html#L14), [components/exercise_editor.html:37](../app/frontend/templates/components/exercise_editor.html#L37), [components/exercise_editor.html:97](../app/frontend/templates/components/exercise_editor.html#L97), [components/exercise_editor.html:98](../app/frontend/templates/components/exercise_editor.html#L98), [components/forms.html:21](../app/frontend/templates/components/forms.html#L21), [components/library_cards.html:108](../app/frontend/templates/components/library_cards.html#L108), [components/picker.html:47](../app/frontend/templates/components/picker.html#L47), [components/picker.html:69](../app/frontend/templates/components/picker.html#L69), [components/picker.html:81](../app/frontend/templates/components/picker.html#L81), [components/picker.html:95](../app/frontend/templates/components/picker.html#L95), [components/preview_banner.html:24](../app/frontend/templates/components/preview_banner.html#L24), [components/preview_banner.html:38](../app/frontend/templates/components/preview_banner.html#L38), [components/preview_sheet.html:27](../app/frontend/templates/components/preview_sheet.html#L27), [components/preview_sheet.html:37](../app/frontend/templates/components/preview_sheet.html#L37), [components/private_exercises.html:36](../app/frontend/templates/components/private_exercises.html#L36), [components/private_exercises.html:57](../app/frontend/templates/components/private_exercises.html#L57), [components/program_editor.html:10](../app/frontend/templates/components/program_editor.html#L10), [components/program_editor.html:80](../app/frontend/templates/components/program_editor.html#L80), [components/program_editor.html:83](../app/frontend/templates/components/program_editor.html#L83), [components/program_editor.html:91](../app/frontend/templates/components/program_editor.html#L91), [components/publication.html:5](../app/frontend/templates/components/publication.html#L5), [components/publication.html:72](../app/frontend/templates/components/publication.html#L72), [components/publication.html:115](../app/frontend/templates/components/publication.html#L115), [components/publication.html:119](../app/frontend/templates/components/publication.html#L119), [components/publication.html:124](../app/frontend/templates/components/publication.html#L124), [components/resume.html:28](../app/frontend/templates/components/resume.html#L28), [components/resume.html:32](../app/frontend/templates/components/resume.html#L32), [components/schedule.html:5](../app/frontend/templates/components/schedule.html#L5), [components/schedule.html:50](../app/frontend/templates/components/schedule.html#L50), [components/schedule.html:68](../app/frontend/templates/components/schedule.html#L68), [components/shell.html:25](../app/frontend/templates/components/shell.html#L25), [components/template_picker.html:6](../app/frontend/templates/components/template_picker.html#L6), [components/ui.html:10](../app/frontend/templates/components/ui.html#L10), [components/ui.html:19](../app/frontend/templates/components/ui.html#L19), [components/workout_editor.html:19](../app/frontend/templates/components/workout_editor.html#L19), [components/workout_editor.html:30](../app/frontend/templates/components/workout_editor.html#L30), [components/workout_editor.html:55](../app/frontend/templates/components/workout_editor.html#L55), [components/workout_editor.html:66](../app/frontend/templates/components/workout_editor.html#L66), [components/workout_editor.html:87](../app/frontend/templates/components/workout_editor.html#L87), [components/workout_editor.html:107](../app/frontend/templates/components/workout_editor.html#L107), [components/workout_editor.html:119](../app/frontend/templates/components/workout_editor.html#L119), [components/workout_editor.html:174](../app/frontend/templates/components/workout_editor.html#L174), [error.html:37](../app/frontend/templates/error.html#L37), [error.html:42](../app/frontend/templates/error.html#L42), [error.html:49](../app/frontend/templates/error.html#L49), [error.html:55](../app/frontend/templates/error.html#L55), [error.html:62](../app/frontend/templates/error.html#L62), [error.html:65](../app/frontend/templates/error.html#L65), [exercises/_management.html:16](../app/frontend/templates/exercises/_management.html#L16), [exercises/_management.html:56](../app/frontend/templates/exercises/_management.html#L56), [exercises/_pagination.html:13](../app/frontend/templates/exercises/_pagination.html#L13), [exercises/_pagination.html:26](../app/frontend/templates/exercises/_pagination.html#L26), [exercises/_preview.html:32](../app/frontend/templates/exercises/_preview.html#L32), [exercises/_preview.html:61](../app/frontend/templates/exercises/_preview.html#L61), [exercises/_preview.html:73](../app/frontend/templates/exercises/_preview.html#L73), [exercises/_preview.html:107](../app/frontend/templates/exercises/_preview.html#L107), [exercises/_preview.html:130](../app/frontend/templates/exercises/_preview.html#L130), [exercises/_preview.html:138](../app/frontend/templates/exercises/_preview.html#L138), [exercises/_preview.html:149](../app/frontend/templates/exercises/_preview.html#L149), [exercises/_preview.html:161](../app/frontend/templates/exercises/_preview.html#L161), [exercises/_preview.html:166](../app/frontend/templates/exercises/_preview.html#L166), [exercises/_preview.html:179](../app/frontend/templates/exercises/_preview.html#L179), [exercises/_publication.html:19](../app/frontend/templates/exercises/_publication.html#L19), [exercises/_publication.html:33](../app/frontend/templates/exercises/_publication.html#L33), [exercises/_source.html:26](../app/frontend/templates/exercises/_source.html#L26), [exercises/_source.html:42](../app/frontend/templates/exercises/_source.html#L42), [home/_dashboard.html:51](../app/frontend/templates/home/_dashboard.html#L51), [home/_dashboard.html:56](../app/frontend/templates/home/_dashboard.html#L56), [home/_dashboard.html:98](../app/frontend/templates/home/_dashboard.html#L98), [home/_dashboard.html:106](../app/frontend/templates/home/_dashboard.html#L106), [home/_dashboard.html:110](../app/frontend/templates/home/_dashboard.html#L110), [home/_program.html:6](../app/frontend/templates/home/_program.html#L6), [home/_program.html:22](../app/frontend/templates/home/_program.html#L22), [home/_recent.html:7](../app/frontend/templates/home/_recent.html#L7), [home/_recent.html:15](../app/frontend/templates/home/_recent.html#L15), [home/_reminders.html:3](../app/frontend/templates/home/_reminders.html#L3), [home/_reminders.html:15](../app/frontend/templates/home/_reminders.html#L15), [home/_reminders.html:24](../app/frontend/templates/home/_reminders.html#L24), [home/_reminders.html:106](../app/frontend/templates/home/_reminders.html#L106), [home/_reminders.html:119](../app/frontend/templates/home/_reminders.html#L119), [home/_reminders.html:171](../app/frontend/templates/home/_reminders.html#L171), [home/_rest.html:3](../app/frontend/templates/home/_rest.html#L3), [home/_suggestions.html:40](../app/frontend/templates/home/_suggestions.html#L40), [home/_suggestions.html:47](../app/frontend/templates/home/_suggestions.html#L47), [home/_suggestions.html:50](../app/frontend/templates/home/_suggestions.html#L50), [home/_training.html:15](../app/frontend/templates/home/_training.html#L15), [home/_training.html:62](../app/frontend/templates/home/_training.html#L62), [home/_week.html:67](../app/frontend/templates/home/_week.html#L67), [home/_week.html:95](../app/frontend/templates/home/_week.html#L95), [home/_week.html:105](../app/frontend/templates/home/_week.html#L105), [home/_week.html:109](../app/frontend/templates/home/_week.html#L109), [home/_workout_row.html:38](../app/frontend/templates/home/_workout_row.html#L38), [home/_workout_row.html:47](../app/frontend/templates/home/_workout_row.html#L47), [home/_workout_row.html:52](../app/frontend/templates/home/_workout_row.html#L52), [home/_workout_row.html:56](../app/frontend/templates/home/_workout_row.html#L56), [home/_workout_row.html:78](../app/frontend/templates/home/_workout_row.html#L78), [programs/_details.html:18](../app/frontend/templates/programs/_details.html#L18), [programs/_details.html:22](../app/frontend/templates/programs/_details.html#L22), [programs/_details.html:27](../app/frontend/templates/programs/_details.html#L27), [programs/_details.html:31](../app/frontend/templates/programs/_details.html#L31), [programs/_details.html:44](../app/frontend/templates/programs/_details.html#L44), [programs/_details.html:46](../app/frontend/templates/programs/_details.html#L46), [programs/_details.html:58](../app/frontend/templates/programs/_details.html#L58), [programs/_details.html:71](../app/frontend/templates/programs/_details.html#L71), [programs/_details.html:107](../app/frontend/templates/programs/_details.html#L107), [programs/_details.html:108](../app/frontend/templates/programs/_details.html#L108), [programs/_details.html:137](../app/frontend/templates/programs/_details.html#L137), [programs/_details.html:140](../app/frontend/templates/programs/_details.html#L140), [programs/_details.html:156](../app/frontend/templates/programs/_details.html#L156), [programs/_details.html:190](../app/frontend/templates/programs/_details.html#L190), [programs/_details.html:198](../app/frontend/templates/programs/_details.html#L198), [programs/_details.html:209](../app/frontend/templates/programs/_details.html#L209), [programs/_details.html:229](../app/frontend/templates/programs/_details.html#L229), [programs/_details.html:236](../app/frontend/templates/programs/_details.html#L236), [programs/_details.html:276](../app/frontend/templates/programs/_details.html#L276), [programs/_details.html:290](../app/frontend/templates/programs/_details.html#L290), [programs/_details.html:300](../app/frontend/templates/programs/_details.html#L300), [programs/_equipment.html:27](../app/frontend/templates/programs/_equipment.html#L27), [programs/_equipment.html:41](../app/frontend/templates/programs/_equipment.html#L41), [programs/_equipment.html:66](../app/frontend/templates/programs/_equipment.html#L66), [programs/_follow_actions.html:7](../app/frontend/templates/programs/_follow_actions.html#L7), [programs/_follow_actions.html:12](../app/frontend/templates/programs/_follow_actions.html#L12), [programs/_pause.html:14](../app/frontend/templates/programs/_pause.html#L14), [programs/_preferences.html:51](../app/frontend/templates/programs/_preferences.html#L51), [programs/_preferences.html:52](../app/frontend/templates/programs/_preferences.html#L52), [programs/_preferences.html:70](../app/frontend/templates/programs/_preferences.html#L70), [programs/_preferences.html:85](../app/frontend/templates/programs/_preferences.html#L85), [programs/_preview.html:81](../app/frontend/templates/programs/_preview.html#L81), [programs/_preview_workouts.html:21](../app/frontend/templates/programs/_preview_workouts.html#L21), [programs/_preview_workouts.html:37](../app/frontend/templates/programs/_preview_workouts.html#L37), [programs/_rest_preview.html:3](../app/frontend/templates/programs/_rest_preview.html#L3), [programs/_run.html:11](../app/frontend/templates/programs/_run.html#L11), [programs/_runs.html:57](../app/frontend/templates/programs/_runs.html#L57), [programs/_unavailable.html:23](../app/frontend/templates/programs/_unavailable.html#L23), [progress/_attempt.html:19](../app/frontend/templates/progress/_attempt.html#L19), [progress/_attempt.html:28](../app/frontend/templates/progress/_attempt.html#L28), [progress/_attempt.html:35](../app/frontend/templates/progress/_attempt.html#L35), [progress/_calendar.html:25](../app/frontend/templates/progress/_calendar.html#L25), [progress/_calendar.html:114](../app/frontend/templates/progress/_calendar.html#L114), [progress/_controls.html:24](../app/frontend/templates/progress/_controls.html#L24), [progress/_controls.html:83](../app/frontend/templates/progress/_controls.html#L83), [progress/_controls.html:93](../app/frontend/templates/progress/_controls.html#L93), [progress/_controls.html:115](../app/frontend/templates/progress/_controls.html#L115), [progress/_controls.html:131](../app/frontend/templates/progress/_controls.html#L131), [progress/_controls.html:182](../app/frontend/templates/progress/_controls.html#L182), [progress/_controls.html:198](../app/frontend/templates/progress/_controls.html#L198), [progress/_controls.html:210](../app/frontend/templates/progress/_controls.html#L210), [progress/_controls.html:272](../app/frontend/templates/progress/_controls.html#L272), [progress/_controls.html:279](../app/frontend/templates/progress/_controls.html#L279), [progress/_controls.html:283](../app/frontend/templates/progress/_controls.html#L283), [progress/_controls.html:287](../app/frontend/templates/progress/_controls.html#L287), [progress/_efforts.html:21](../app/frontend/templates/progress/_efforts.html#L21), [progress/_exercise.html:113](../app/frontend/templates/progress/_exercise.html#L113), [progress/_focused.html:13](../app/frontend/templates/progress/_focused.html#L13), [progress/_focused.html:48](../app/frontend/templates/progress/_focused.html#L48), [progress/_header.html:15](../app/frontend/templates/progress/_header.html#L15), [progress/_highlights.html:7](../app/frontend/templates/progress/_highlights.html#L7), [progress/_highlights.html:50](../app/frontend/templates/progress/_highlights.html#L50), [progress/_highlights.html:53](../app/frontend/templates/progress/_highlights.html#L53), [progress/_history.html:35](../app/frontend/templates/progress/_history.html#L35), [progress/_history.html:40](../app/frontend/templates/progress/_history.html#L40), [progress/_history.html:62](../app/frontend/templates/progress/_history.html#L62), [progress/_history.html:81](../app/frontend/templates/progress/_history.html#L81), [progress/_metrics.html:8](../app/frontend/templates/progress/_metrics.html#L8), [progress/_metrics.html:129](../app/frontend/templates/progress/_metrics.html#L129), [progress/_overview.html:88](../app/frontend/templates/progress/_overview.html#L88), [progress/_plan_chart.html:3](../app/frontend/templates/progress/_plan_chart.html#L3), [progress/_plan_chart.html:7](../app/frontend/templates/progress/_plan_chart.html#L7), [progress/_plan_totals.html:16](../app/frontend/templates/progress/_plan_totals.html#L16), [sessions/_cardio.html:87](../app/frontend/templates/sessions/_cardio.html#L87), [sessions/_cardio.html:195](../app/frontend/templates/sessions/_cardio.html#L195), [sessions/_cardio.html:208](../app/frontend/templates/sessions/_cardio.html#L208), [sessions/_cardio.html:270](../app/frontend/templates/sessions/_cardio.html#L270), [sessions/_cardio.html:286](../app/frontend/templates/sessions/_cardio.html#L286), [sessions/_cardio.html:318](../app/frontend/templates/sessions/_cardio.html#L318), [sessions/_exercise.html:7](../app/frontend/templates/sessions/_exercise.html#L7), [sessions/_exercise.html:13](../app/frontend/templates/sessions/_exercise.html#L13), [sessions/_exercise.html:81](../app/frontend/templates/sessions/_exercise.html#L81), [sessions/_exercise.html:95](../app/frontend/templates/sessions/_exercise.html#L95), [sessions/_exercise.html:137](../app/frontend/templates/sessions/_exercise.html#L137), [sessions/_exercise.html:162](../app/frontend/templates/sessions/_exercise.html#L162), [sessions/_exercise.html:165](../app/frontend/templates/sessions/_exercise.html#L165), [sessions/_exercise.html:168](../app/frontend/templates/sessions/_exercise.html#L168), [sessions/_exercise.html:171](../app/frontend/templates/sessions/_exercise.html#L171), [sessions/_exercise.html:183](../app/frontend/templates/sessions/_exercise.html#L183), [sessions/_exercise.html:226](../app/frontend/templates/sessions/_exercise.html#L226), [sessions/_exercise.html:241](../app/frontend/templates/sessions/_exercise.html#L241), [sessions/_exercise.html:242](../app/frontend/templates/sessions/_exercise.html#L242), [sessions/_exercise.html:254](../app/frontend/templates/sessions/_exercise.html#L254), [sessions/_exercise.html:255](../app/frontend/templates/sessions/_exercise.html#L255), [sessions/_exercise.html:264](../app/frontend/templates/sessions/_exercise.html#L264), [sessions/_exercise.html:265](../app/frontend/templates/sessions/_exercise.html#L265), [sessions/_history.html:9](../app/frontend/templates/sessions/_history.html#L9), [sessions/_history.html:39](../app/frontend/templates/sessions/_history.html#L39), [sessions/_history.html:44](../app/frontend/templates/sessions/_history.html#L44), [sessions/_history.html:50](../app/frontend/templates/sessions/_history.html#L50), [sessions/_history.html:79](../app/frontend/templates/sessions/_history.html#L79), [sessions/_navigation.html:9](../app/frontend/templates/sessions/_navigation.html#L9), [sessions/_navigation.html:17](../app/frontend/templates/sessions/_navigation.html#L17), [sessions/_navigation.html:36](../app/frontend/templates/sessions/_navigation.html#L36), [sessions/_navigation.html:43](../app/frontend/templates/sessions/_navigation.html#L43), [sessions/_navigation.html:60](../app/frontend/templates/sessions/_navigation.html#L60), [sessions/_navigation.html:74](../app/frontend/templates/sessions/_navigation.html#L74), [sessions/_navigation.html:88](../app/frontend/templates/sessions/_navigation.html#L88), [sessions/_navigation.html:95](../app/frontend/templates/sessions/_navigation.html#L95), [sessions/_options.html:5](../app/frontend/templates/sessions/_options.html#L5), [sessions/_options.html:22](../app/frontend/templates/sessions/_options.html#L22), [sessions/_report.html:5](../app/frontend/templates/sessions/_report.html#L5), [sessions/_report.html:11](../app/frontend/templates/sessions/_report.html#L11), [sessions/_report.html:67](../app/frontend/templates/sessions/_report.html#L67), [sessions/_report.html:74](../app/frontend/templates/sessions/_report.html#L74), [sessions/_report.html:81](../app/frontend/templates/sessions/_report.html#L81), [sessions/_report.html:95](../app/frontend/templates/sessions/_report.html#L95), [sessions/_report.html:130](../app/frontend/templates/sessions/_report.html#L130), [sessions/_report.html:168](../app/frontend/templates/sessions/_report.html#L168), [sessions/_report.html:188](../app/frontend/templates/sessions/_report.html#L188), [sessions/_report.html:211](../app/frontend/templates/sessions/_report.html#L211), [sessions/_report.html:245](../app/frontend/templates/sessions/_report.html#L245), [sessions/_report.html:256](../app/frontend/templates/sessions/_report.html#L256), [sessions/_results.html:4](../app/frontend/templates/sessions/_results.html#L4), [sessions/_results.html:63](../app/frontend/templates/sessions/_results.html#L63), [sessions/_results.html:86](../app/frontend/templates/sessions/_results.html#L86), [sessions/_results.html:102](../app/frontend/templates/sessions/_results.html#L102), [sessions/_results.html:117](../app/frontend/templates/sessions/_results.html#L117), [sessions/_results.html:156](../app/frontend/templates/sessions/_results.html#L156), [sessions/_results.html:165](../app/frontend/templates/sessions/_results.html#L165), [sessions/_results.html:191](../app/frontend/templates/sessions/_results.html#L191), [sessions/_review.html:21](../app/frontend/templates/sessions/_review.html#L21), [sessions/_review.html:22](../app/frontend/templates/sessions/_review.html#L22), [sessions/_review.html:35](../app/frontend/templates/sessions/_review.html#L35), [sessions/_review.html:47](../app/frontend/templates/sessions/_review.html#L47), [sessions/_review.html:70](../app/frontend/templates/sessions/_review.html#L70), [sessions/_review.html:89](../app/frontend/templates/sessions/_review.html#L89), [sessions/_row.html:38](../app/frontend/templates/sessions/_row.html#L38), [sessions/_row.html:95](../app/frontend/templates/sessions/_row.html#L95), [sessions/_row.html:97](../app/frontend/templates/sessions/_row.html#L97), [sessions/_set_comparison.html:28](../app/frontend/templates/sessions/_set_comparison.html#L28), [sessions/_set_comparison.html:36](../app/frontend/templates/sessions/_set_comparison.html#L36), [sessions/_set_comparison.html:38](../app/frontend/templates/sessions/_set_comparison.html#L38), [sessions/_sets.html:6](../app/frontend/templates/sessions/_sets.html#L6), [sessions/_sets.html:31](../app/frontend/templates/sessions/_sets.html#L31), [sessions/_sets.html:53](../app/frontend/templates/sessions/_sets.html#L53), [sessions/_sets.html:71](../app/frontend/templates/sessions/_sets.html#L71), [sessions/_sets.html:125](../app/frontend/templates/sessions/_sets.html#L125), [sessions/_sets.html:149](../app/frontend/templates/sessions/_sets.html#L149), [sessions/_sets.html:164](../app/frontend/templates/sessions/_sets.html#L164), [sessions/_sets.html:171](../app/frontend/templates/sessions/_sets.html#L171), [sessions/_sets.html:213](../app/frontend/templates/sessions/_sets.html#L213), [sessions/_sets.html:221](../app/frontend/templates/sessions/_sets.html#L221), [sessions/_sets.html:235](../app/frontend/templates/sessions/_sets.html#L235), [sessions/_sets.html:238](../app/frontend/templates/sessions/_sets.html#L238), [sessions/_sets.html:258](../app/frontend/templates/sessions/_sets.html#L258), [sessions/_sets.html:281](../app/frontend/templates/sessions/_sets.html#L281), [sessions/_sets.html:287](../app/frontend/templates/sessions/_sets.html#L287), [sessions/_sheet.html:6](../app/frontend/templates/sessions/_sheet.html#L6), [sessions/_training.html:18](../app/frontend/templates/sessions/_training.html#L18), [sessions/_visit.html:25](../app/frontend/templates/sessions/_visit.html#L25), [sessions/_visit.html:32](../app/frontend/templates/sessions/_visit.html#L32), [sessions/start_conflict.html:26](../app/frontend/templates/sessions/start_conflict.html#L26), [workouts/_catalog_actions.html:18](../app/frontend/templates/workouts/_catalog_actions.html#L18), [workouts/_catalog_actions.html:70](../app/frontend/templates/workouts/_catalog_actions.html#L70), [workouts/_catalog_actions.html:81](../app/frontend/templates/workouts/_catalog_actions.html#L81), [workouts/_catalog_actions.html:95](../app/frontend/templates/workouts/_catalog_actions.html#L95), [workouts/_catalog_actions.html:100](../app/frontend/templates/workouts/_catalog_actions.html#L100), [workouts/_catalog_actions.html:113](../app/frontend/templates/workouts/_catalog_actions.html#L113), [workouts/_details.html:10](../app/frontend/templates/workouts/_details.html#L10), [workouts/_details.html:18](../app/frontend/templates/workouts/_details.html#L18), [workouts/_details.html:22](../app/frontend/templates/workouts/_details.html#L22), [workouts/_details.html:25](../app/frontend/templates/workouts/_details.html#L25), [workouts/_details.html:46](../app/frontend/templates/workouts/_details.html#L46), [workouts/_details.html:60](../app/frontend/templates/workouts/_details.html#L60), [workouts/_details.html:79](../app/frontend/templates/workouts/_details.html#L79), [workouts/_details.html:84](../app/frontend/templates/workouts/_details.html#L84), [workouts/_details.html:92](../app/frontend/templates/workouts/_details.html#L92), [workouts/_details.html:95](../app/frontend/templates/workouts/_details.html#L95), [workouts/_details.html:104](../app/frontend/templates/workouts/_details.html#L104), [workouts/_details.html:120](../app/frontend/templates/workouts/_details.html#L120), [workouts/_details.html:156](../app/frontend/templates/workouts/_details.html#L156), [workouts/_details.html:162](../app/frontend/templates/workouts/_details.html#L162), [workouts/_details.html:177](../app/frontend/templates/workouts/_details.html#L177), [workouts/_details.html:215](../app/frontend/templates/workouts/_details.html#L215), [workouts/_details.html:234](../app/frontend/templates/workouts/_details.html#L234), [workouts/_details.html:249](../app/frontend/templates/workouts/_details.html#L249), [workouts/_details.html:268](../app/frontend/templates/workouts/_details.html#L268), [workouts/_details.html:278](../app/frontend/templates/workouts/_details.html#L278), [workouts/_muscles.html:21](../app/frontend/templates/workouts/_muscles.html#L21), [workouts/_positions.html:5](../app/frontend/templates/workouts/_positions.html#L5), [workouts/_positions.html:17](../app/frontend/templates/workouts/_positions.html#L17), [workouts/_positions.html:24](../app/frontend/templates/workouts/_positions.html#L24), [workouts/_positions.html:28](../app/frontend/templates/workouts/_positions.html#L28), [workouts/_positions.html:95](../app/frontend/templates/workouts/_positions.html#L95), [workouts/_positions.html:163](../app/frontend/templates/workouts/_positions.html#L163), [workouts/_positions.html:184](../app/frontend/templates/workouts/_positions.html#L184), [workouts/_positions.html:191](../app/frontend/templates/workouts/_positions.html#L191), [workouts/_positions.html:226](../app/frontend/templates/workouts/_positions.html#L226), [workouts/_positions.html:252](../app/frontend/templates/workouts/_positions.html#L252), [workouts/_positions.html:279](../app/frontend/templates/workouts/_positions.html#L279), [workouts/_positions.html:282](../app/frontend/templates/workouts/_positions.html#L282), [workouts/_prescribe.html:90](../app/frontend/templates/workouts/_prescribe.html#L90), [workouts/_prescribe.html:111](../app/frontend/templates/workouts/_prescribe.html#L111), [workouts/_prescribe.html:166](../app/frontend/templates/workouts/_prescribe.html#L166), [workouts/_prescribe.html:201](../app/frontend/templates/workouts/_prescribe.html#L201), [workouts/_preview.html:39](../app/frontend/templates/workouts/_preview.html#L39), [workouts/_preview.html:42](../app/frontend/templates/workouts/_preview.html#L42), [workouts/_preview.html:46](../app/frontend/templates/workouts/_preview.html#L46), [workouts/_preview.html:51](../app/frontend/templates/workouts/_preview.html#L51), [workouts/_preview.html:55](../app/frontend/templates/workouts/_preview.html#L55), [workouts/_preview.html:58](../app/frontend/templates/workouts/_preview.html#L58), [workouts/_preview.html:71](../app/frontend/templates/workouts/_preview.html#L71), [workouts/_preview.html:86](../app/frontend/templates/workouts/_preview.html#L86), [workouts/_preview_muscles.html:8](../app/frontend/templates/workouts/_preview_muscles.html#L8), [workouts/_preview_position.html:25](../app/frontend/templates/workouts/_preview_position.html#L25), [workouts/_preview_position.html:41](../app/frontend/templates/workouts/_preview_position.html#L41), [workouts/_preview_position.html:73](../app/frontend/templates/workouts/_preview_position.html#L73), [workouts/_publication.html:48](../app/frontend/templates/workouts/_publication.html#L48), [workouts/_reminder.html:34](../app/frontend/templates/workouts/_reminder.html#L34), [workouts/_reminder.html:176](../app/frontend/templates/workouts/_reminder.html#L176), [workouts/_settings.html:21](../app/frontend/templates/workouts/_settings.html#L21), [workouts/_settings.html:84](../app/frontend/templates/workouts/_settings.html#L84), [workouts/next_targets.html:38](../app/frontend/templates/workouts/next_targets.html#L38), [workouts/next_targets.html:118](../app/frontend/templates/workouts/next_targets.html#L118), [workouts/next_targets.html:152](../app/frontend/templates/workouts/next_targets.html#L152), [workouts/next_targets.html:171](../app/frontend/templates/workouts/next_targets.html#L171), [workouts/next_targets.html:218](../app/frontend/templates/workouts/next_targets.html#L218), [workouts/next_targets.html:219](../app/frontend/templates/workouts/next_targets.html#L219), [workouts/review.html:92](../app/frontend/templates/workouts/review.html#L92), [workouts/review.html:95](../app/frontend/templates/workouts/review.html#L95)
- **Verify** `e2e/test_ui_regressions.py::test_navigation_foundations`

### inline-selection

Search, choose and restore one Exercise

- static/workout-details.js · current · [static/workout-details.js:82](../app/frontend/static/workout-details.js#L82)
- **Inputs** Search input, selection payload and target fields
- **Variants** Typed, private creation or restored edit
- **States** Debounced, stale, failed, empty, selected or cleared
- **Constraints** Reject stale responses and return keyboard focus.
- **Alternatives** Draft picker collects multiple choices.
- **Example** [static/workout-details.js:199](../app/frontend/static/workout-details.js#L199)
- No live example
- **Consumers** [static/workout-details.js:199](../app/frontend/static/workout-details.js#L199)
- **Verify** `e2e/test_workout_details.py::test_exercise_search_keyboard`

### input-dialog

Ask for one value in a one-line input dialog

- Shared modal form · current · [components/input_dialog.html:1](../app/frontend/templates/components/input_dialog.html#L1)
- **Inputs** Unique dialog id, title, POST destination, unique field name, label, initial value, submit label, kind, required, limit, minimum, maximum, optional description and recovery data
- **Variants** Single-line text with length limit or whole number with bounds. For Program Recovery supply start and last to the registered rest-preview.
- **States** Saved or blank, autofocus on open, native validation, saving, dismissed by Close, Escape or backdrop
- **Constraints** Use showModal outside other forms. Share sheet-heading, entry-field and action. Keep labels and preview data free of markup.
- **Alternatives** confirmation asks for a decision, picker-row selects a result, select-form offers fixed choices. Use entry-field alone for inline or multiline editing.
- **Example** [programs/_preferences.html:106](../app/frontend/templates/programs/_preferences.html#L106)
- [Local gallery](http://127.0.0.1:8023/#input-dialog) · [Scenario](gallery/input-dialog.html) · Text, Number
- **Consumers** [programs/_preferences.html:106](../app/frontend/templates/programs/_preferences.html#L106)
- **Verify** `e2e/test_ui_regressions.py::test_shared_input_dialog_change`

### input-dialog-reset

Discard edits on dismissal of an input-dialog

- Signed-in modal forms · current · [static/account.js:217](../app/frontend/static/account.js#L217)
- **Inputs** Native dialog toggle events
- **Variants** Text or number
- **States** On dismissal restore the saved value
- **Constraints** Reset only the POST form inside an input-dialog.
- **Alternatives** Picker draft selections belong to picker-row and the selection script.
- **Example** [static/account.js:223](../app/frontend/static/account.js#L223)
- No live example
- **Consumers** [static/account.js:223](../app/frontend/static/account.js#L223)
- **Verify** `e2e/test_ui_gallery.py::test_input_dialog_examples`

### input-field

Style a native text, numeric, date, multiline or select field

- Shared controls · current · [base.css:124](../app/frontend/base.css#L124)
- **Inputs** Use .input-field on a native control. Use data-aligned for wrapping rows of mixed native controls under bold labels that need regular text and a common 44px minimum height. Use data-centered for compact counts and review density for proposed targets. Use data-stacked under a label for a responsive gap and scroll clearance.
- **Variants** Use data-preparation for a short hold override. Cardio density (data-density=cardio) pairs measurement inputs with centered data-duration-part segments. Use data-density=effort with data-centered between adjustment buttons, data-effort-note for a compact note and data-resistance-load for a short confirmation. Use data-scope for constrained history choices and data-progress-search for an inset search icon. data-schedule-field gives sheet controls 46px clearance, with date for deferral and data-assignment to highlight assigned days. Default or data-choice=stacked for a separate row and data-choice=inline for closely spaced selects. data-density=draft adds room on desktop, target keeps a dense grid with emphasized numbers and fitted aligns narrow selects at a fixed height. Native .select-field shares the default. data-compact serves the account sheet. Use data-publication for regular-weight text under a bold label and data-reason for vertically resizable reports.
- **States** Placeholder, focus, invalid
- **Constraints** Provide a label and native constraints.
- **Alternatives** Use entry-field for linked validation or select-field for a described choice.
- **Example** [components/forms.html:59](../app/frontend/templates/components/forms.html#L59)
- [Local gallery](http://127.0.0.1:8023/#input-field) · [Scenario](gallery/input-field.html) · Date, Text, Draft, Target, Fitted, Choice
- **Consumers** [components/editor_fields.html:5](../app/frontend/templates/components/editor_fields.html#L5), [components/editor_fields.html:22](../app/frontend/templates/components/editor_fields.html#L22), [components/editor_fields.html:45](../app/frontend/templates/components/editor_fields.html#L45), [components/editor_fields.html:58](../app/frontend/templates/components/editor_fields.html#L58), [components/editor_fields.html:65](../app/frontend/templates/components/editor_fields.html#L65), [components/editor_fields.html:85](../app/frontend/templates/components/editor_fields.html#L85), [components/editor_fields.html:107](../app/frontend/templates/components/editor_fields.html#L107), [components/editor_fields.html:135](../app/frontend/templates/components/editor_fields.html#L135), [components/editor_fields.html:158](../app/frontend/templates/components/editor_fields.html#L158), [components/editor_fields.html:184](../app/frontend/templates/components/editor_fields.html#L184), [components/editor_fields.html:200](../app/frontend/templates/components/editor_fields.html#L200), [components/editor_fields.html:216](../app/frontend/templates/components/editor_fields.html#L216), [components/editor_fields.html:231](../app/frontend/templates/components/editor_fields.html#L231), [components/editor_fields.html:247](../app/frontend/templates/components/editor_fields.html#L247), [components/exercise_editor.html:56](../app/frontend/templates/components/exercise_editor.html#L56), [components/forms.html:59](../app/frontend/templates/components/forms.html#L59), [components/forms.html:106](../app/frontend/templates/components/forms.html#L106), [components/forms.html:121](../app/frontend/templates/components/forms.html#L121), [components/publication.html:44](../app/frontend/templates/components/publication.html#L44), [components/publication.html:142](../app/frontend/templates/components/publication.html#L142), [exercises/_management.html:29](../app/frontend/templates/exercises/_management.html#L29), [exercises/_management.html:34](../app/frontend/templates/exercises/_management.html#L34), [exercises/_management.html:40](../app/frontend/templates/exercises/_management.html#L40), [home/_arrange.html:13](../app/frontend/templates/home/_arrange.html#L13), [home/_reminders.html:72](../app/frontend/templates/home/_reminders.html#L72), [home/_schedule.html:27](../app/frontend/templates/home/_schedule.html#L27), [home/_workout_row.html:98](../app/frontend/templates/home/_workout_row.html#L98), [programs/_preferences.html:35](../app/frontend/templates/programs/_preferences.html#L35), [programs/_publication.html:94](../app/frontend/templates/programs/_publication.html#L94), [programs/_routine_selection.html:35](../app/frontend/templates/programs/_routine_selection.html#L35), [programs/_routine_selection.html:49](../app/frontend/templates/programs/_routine_selection.html#L49), [progress/_controls.html:94](../app/frontend/templates/progress/_controls.html#L94), [progress/_controls.html:164](../app/frontend/templates/progress/_controls.html#L164), [progress/_filters.html:110](../app/frontend/templates/progress/_filters.html#L110), [progress/_filters.html:180](../app/frontend/templates/progress/_filters.html#L180), [progress/_filters.html:204](../app/frontend/templates/progress/_filters.html#L204), [sessions/_cardio.html:37](../app/frontend/templates/sessions/_cardio.html#L37), [sessions/_cardio.html:52](../app/frontend/templates/sessions/_cardio.html#L52), [sessions/_cardio.html:225](../app/frontend/templates/sessions/_cardio.html#L225), [sessions/_cardio.html:330](../app/frontend/templates/sessions/_cardio.html#L330), [sessions/_review.html:59](../app/frontend/templates/sessions/_review.html#L59), [sessions/_sets.html:17](../app/frontend/templates/sessions/_sets.html#L17), [sessions/_sets.html:136](../app/frontend/templates/sessions/_sets.html#L136), [sessions/_sets.html:178](../app/frontend/templates/sessions/_sets.html#L178), [sessions/_sets.html:196](../app/frontend/templates/sessions/_sets.html#L196), [workouts/_prescribe.html:7](../app/frontend/templates/workouts/_prescribe.html#L7), [workouts/_prescribe.html:156](../app/frontend/templates/workouts/_prescribe.html#L156), [workouts/_prescribe.html:219](../app/frontend/templates/workouts/_prescribe.html#L219), [workouts/_prescribe.html:234](../app/frontend/templates/workouts/_prescribe.html#L234), [workouts/_prescribe.html:246](../app/frontend/templates/workouts/_prescribe.html#L246), [workouts/_prescribe.html:259](../app/frontend/templates/workouts/_prescribe.html#L259), [workouts/_prescribe.html:293](../app/frontend/templates/workouts/_prescribe.html#L293), [workouts/_prescribe.html:317](../app/frontend/templates/workouts/_prescribe.html#L317), [workouts/_publication.html:20](../app/frontend/templates/workouts/_publication.html#L20), [workouts/_publication.html:30](../app/frontend/templates/workouts/_publication.html#L30), [workouts/_reminder.html:59](../app/frontend/templates/workouts/_reminder.html#L59), [workouts/_reminder.html:79](../app/frontend/templates/workouts/_reminder.html#L79), [workouts/_reminder.html:92](../app/frontend/templates/workouts/_reminder.html#L92), [workouts/_reminder.html:135](../app/frontend/templates/workouts/_reminder.html#L135), [workouts/_reminder.html:147](../app/frontend/templates/workouts/_reminder.html#L147), [workouts/_settings.html:38](../app/frontend/templates/workouts/_settings.html#L38), [workouts/_settings.html:49](../app/frontend/templates/workouts/_settings.html#L49), [workouts/_settings.html:68](../app/frontend/templates/workouts/_settings.html#L68), [workouts/next_targets.html:58](../app/frontend/templates/workouts/next_targets.html#L58), [static/workout-draft.js:123](../app/frontend/static/workout-draft.js#L123), [static/workout-draft.js:179](../app/frontend/static/workout-draft.js#L179)
- **Verify** `e2e/test_ui_regressions.py::test_shared_field_spacing`

### keyboard-focus

Show keyboard location and let people skip navigation

- Shared foundation · current · [base.css:1](../app/frontend/base.css#L1)
- **Inputs** Keyboard navigation and the main content target
- **Variants** Global :focus-visible outline and a revealed skip link
- **States** Hidden until focused, visible on keyboard focus, main receives focus after activation
- **Constraints** Use [--focus](../app/frontend/base.css#L87) for the 2px ring and leave room for the 3px offset.
- **Alternatives** input-dialog uses native modal focus containment and return.
- **Example** [base.html:32](../app/frontend/templates/base.html#L32)
- No live example
- **Consumers** [base.html:32](../app/frontend/templates/base.html#L32)
- **Verify** `e2e/test_ui_regressions.py::test_navigation_foundations`

### landing-hero

Introduce the journal to visitors

- home/landing.html · current · [home/landing.html:8](../app/frontend/templates/home/landing.html#L8)
- **Inputs** Public copy and gym photo
- **Variants** Wide or stacked cover
- **States** Signed out, delayed fonts
- **Constraints** Reuse sign-in and keep text readable over the photo.
- **Alternatives** Dashboard is private.
- **Example** [home/landing.html:4](../app/frontend/templates/home/landing.html#L4)
- No live example
- **Consumers** [home/landing.html:4](../app/frontend/templates/home/landing.html#L4)
- **Verify** `e2e/test_main_navigation.py::test_landing_and_shell_layout`

### last-result

Read the previous effort beside a target

- workouts/next_targets.html · current · [workouts/next_targets.html:13](../app/frontend/templates/workouts/next_targets.html#L13)
- **Inputs** Last result with date, measures, outcome and rating
- **Variants** Strength, timed or cardio
- **States** Met, partial, missing rating or expandable recording
- **Constraints** Use saved measurement units.
- **Alternatives** Option history also shows prior efforts.
- **Example** [workouts/next_targets.html:121](../app/frontend/templates/workouts/next_targets.html#L121)
- No live example
- **Consumers** [workouts/next_targets.html:121](../app/frontend/templates/workouts/next_targets.html#L121)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### latest-result

Show the last editable result and submit Undo

- static/active-session.js · current · [static/active-session.js:670](../app/frontend/static/active-session.js#L670)
- **Inputs** Revision, undo action and correction dialog
- **Variants** Initial or newly saved
- **States** Eligible, blocked, undoing or failed
- **Constraints** Ignore late revisions and reconcile with the returned card.
- **Alternatives** Review lists include earlier efforts.
- **Example** [static/active-session.js:758](../app/frontend/static/active-session.js#L758)
- No live example
- **Consumers** [static/active-session.js:758](../app/frontend/static/active-session.js#L758)
- **Verify** `e2e/test_focused_training.py::test_undo_reopens_final_set_and_keeps_sibling_draft`

### library-actions

Align icons and labels on Library publication management actions

- Published Program, Workout and Exercise cards · current · [catalog.css:353](../app/frontend/catalog.css#L353)
- **Inputs** Links and buttons inside a library-actions group
- **Variants** Preview update, public listing, withdrawal or republish
- **States** Published or withdrawn
- **Constraints** Group publication controls together and allow action labels to wrap.
- **Alternatives** Use collection-heading for a single page action and library-empty for search reset or discovery.
- **Example** [components/publication.html:108](../app/frontend/templates/components/publication.html#L108)
- [Local gallery](http://127.0.0.1:8023/#library-actions) · [Scenario](gallery/library-actions.html) · Published, Withdrawn
- **Consumers** [components/library_cards.html:102](../app/frontend/templates/components/library_cards.html#L102), [components/publication.html:108](../app/frontend/templates/components/publication.html#L108)
- **Verify** `e2e/test_published_cards.py::test_published_card_opens_listing_or_management`

### library-empty

Explain an empty state and offer Discover or Clear search

- Library and Discover collections · empty_library macro · current · [components/collections.html:99](../app/frontend/templates/components/collections.html#L99)
- **Inputs** Collection, view, query, Discover flag and Exercise suffix
- **Variants** Empty Library, clear search, clear filters or add Exercise
- **States** Unfiltered, filtered with reset
- **Constraints** Pass Programs, Workouts or Exercises for the Discover URL.
- **Alternatives** draft-empty for planning or picker-row for selection
- **Example** [workouts/saved.html:14](../app/frontend/templates/workouts/saved.html#L14)
- [Local gallery](http://127.0.0.1:8023/#library-empty) · [Scenario](gallery/library-empty.html) · Empty, Filtered
- **Consumers** [components/discovery.html:124](../app/frontend/templates/components/discovery.html#L124), [exercises/collection.html:14](../app/frontend/templates/exercises/collection.html#L14), [exercises/list.html:22](../app/frontend/templates/exercises/list.html#L22), [programs/list.html:18](../app/frontend/templates/programs/list.html#L18), [programs/published.html:13](../app/frontend/templates/programs/published.html#L13), [programs/saved.html:15](../app/frontend/templates/programs/saved.html#L15), [workouts/list.html:13](../app/frontend/templates/workouts/list.html#L13), [workouts/published.html:13](../app/frontend/templates/workouts/published.html#L13), [workouts/saved.html:14](../app/frontend/templates/workouts/saved.html#L14)
- **Verify** `e2e/test_library_navigation.py::test_all_library_views_keep_search_and_fit`

### library-navigation

Choose a Library collection and its view

- Library · current · [programs/_navigation.html:1](../app/frontend/templates/programs/_navigation.html#L1)
- **Inputs** Destination, content type, archive status and Exercise suffix
- **Variants** Current or one of four views in three collections
- **States** Unarchived, Archived, Saved or Published
- **Constraints** Show Create only on Current.
- **Alternatives** Discover navigation omits private views.
- **Example** [programs/current.html:6](../app/frontend/templates/programs/current.html#L6)
- No live example
- **Consumers** [exercises/collection.html:7](../app/frontend/templates/exercises/collection.html#L7), [exercises/list.html:11](../app/frontend/templates/exercises/list.html#L11), [programs/current.html:6](../app/frontend/templates/programs/current.html#L6), [programs/list.html:9](../app/frontend/templates/programs/list.html#L9), [programs/published.html:8](../app/frontend/templates/programs/published.html#L8), [programs/saved.html:9](../app/frontend/templates/programs/saved.html#L9), [workouts/list.html:8](../app/frontend/templates/workouts/list.html#L8), [workouts/published.html:8](../app/frontend/templates/workouts/published.html#L8), [workouts/saved.html:9](../app/frontend/templates/workouts/saved.html#L9)
- **Verify** `e2e/test_library_navigation.py::test_all_library_views_keep_search_and_fit`

### library-return

Keep search and result anchors on Library return links

- Library and Discover · current · [base.html:41](../app/frontend/templates/base.html#L41)
- **Inputs** Search term and item ID
- **Variants** Suffix, appended search or anchored link
- **States** Filtered or unfiltered
- **Constraints** Encode the term once.
- **Alternatives** Preview-return links to Discover.
- **Example** [exercises/_navigation.html:9](../app/frontend/templates/exercises/_navigation.html#L9)
- No live example
- **Consumers** [exercises/_navigation.html:9](../app/frontend/templates/exercises/_navigation.html#L9), [exercises/_navigation.html:11](../app/frontend/templates/exercises/_navigation.html#L11), [exercises/detail.html:10](../app/frontend/templates/exercises/detail.html#L10), [exercises/detail.html:12](../app/frontend/templates/exercises/detail.html#L12), [programs/detail.html:8](../app/frontend/templates/programs/detail.html#L8), [programs/preview.html:8](../app/frontend/templates/programs/preview.html#L8), [workouts/detail.html:15](../app/frontend/templates/workouts/detail.html#L15), [workouts/publication.html:4](../app/frontend/templates/workouts/publication.html#L4)
- **Verify** `e2e/test_collection_heading.py::test_collection_heading_propagation`

### library-search

Preserve private collection criteria when searching

- Library · current · [components/collections.html:197](../app/frontend/templates/components/collections.html#L197)
- **Inputs** Request, collection and total
- **Variants** Named Library views
- **States** With or without saved criteria
- **Constraints** Keep personal parameters separate from public catalog filters.
- **Alternatives** Discover combines search and a modal filter form.
- **Example** [workouts/list.html:9](../app/frontend/templates/workouts/list.html#L9)
- No live example
- **Consumers** [exercises/collection.html:8](../app/frontend/templates/exercises/collection.html#L8), [exercises/list.html:13](../app/frontend/templates/exercises/list.html#L13), [programs/list.html:11](../app/frontend/templates/programs/list.html#L11), [programs/published.html:9](../app/frontend/templates/programs/published.html#L9), [programs/saved.html:10](../app/frontend/templates/programs/saved.html#L10), [workouts/list.html:9](../app/frontend/templates/workouts/list.html#L9), [workouts/published.html:9](../app/frontend/templates/workouts/published.html#L9), [workouts/saved.html:10](../app/frontend/templates/workouts/saved.html#L10)
- **Verify** `e2e/test_library_navigation.py::test_all_library_views_keep_search_and_fit`

### listing-card

Open a catalog result or remove a saved bookmark

- Library and Discover · current · [components/catalog_card.html:152](../app/frontend/templates/components/catalog_card.html#L152)
- **Inputs** Catalog, listing, query suffix and Saved flag
- **Variants** Discover or Saved
- **States** Available, own, bookmarked or unavailable
- **Constraints** Use public attribution. Do not link withdrawn results.
- **Alternatives** Published tile opens management.
- **Example** [components/discovery.html:121](../app/frontend/templates/components/discovery.html#L121)
- No live example
- **Consumers** [components/discovery.html:121](../app/frontend/templates/components/discovery.html#L121), [components/library_cards.html:7](../app/frontend/templates/components/library_cards.html#L7), [components/library_cards.html:14](../app/frontend/templates/components/library_cards.html#L14)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### live-measurements

Refresh saved Cardio measurements

- static/active-session.js · current · [static/active-session.js:217](../app/frontend/static/active-session.js#L217)
- **Inputs** Accepted rows and notes
- **Variants** Log or correction
- **States** Accepted or finished
- **Constraints** Clone the measurement template and insert plain text.
- **Alternatives** Saved measurements also render on reload.
- **Example** [static/active-session.js:358](../app/frontend/static/active-session.js#L358)
- No live example
- **Consumers** [static/active-session.js:358](../app/frontend/static/active-session.js#L358)
- **Verify** `e2e/test_effort_timers.py::test_effort_timer_propagation`

### log-label

Label the primary action for the current effort

- static/active-session.js · current · [static/active-session.js:1123](../app/frontend/static/active-session.js#L1123)
- **Inputs** Selected effort and review state
- **Variants** Log, edit, retry or finish
- **States** Ready, saving or disabled
- **Constraints** Mirror the row action and side.
- **Alternatives** The saved bar edits the latest accepted effort.
- **Example** [static/active-session.js:1094](../app/frontend/static/active-session.js#L1094)
- No live example
- **Consumers** [static/active-session.js:755](../app/frontend/static/active-session.js#L755), [static/active-session.js:1094](../app/frontend/static/active-session.js#L1094), [static/active-session.js:1188](../app/frontend/static/active-session.js#L1188)
- **Verify** `e2e/test_application_journeys.py::test_active_workout_logs_set_and_finishes_session`

### logged-entries

Offer one review button per Exercise

- sessions/_review.html · current · [sessions/_review.html:16](../app/frontend/templates/sessions/_review.html#L16)
- **Inputs** Exercise name and accepted effort summary
- **Variants** Sets or Cardio
- **States** Empty template or populated list
- **Constraints** Open the matching correction dialog.
- **Alternatives** Queue rows navigate without editing.
- **Example** [sessions/_review.html:39](../app/frontend/templates/sessions/_review.html#L39)
- No live example
- **Consumers** [sessions/_review.html:39](../app/frontend/templates/sessions/_review.html#L39)
- **Verify** `e2e/test_training_review.py::test_training_review_propagation`

### logged-entry

Refresh one logged Exercise after correction

- static/active-session.js · current · [static/active-session.js:828](../app/frontend/static/active-session.js#L828)
- **Inputs** Exercise card and corresponding button
- **Variants** Sets or Cardio duration
- **States** Saved or corrected
- **Constraints** Use accepted measurements only.
- **Alternatives** Result lines identify individual efforts.
- **Example** [static/active-session.js:753](../app/frontend/static/active-session.js#L753)
- No live example
- **Consumers** [static/active-session.js:753](../app/frontend/static/active-session.js#L753), [static/active-session.js:846](../app/frontend/static/active-session.js#L846)
- **Verify** `e2e/test_focused_training.py::test_review_all_logged`

### logged-review

Review all logged Exercises and choose a correction

- sessions/_review.html · current · [sessions/_review.html:27](../app/frontend/templates/sessions/_review.html#L27)
- **Inputs** Completed Exercise order
- **Variants** All logged
- **States** Hidden, ready or returning
- **Constraints** Wait for pending writes. Keep the summary focusable.
- **Alternatives** Finish review includes unfinished work.
- **Example** [sessions/active.html:21](../app/frontend/templates/sessions/active.html#L21)
- No live example
- **Consumers** [sessions/active.html:21](../app/frontend/templates/sessions/active.html#L21)
- **Verify** `e2e/test_focused_training.py::test_review_all_logged`

### logging-dock

Reach Log, Order and rest while training

- sessions/_sets.html · current · [sessions/_sets.html:243](../app/frontend/templates/sessions/_sets.html#L243)
- **Inputs** Selected effort
- **Variants** Regular or compact
- **States** Hidden, available or busy
- **Constraints** Keep controls accessible above the safe area.
- **Alternatives** The saved bar acts on the previous effort.
- **Example** [sessions/active.html:105](../app/frontend/templates/sessions/active.html#L105)
- No live example
- **Consumers** [sessions/active.html:105](../app/frontend/templates/sessions/active.html#L105)
- **Verify** `e2e/test_application_journeys.py::test_active_workout_logs_set_and_finishes_session`

### main-navigation

Move between Dashboard, Library, Progress, Sessions and Discover

- Signed-in shell · navigation macro · current · [components/ui.html:1](../app/frontend/templates/components/ui.html#L1)
- **Inputs** Lowercase active page key
- **Variants** Header or mobile bottom bar
- **States** Current page, inactive, keyboard focus
- **Constraints** Keep Settings in the account menu. All full pages inherit base.html → site-header. Hide the dock for mobile actions and suppress Main in nested editors and training. Settings and error pages may have no active destination.
- **Alternatives** Collection tabs or account menu
- **Example** [components/shell.html:6](../app/frontend/templates/components/shell.html#L6)
- [Local gallery](http://127.0.0.1:8023/#main-navigation) · [Scenario](gallery/main-navigation.html) · Library, Progress
- **Consumers** [components/shell.html:6](../app/frontend/templates/components/shell.html#L6)
- **Verify** `e2e/test_main_navigation.py::test_main_navigation_propagation`

### manage-exercise

Group private Exercise settings and publication

- exercises/_management.html · current · [exercises/_management.html:1](../app/frontend/templates/exercises/_management.html#L1)
- **Inputs** Personal Exercise and return query
- **Variants** Private Library management
- **States** Published or unpublished
- **Constraints** Keep publication decisions outside both edit forms.
- **Alternatives** Exercise factsheet also serves public previews.
- **Example** [exercises/_preview.html:65](../app/frontend/templates/exercises/_preview.html#L65)
- No live example
- **Consumers** [exercises/_preview.html:65](../app/frontend/templates/exercises/_preview.html#L65)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### measure-menu

Pick a measure from the chart title

- Progress · current · [progress/_controls.html:173](../app/frontend/templates/progress/_controls.html#L173)
- **Inputs** Title, options and heading ID
- **Variants** Overview or subject chart
- **States** Open, selected or dismissed
- **Constraints** Keep the selection tied to the same metric as the switch.
- **Alternatives** Progress measures stays inline.
- **Example** [progress/_overview.html:21](../app/frontend/templates/progress/_overview.html#L21)
- No live example
- **Consumers** [progress/_controls.html:217](../app/frontend/templates/progress/_controls.html#L217), [progress/_overview.html:21](../app/frontend/templates/progress/_overview.html#L21)
- **Verify** `e2e/test_progress_visuals.py::test_overview_metric_cards_and_custom_dates`

### measurement-events

Select duration digits and expose invalid fields

- static/active-session.js · current · [static/active-session.js:274](../app/frontend/static/active-session.js#L274)
- **Inputs** Native input, focus and validation events
- **Variants** Inline or correction
- **States** Focused, changed or invalid
- **Constraints** Handle cloned controls too.
- **Alternatives** Step controls adjust strength values.
- **Example** [static/active-session.js:288](../app/frontend/static/active-session.js#L288)
- No live example
- **Consumers** [static/active-session.js:288](../app/frontend/static/active-session.js#L288)
- **Verify** `e2e/test_effort_timers.py::test_effort_timer_propagation`

### menu-panel

Offer a compact disclosure panel without script

- base.css · current · [base.css:742](../app/frontend/base.css#L742)
- **Inputs** Native details and summary
- **Variants** Account and Create
- **States** Expanded, scrollable
- **Constraints** Leave the trigger reachable.
- **Alternatives** Use a choice sheet for modal interaction.
- **Example** [_account.html:24](../app/frontend/templates/_account.html#L24)
- No live example
- **Consumers** [_account.html:24](../app/frontend/templates/_account.html#L24), [components/create.html:8](../app/frontend/templates/components/create.html#L8)
- **Verify** `e2e/test_access_and_dashboard.py::test_account_links_without_javascript`

### metric-card

Read a summary and select a measure

- Progress · current · [progress/_metrics.html:66](../app/frontend/templates/progress/_metrics.html#L66)
- **Inputs** Key, label, value, statistic, target, enabled flag and change
- **Variants** Measure, jump or read-only
- **States** Pressed, idle, unavailable or compared
- **Constraints** Keep units and the accessible label with the value.
- **Alternatives** Hold metrics show several static records.
- **Example** [progress/_metrics.html:115](../app/frontend/templates/progress/_metrics.html#L115)
- No live example
- **Consumers** [progress/_exercise.html:139](../app/frontend/templates/progress/_exercise.html#L139), [progress/_exercise.html:141](../app/frontend/templates/progress/_exercise.html#L141), [progress/_exercise.html:142](../app/frontend/templates/progress/_exercise.html#L142), [progress/_exercise.html:144](../app/frontend/templates/progress/_exercise.html#L144), [progress/_exercise.html:145](../app/frontend/templates/progress/_exercise.html#L145), [progress/_exercise.html:147](../app/frontend/templates/progress/_exercise.html#L147), [progress/_exercise.html:148](../app/frontend/templates/progress/_exercise.html#L148), [progress/_exercise.html:150](../app/frontend/templates/progress/_exercise.html#L150), [progress/_exercise.html:151](../app/frontend/templates/progress/_exercise.html#L151), [progress/_metrics.html:115](../app/frontend/templates/progress/_metrics.html#L115), [progress/_plan_totals.html:8](../app/frontend/templates/progress/_plan_totals.html#L8), [progress/_plan_totals.html:19](../app/frontend/templates/progress/_plan_totals.html#L19)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### metric-comparison

Compare the applied range with the previous period

- Progress · current · [progress/_metrics.html:126](../app/frontend/templates/progress/_metrics.html#L126)
- **Inputs** Both date ranges and availability
- **Variants** Overview or plan
- **States** Available or omitted
- **Constraints** Hide the comparison with no matching history.
- **Alternatives** Comparison tag compares attempts.
- **Example** [progress/_overview.html:11](../app/frontend/templates/progress/_overview.html#L11)
- No live example
- **Consumers** [progress/_overview.html:11](../app/frontend/templates/progress/_overview.html#L11), [progress/_plan_totals.html:13](../app/frontend/templates/progress/_plan_totals.html#L13)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### metric-count

Format a measured count with its unit

- Progress · current · [progress/_metrics.html:11](../app/frontend/templates/progress/_metrics.html#L11)
- **Inputs** Value and unit
- **Variants** Singular or plural
- **States** Zero, fractional or whole
- **Constraints** Keep recorded kg precision and distance decimals.
- **Alternatives** Metric value formats durations too.
- **Example** [progress/_metrics.html:29](../app/frontend/templates/progress/_metrics.html#L29)
- No live example
- **Consumers** [progress/_efforts.html:87](../app/frontend/templates/progress/_efforts.html#L87), [progress/_efforts.html:89](../app/frontend/templates/progress/_efforts.html#L89), [progress/_focused.html:28](../app/frontend/templates/progress/_focused.html#L28), [progress/_focused.html:56](../app/frontend/templates/progress/_focused.html#L56), [progress/_history.html:6](../app/frontend/templates/progress/_history.html#L6), [progress/_history.html:13](../app/frontend/templates/progress/_history.html#L13), [progress/_history.html:20](../app/frontend/templates/progress/_history.html#L20), [progress/_history.html:26](../app/frontend/templates/progress/_history.html#L26), [progress/_metrics.html:29](../app/frontend/templates/progress/_metrics.html#L29), [progress/_metrics.html:34](../app/frontend/templates/progress/_metrics.html#L34), [progress/_periods.html:47](../app/frontend/templates/progress/_periods.html#L47)
- **Verify** `e2e/test_progress_workout_journey.py::test_workout_progress_switches_metric_and_links_finished_attempts`

### metric-dates

Label a range of local dates

- Progress · current · [progress/_metrics.html:121](../app/frontend/templates/progress/_metrics.html#L121)
- **Inputs** Start and end dates
- **Variants** Same year or across years
- **States** Selected or previous
- **Constraints** Include the year at the end.
- **Alternatives** Period date labels a single tick.
- **Example** [progress/_metrics.html:129](../app/frontend/templates/progress/_metrics.html#L129)
- No live example
- **Consumers** [progress/_calendar.html:127](../app/frontend/templates/progress/_calendar.html#L127), [progress/_focused.html:34](../app/frontend/templates/progress/_focused.html#L34), [progress/_highlights.html:76](../app/frontend/templates/progress/_highlights.html#L76), [progress/_history.html:14](../app/frontend/templates/progress/_history.html#L14), [progress/_metrics.html:129](../app/frontend/templates/progress/_metrics.html#L129), [progress/_metrics.html:131](../app/frontend/templates/progress/_metrics.html#L131), [progress/_overview.html:22](../app/frontend/templates/progress/_overview.html#L22)
- **Verify** `e2e/test_progress_workout_journey.py::test_progress_chart_and_table_keep_the_return_path`

### metric-glyph

Identify a metric with its symbol

- Progress · current · [progress/_metrics.html:2](../app/frontend/templates/progress/_metrics.html#L2)
- **Inputs** Metric key and icon size
- **Variants** Timer, activity, load or count
- **States** Selected or idle
- **Constraints** Pair the icon with a visible label.
- **Alternatives** Icon provides the underlying paths.
- **Example** [progress/_metrics.html:71](../app/frontend/templates/progress/_metrics.html#L71)
- No live example
- **Consumers** [progress/_controls.html:198](../app/frontend/templates/progress/_controls.html#L198), [progress/_metrics.html:71](../app/frontend/templates/progress/_metrics.html#L71)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### metric-grid

Arrange summary cards responsively

- Progress · current · [progress.css:144](../app/frontend/progress.css#L144)
- **Inputs** Ordered metric cards
- **Variants** Auto-fit or two columns
- **States** Even or odd count
- **Constraints** Let an orphan occupy the final row.
- **Alternatives** Analysis layout pairs plots with records.
- **Example** [progress/_exercise.html:137](../app/frontend/templates/progress/_exercise.html#L137)
- No live example
- **Consumers** [progress/_exercise.html:137](../app/frontend/templates/progress/_exercise.html#L137), [progress/_metrics.html:113](../app/frontend/templates/progress/_metrics.html#L113), [progress/_plan_totals.html:5](../app/frontend/templates/progress/_plan_totals.html#L5), [progress/_plan_totals.html:17](../app/frontend/templates/progress/_plan_totals.html#L17)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### metric-labels

Look up units and Overview captions

- Progress · current · [progress/_metrics.html:37](../app/frontend/templates/progress/_metrics.html#L37)
- **Inputs** Metric key
- **Variants** Counts, loads, durations or distance
- **States** Available labels
- **Constraints** Use the measurement supplied by the selected tab.
- **Alternatives** Progress labels abbreviate switch text.
- **Example** [progress/_metrics.html:34](../app/frontend/templates/progress/_metrics.html#L34)
- No live example
- **Consumers** [progress/_metrics.html:34](../app/frontend/templates/progress/_metrics.html#L34), [progress/_metrics.html:37](../app/frontend/templates/progress/_metrics.html#L37), [progress/_periods.html:34](../app/frontend/templates/progress/_periods.html#L34), [progress/_series.html:29](../app/frontend/templates/progress/_series.html#L29)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### metric-sparkline

Preview a trend inside a statistic

- Progress · current · [progress/_metrics.html:39](../app/frontend/templates/progress/_metrics.html#L39)
- **Inputs** Scaled point pairs with gaps
- **Variants** Desktop mini chart
- **States** Visible, hidden or incomplete
- **Constraints** Break the path across missing points.
- **Alternatives** Attempt plot is interactive.
- **Example** [progress/_metrics.html:89](../app/frontend/templates/progress/_metrics.html#L89)
- No live example
- **Consumers** [progress/_metrics.html:89](../app/frontend/templates/progress/_metrics.html#L89)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### metric-value

Read a measurement in compact or detailed form

- Progress · current · [progress/_metrics.html:17](../app/frontend/templates/progress/_metrics.html#L17)
- **Inputs** Key, value and compact flag
- **Variants** Elapsed time, count or measurement
- **States** Available or missing
- **Constraints** Convert training minutes to seconds before formatting.
- **Alternatives** Exercise value uses the selected point.
- **Example** [progress/_metrics.html:96](../app/frontend/templates/progress/_metrics.html#L96)
- No live example
- **Consumers** [progress/_focused.html:60](../app/frontend/templates/progress/_focused.html#L60), [progress/_metrics.html:96](../app/frontend/templates/progress/_metrics.html#L96), [progress/_metrics.html:98](../app/frontend/templates/progress/_metrics.html#L98), [progress/_metrics.html:102](../app/frontend/templates/progress/_metrics.html#L102), [progress/_metrics.html:103](../app/frontend/templates/progress/_metrics.html#L103), [progress/_metrics.html:104](../app/frontend/templates/progress/_metrics.html#L104), [progress/_metrics.html:115](../app/frontend/templates/progress/_metrics.html#L115), [progress/_overview.html:64](../app/frontend/templates/progress/_overview.html#L64), [progress/_periods.html:41](../app/frontend/templates/progress/_periods.html#L41), [progress/_plan_totals.html:7](../app/frontend/templates/progress/_plan_totals.html#L7), [progress/_programs.html:9](../app/frontend/templates/progress/_programs.html#L9)
- **Verify** `e2e/test_progress_workout_journey.py::test_progress_chart_and_table_keep_the_return_path`

### more-totals

Show additional recorded totals

- Progress · current · [progress/_plan_totals.html:15](../app/frontend/templates/progress/_plan_totals.html#L15)
- **Inputs** Remaining measures
- **Variants** Collapsed disclosure
- **States** Open or closed
- **Constraints** Reuse metric cards in the disclosure.
- **Alternatives** History disclosure shows more sessions.
- **Example** [progress/_plan_totals.html:15](../app/frontend/templates/progress/_plan_totals.html#L15)
- No live example
- **Consumers** [progress/_history.html:79](../app/frontend/templates/progress/_history.html#L79), [progress/_plan_totals.html:15](../app/frontend/templates/progress/_plan_totals.html#L15)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### motion

Respect reduced motion during presses, hover and scrolling

- Shared foundation · current · [base.css:167](../app/frontend/base.css#L167)
- **Inputs** System motion preference and hover capability
- **Variants** Action press scale and trailing arrow movement only with no motion restriction
- **States** [prefers-reduced-motion](../app/frontend/base.css#L848-L854) disables transitions, animations and smooth scrolling
- **Constraints** Do not gate feedback or completion on animation.
- **Alternatives** Use keyboard-focus for persistent location cues.
- **Example** [home/_dashboard.html:94](../app/frontend/templates/home/_dashboard.html#L94)
- No live example
- **Consumers** [home/_dashboard.html:94](../app/frontend/templates/home/_dashboard.html#L94)
- **Verify** `e2e/test_ui_regressions.py::test_navigation_foundations`

### move-focus

Return focus after a position moves

- static/workout-details.js · current · [static/workout-details.js:27](../app/frontend/static/workout-details.js#L27)
- **Inputs** Submitted move control and Workout path
- **Variants** Same direction or opposite boundary
- **States** Pending, redirected or focus moved away
- **Constraints** Capture focus at page exit.
- **Alternatives** Draft order never reloads.
- **Example** [static/workout-details.js:58](../app/frontend/static/workout-details.js#L58)
- No live example
- **Consumers** [static/workout-details.js:58](../app/frontend/static/workout-details.js#L58)
- **Verify** `e2e/test_exercise_alternatives.py::test_follow_choose_resume_and_switch_options`

### move-position

Move a complete position by keyboard

- workouts/_positions.html · current · [workouts/_positions.html:234](../app/frontend/templates/workouts/_positions.html#L234)
- **Inputs** First option and available directions
- **Variants** Up or down
- **States** First, middle, last or only
- **Constraints** Retain a stable control ID across redirects.
- **Alternatives** Draft order reorders without navigation.
- **Example** [workouts/_positions.html:198](../app/frontend/templates/workouts/_positions.html#L198)
- No live example
- **Consumers** [workouts/_positions.html:198](../app/frontend/templates/workouts/_positions.html#L198)
- **Verify** `e2e/test_exercise_alternatives.py::test_follow_choose_resume_and_switch_options`

### movement-note

Read instructions attached to this prescription

- sessions/_sets.html · current · [sessions/_sets.html:40](../app/frontend/templates/sessions/_sets.html#L40)
- **Inputs** Target notes
- **Variants** Plain text
- **States** Missing or present
- **Constraints** Keep separate from private result notes.
- **Alternatives** Exercise instructions describe the movement itself.
- **Example** [sessions/active.html:52](../app/frontend/templates/sessions/active.html#L52)
- No live example
- **Consumers** [sessions/active.html:52](../app/frontend/templates/sessions/active.html#L52)
- **Verify** `e2e/test_focused_training.py::test_focused_training`

### multi-filter

Choose multiple goals or available equipment

- Discover Programs · current · [components/catalog_filters.html:35](../app/frontend/templates/components/catalog_filters.html#L35)
- **Inputs** Name, label, option set and selected values
- **Variants** Goal labels or equipment names
- **States** Collapsed, expanded or multiple selections
- **Constraints** Use independent checkboxes and keep the summary current.
- **Alternatives** Catalog choice selects a single value.
- **Example** [components/discovery.html:45](../app/frontend/templates/components/discovery.html#L45)
- No live example
- **Consumers** [components/discovery.html:45](../app/frontend/templates/components/discovery.html#L45), [components/discovery.html:46](../app/frontend/templates/components/discovery.html#L46)
- **Verify** `e2e/test_catalog_journeys.py::test_program_filters_keep_multiple_goals_and_equipment`

### muscle-assignment

Assign muscle roles against front and back anatomy

- Private Exercise creation · current · [components/exercise_editor.html:121](../app/frontend/templates/components/exercise_editor.html#L121)
- **Inputs** Strength flag, role and region choices, retained rows and errors
- **Variants** Side by side or stacked grid
- **States** Primary required, assigned, reassigned or cleared
- **Constraints** Use the anatomy map and preserve the indexed muscle and role pairs.
- **Alternatives** Anatomy alone is read only.
- **Example** [components/exercise_editor.html:211](../app/frontend/templates/components/exercise_editor.html#L211)
- No live example
- **Consumers** [components/exercise_editor.html:211](../app/frontend/templates/components/exercise_editor.html#L211)
- **Verify** `e2e/test_exercise_editor.py::test_exercise_editor_propagates_shared_designs`

### native-save

Prevent duplicate native submission

- Shared controls · current · [static/account.js:181](../app/frontend/static/account.js#L181)
- **Inputs** One or more data-save-once submit buttons in a native form
- **Variants** Validated native submission or named choices that lock together after form data includes the selected value
- **States** Saving, restored after Back
- **Constraints** Keep dialog cancellation separate.
- **Alternatives** saving for asynchronous forms
- **Example** [static/account.js:204](../app/frontend/static/account.js#L204)
- No live example
- **Consumers** [static/account.js:204](../app/frontend/static/account.js#L204)
- **Verify** `e2e/test_ui_regressions.py::test_busy_submit_once`

### nested-return

Return a validated Workout to the parent Program

- Program planning · current · [static/program-draft.js:176](../app/frontend/static/program-draft.js#L176)
- **Inputs** Child frame and placement being edited
- **Variants** Create, edit or cancel
- **States** Open, canceled or accepted
- **Constraints** Accept only this frame and origin. Restore focus in the parent.
- **Alternatives** Workout picker appends copies from saved sources.
- **Example** [static/program-draft.js:15](../app/frontend/static/program-draft.js#L15)
- No live example
- **Consumers** [static/program-draft.js:15](../app/frontend/static/program-draft.js#L15)
- **Verify** `e2e/test_draft_feedback.py::test_draft_feedback`

### nested-workout

Open the Workout editor without submitting the Program

- Program planning · current · [components/program_editor.html:105](../app/frontend/templates/components/program_editor.html#L105)
- **Inputs** Workout editor frame
- **Variants** New or edited child
- **States** Closed or modal
- **Constraints** Keep the parent form outside the frame.
- **Alternatives** Private editor opens an Exercise.
- **Example** [programs/new.html:7](../app/frontend/templates/programs/new.html#L7)
- No live example
- **Consumers** [programs/new.html:7](../app/frontend/templates/programs/new.html#L7)
- **Verify** `e2e/test_draft_feedback.py::test_draft_feedback`

### next-exercise

Reach the next unfinished Exercise on mobile

- sessions/_navigation.html · current · [sessions/_navigation.html:81](../app/frontend/templates/sessions/_navigation.html#L81)
- **Inputs** Upcoming Exercise
- **Variants** Compact action
- **States** Hidden or available
- **Constraints** Jump without submitting.
- **Alternatives** Desktop uses the queue.
- **Example** [sessions/active.html:101](../app/frontend/templates/sessions/active.html#L101)
- No live example
- **Consumers** [sessions/active.html:101](../app/frontend/templates/sessions/active.html#L101)
- **Verify** `e2e/test_active_session_js.py::test_move_unfinished_by_keyboard`

### next-targets

Review future prescriptions without changing previous Sessions

- workouts/next_targets.html · current · [workouts/next_targets.html:193](../app/frontend/templates/workouts/next_targets.html#L193)
- **Inputs** Workout path, revision, entries and results
- **Variants** Direct page or fetched sheet
- **States** Editing, invalid or confirmation
- **Constraints** Submit the reviewed revision and confirmation together.
- **Alternatives** Routine targets reads current values.
- **Example** [workouts/next_targets.html:4](../app/frontend/templates/workouts/next_targets.html#L4)
- No live example
- **Consumers** [workouts/next_targets.html:4](../app/frontend/templates/workouts/next_targets.html#L4)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### on-demand

Expand manual workouts from a Program link

- static/schedule.js · current · [static/schedule.js:101](../app/frontend/static/schedule.js#L101)
- **Inputs** Anchor and manual list
- **Variants** Dashboard or Current
- **States** Closed or expanded
- **Constraints** Keep native fragment navigation.
- **Alternatives** Reminder-toggle expands the same list directly.
- **Example** [static/schedule.js:106](../app/frontend/static/schedule.js#L106)
- No live example
- **Consumers** [static/schedule.js:106](../app/frontend/static/schedule.js#L106)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### option-actions

Edit, add alternatives or remove a prescribed movement

- workouts/_positions.html · current · [workouts/_positions.html:171](../app/frontend/templates/workouts/_positions.html#L171)
- **Inputs** Row, prescription, label and first choice flag
- **Variants** Review Plank or edit movement
- **States** Available or read-only
- **Constraints** Remove only the selected Exercise after confirmation.
- **Alternatives** Draft tools affect unsaved rows.
- **Example** [workouts/_positions.html:109](../app/frontend/templates/workouts/_positions.html#L109)
- No live example
- **Consumers** [workouts/_positions.html:109](../app/frontend/templates/workouts/_positions.html#L109)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### option-guidance

Inspect equipment, muscles and reviewed guidance

- workouts/_positions.html · current · [workouts/_positions.html:263](../app/frontend/templates/workouts/_positions.html#L263)
- **Inputs** Exercise row with requirements and revisions
- **Variants** Strength or cardio
- **States** Current, changed or unavailable
- **Constraints** Adopt only an explicit revision.
- **Alternatives** Reviewed details shows the guidance alone.
- **Example** [workouts/_positions.html:110](../app/frontend/templates/workouts/_positions.html#L110)
- No live example
- **Consumers** [workouts/_positions.html:110](../app/frontend/templates/workouts/_positions.html#L110)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### option-history

Compare previous efforts on a prescribed Exercise

- workouts/_positions.html · current · [workouts/_positions.html:310](../app/frontend/templates/workouts/_positions.html#L310)
- **Inputs** Strength comparison and cardio history by option ID
- **Variants** Strength, hold or cardio
- **States** Missing, latest or prior
- **Constraints** Keep repeated occurrences distinct.
- **Alternatives** Routine latest links a whole Session.
- **Example** [workouts/_positions.html:111](../app/frontend/templates/workouts/_positions.html#L111)
- No live example
- **Consumers** [workouts/_positions.html:111](../app/frontend/templates/workouts/_positions.html#L111)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### order-dialog

Jump to or reorder Exercises

- sessions/_options.html · current · [sessions/_options.html:25](../app/frontend/templates/sessions/_options.html#L25)
- **Inputs** Active lineup
- **Variants** Jump or rearrange
- **States** Open or dismissed
- **Constraints** Move the same lineup back after close.
- **Alternatives** Workout options launches reorder directly.
- **Example** [sessions/_options.html:74](../app/frontend/templates/sessions/_options.html#L74)
- No live example
- **Consumers** [sessions/_options.html:74](../app/frontend/templates/sessions/_options.html#L74)
- **Verify** `e2e/test_active_session_js.py::test_move_unfinished_by_keyboard`

### order-link

Open Exercise order from the dock

- sessions/_navigation.html · current · [sessions/_navigation.html:85](../app/frontend/templates/sessions/_navigation.html#L85)
- **Inputs** Active Session
- **Variants** Compact or wide
- **States** Jump mode
- **Constraints** Open the existing lineup.
- **Alternatives** Options starts in reorder mode.
- **Example** [sessions/_sets.html:247](../app/frontend/templates/sessions/_sets.html#L247)
- No live example
- **Consumers** [sessions/_sets.html:247](../app/frontend/templates/sessions/_sets.html#L247)
- **Verify** `e2e/test_active_session_js.py::test_move_unfinished_by_keyboard`

### order-mode

Open the existing lineup in a dialog

- static/active-session.js · current · [static/active-session.js:923](../app/frontend/static/active-session.js#L923)
- **Inputs** Reorder flag
- **Variants** Jump or edit
- **States** Inline or modal
- **Constraints** Remember sidebar focus.
- **Alternatives** Training menu opens additional options.
- **Example** [static/active-session.js:887](../app/frontend/static/active-session.js#L887)
- No live example
- **Consumers** [static/active-session.js:887](../app/frontend/static/active-session.js#L887), [static/active-session.js:899](../app/frontend/static/active-session.js#L899), [static/active-session.js:909](../app/frontend/static/active-session.js#L909)
- **Verify** `e2e/test_active_session_js.py::test_move_unfinished_by_keyboard`

### order-save

Persist keyboard moves and drag order

- static/active-session.js · current · [static/active-session.js:485](../app/frontend/static/active-session.js#L485)
- **Inputs** Ordered occurrence IDs
- **Variants** Keyboard or drag
- **States** Saving, confirmed, rejected or canceled
- **Constraints** Serialize writes and restore the last confirmed order.
- **Alternatives** Workout editor changes the prescription.
- **Example** [static/active-session.js:582](../app/frontend/static/active-session.js#L582)
- No live example
- **Consumers** [static/active-session.js:582](../app/frontend/static/active-session.js#L582)
- **Verify** `e2e/test_workout_order.py::test_active_session_saves_rapid_moves_in_order`

### other-training

Reveal additional Regular Workouts

- home/_choices.html · current · [home/_choices.html:50](../app/frontend/templates/home/_choices.html#L50)
- **Inputs** Numbered remaining placements
- **Variants** Inline or overflow disclosure
- **States** Expanded by default under Program options
- **Constraints** Keep independent start requests available.
- **Alternatives** Training-week changes the schedule.
- **Example** [home/_choices.html:50](../app/frontend/templates/home/_choices.html#L50)
- No live example
- **Consumers** [home/_choices.html:50](../app/frontend/templates/home/_choices.html#L50)
- **Verify** `e2e/test_training_propagation.py::test_training_propagation`

### overview-cards

Group totals with preceding-period comparisons

- Progress · current · [progress/_metrics.html:112](../app/frontend/templates/progress/_metrics.html#L112)
- **Inputs** Statistics and accessible section title
- **Variants** Training or Cardio
- **States** Populated or empty
- **Constraints** Enable only measured series.
- **Alternatives** Plan totals use the selected subject.
- **Example** [progress/_overview.html:10](../app/frontend/templates/progress/_overview.html#L10)
- No live example
- **Consumers** [progress/_overview.html:10](../app/frontend/templates/progress/_overview.html#L10), [progress/_overview.html:89](../app/frontend/templates/progress/_overview.html#L89)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### overview-response

Compose the Overview results fragment

- Progress · current · [progress/_overview.html:6](../app/frontend/templates/progress/_overview.html#L6)
- **Inputs** Server-selected filters and statistics, frequency and calendar
- **Variants** Direct address or HTMX replacement
- **States** Empty or populated
- **Constraints** Keep a single progress-view target and use progress-filters when choices exist.
- **Alternatives** Progress header stays outside replacement content.
- **Example** [progress/overview.html:10](../app/frontend/templates/progress/overview.html#L10)
- No live example
- **Consumers** [progress/overview.html:10](../app/frontend/templates/progress/overview.html#L10)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

### page-frame

Align the site header, main content and collection headings with responsive spacing

- Shared foundation · current · [base.css:573](../app/frontend/base.css#L573)
- **Inputs** Available width and explicit viewport insets
- **Variants** [--frame-width](../app/frontend/base.css#L49) centers .site-header, main and .site-frame at 92% up to 1220px. Stack cards with a 1rem gap or separate heading actions with .top-container.
- **States** Breadcrumb clearance is 20px or 16px on collection and Dashboard pages.
- **Constraints** Keep the 780px navigation breakpoint and safe-area insets in [mobile navigation](../app/frontend/base.css#L639-L665). Keep measured dimensions local.
- **Alternatives** Use surfaces for inner padding. Navigation owns dock position and safe-area spacing.
- **Example** [components/shell.html:4](../app/frontend/templates/components/shell.html#L4)
- No live example
- **Consumers** [components/shell.html:4](../app/frontend/templates/components/shell.html#L4)
- **Verify** `e2e/test_ui_regressions.py::test_shared_frame_change`

### period-bar

Plot a grouped value and its touch target

- Progress · current · [progress/_frequency_chart.html:53](../app/frontend/templates/progress/_frequency_chart.html#L53)
- **Inputs** Index, count, value, chart top, sessions and span
- **Variants** Day, week or month
- **States** Missing, zero or positive
- **Constraints** Only draw the zero stub for recorded work. Link to the period from the shared period plot.
- **Alternatives** Trend series connects attempt values.
- **Example** [progress/_periods.html:50](../app/frontend/templates/progress/_periods.html#L50)
- No live example
- **Consumers** [progress/_periods.html:50](../app/frontend/templates/progress/_periods.html#L50)
- **Verify** `e2e/test_progress_visuals.py::test_frequency_chart_fits_sixteen_weeks`

### period-date

Label a grouped time axis

- Progress · current · [progress/_frequency_chart.html:72](../app/frontend/templates/progress/_frequency_chart.html#L72)
- **Inputs** Index, period count, start, span and monthly flag
- **Variants** Month or day
- **States** Sparse or crowded
- **Constraints** Keep the last date visible outside the link.
- **Alternatives** Attempt dates label individual sessions.
- **Example** [progress/_periods.html:52](../app/frontend/templates/progress/_periods.html#L52)
- No live example
- **Consumers** [progress/_periods.html:52](../app/frontend/templates/progress/_periods.html#L52)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### period-plot

Inspect a period on the grouped bar chart

- Progress · current · [progress/_periods.html:3](../app/frontend/templates/progress/_periods.html#L3)
- **Inputs** Buckets or weeks, ticks, range and unit
- **Variants** Overview or Program
- **States** Empty, populated or selected
- **Constraints** Bound the span by count and use the same period URL as the table.
- **Alternatives** Attempt plot links one session.
- **Example** [progress/_overview.html:37](../app/frontend/templates/progress/_overview.html#L37)
- No live example
- **Consumers** [progress/_overview.html:37](../app/frontend/templates/progress/_overview.html#L37), [progress/_programs.html:65](../app/frontend/templates/progress/_programs.html#L65)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### period-stepper

Step between adjacent dates or weeks

- Progress · current · [progress/_focused.html:2](../app/frontend/templates/progress/_focused.html#L2)
- **Inputs** Label and optional destination
- **Variants** Previous or next
- **States** Available or disabled at a boundary
- **Constraints** Preserve table context when stepping.
- **Alternatives** Chart links jump directly to a period.
- **Example** [progress/_focused.html:53](../app/frontend/templates/progress/_focused.html#L53)
- No live example
- **Consumers** [progress/_focused.html:53](../app/frontend/templates/progress/_focused.html#L53), [progress/_focused.html:63](../app/frontend/templates/progress/_focused.html#L63)
- **Verify** `e2e/test_progress_visuals.py::test_progress_steps_through_chart_and_calendar_dates`

### personal-grid

Open personal items in a responsive result grid or list

- Library · current · [components/library_cards.html:21](../app/frontend/templates/components/library_cards.html#L21)
- **Inputs** Collection, items, archive flag, suffix and optional group heading
- **Variants** Programs, Workouts or Exercises
- **States** Active, published or archived
- **Constraints** Use the private detail route and preserve search.
- **Alternatives** Saved grid opens publications.
- **Example** [programs/list.html:15](../app/frontend/templates/programs/list.html#L15)
- No live example
- **Consumers** [exercises/list.html:18](../app/frontend/templates/exercises/list.html#L18), [programs/list.html:15](../app/frontend/templates/programs/list.html#L15), [workouts/list.html:11](../app/frontend/templates/workouts/list.html#L11)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### personal-program-card

Identify personal Program status and guidance

- Library · current · [components/library_cards.html:52](../app/frontend/templates/components/library_cards.html#L52)
- **Inputs** Program, archive flag, query suffix and publication state
- **Variants** Created or catalog copy
- **States** Following, published, withdrawn, stopped or completed
- **Constraints** Show matching descriptions only for search.
- **Alternatives** Listing card uses the published snapshot.
- **Example** [components/library_cards.html:31](../app/frontend/templates/components/library_cards.html#L31)
- No live example
- **Consumers** [components/library_cards.html:31](../app/frontend/templates/components/library_cards.html#L31)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### personal-program-facts

Summarize workload on a personal Program copy

- Dashboard and Library · current · [programs/_facts.html:1](../app/frontend/templates/programs/_facts.html#L1)
- **Inputs** Program and applicable Workouts
- **Variants** Official guidance or personal duration
- **States** Available or archived
- **Constraints** Count the Workouts in this copy.
- **Alternatives** Program facts describe a public snapshot.
- **Example** [home/_program.html:30](../app/frontend/templates/home/_program.html#L30)
- No live example
- **Consumers** [components/library_cards.html:77](../app/frontend/templates/components/library_cards.html#L77), [home/_program.html:30](../app/frontend/templates/home/_program.html#L30)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### personal-schedule

Assign Regular Workouts to weekdays in a private Personal schedule

- home/_schedule.html · current · [home/_schedule.html:6](../app/frontend/templates/home/_schedule.html#L6)
- **Inputs** Program, Regular placements, weekdays and return path
- **Variants** Program privacy notice or Program name
- **States** Flexible, assigned, changed or cleared
- **Constraints** Preserve rotation. Reset unsaved changes on reopen.
- **Alternatives** Supplementary schedules track a placement independently.
- **Example** [home/_choices.html:93](../app/frontend/templates/home/_choices.html#L93)
- No live example
- **Consumers** [home/_choices.html:93](../app/frontend/templates/home/_choices.html#L93), [programs/_preferences.html:93](../app/frontend/templates/programs/_preferences.html#L93)
- **Verify** `e2e/test_access_and_dashboard.py::test_featured_workout_and_current_schedule`

### personal-schedule-controls

Reopen the saved Personal schedule and focus the chosen weekday

- static/schedule.js · current · [static/schedule.js:1](../app/frontend/static/schedule.js#L1)
- **Inputs** Schedule launcher and optional weekday
- **Variants** Link, Program button or weekly hash
- **States** Closed, opened or dismissed
- **Constraints** Preserve browser navigation for modified links.
- **Alternatives** Program-preferences handles other settings.
- **Example** [static/schedule.js:22](../app/frontend/static/schedule.js#L22)
- No live example
- **Consumers** [static/schedule.js:22](../app/frontend/static/schedule.js#L22)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### picker-heading

Name a picker and cancel without submitting

- Planning · picker_heading() in components/picker.html · current · [components/picker.html:51](../app/frontend/templates/components/picker.html#L51)
- **Inputs** Title and stage
- **Variants** Selection, templates or preview
- **States** List or preview visible
- **Constraints** Use picker-search-controls for dismissal.
- **Alternatives** Input dialogs collect a scalar.
- **Example** [components/draft_picker.html:9](../app/frontend/templates/components/draft_picker.html#L9)
- No live example
- **Consumers** [components/draft_picker.html:9](../app/frontend/templates/components/draft_picker.html#L9), [components/template_picker.html:15](../app/frontend/templates/components/template_picker.html#L15), [components/template_picker.html:41](../app/frontend/templates/components/template_picker.html#L41)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### picker-result

Show one selectable result with title, art, attribution and detail

- Planning · picker_result() in components/picker.html · current · [components/picker.html:7](../app/frontend/templates/components/picker.html#L7)
- **Inputs** Mode, stable identity, name, cover 0–5, counts and source facts
- **Variants** Selection prototype cloned by picker-row or Program and Workout template preview
- **States** Available, filtered, selected, deselected
- **Constraints** Populate names as text. Use picker-row for dynamic results and keep the preview prefix for templates.
- **Alternatives** Catalog cards navigate away from the draft.
- **Example** [components/draft_picker.html:25](../app/frontend/templates/components/draft_picker.html#L25)
- No live example
- **Consumers** [components/draft_picker.html:25](../app/frontend/templates/components/draft_picker.html#L25), [components/template_picker.html:23](../app/frontend/templates/components/template_picker.html#L23), [components/template_picker.html:26](../app/frontend/templates/components/template_picker.html#L26), [components/template_picker.html:31](../app/frontend/templates/components/template_picker.html#L31), [components/template_picker.html:33](../app/frontend/templates/components/template_picker.html#L33)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### picker-row

Choose a dynamic result in a search-and-select picker

- Planning · draftPicker() in static/draft-picker.js · current · [static/draft-picker.js:32](../app/frontend/static/draft-picker.js#L32)
- **Inputs** Kind, loader, append callback and single flag. Supply key, item, name, detail and image per row.
- **Variants** Single immediate or ordered multiple selection
- **States** Searching, no matches, Show more, failure with Retry, selected ordinal (aria-pressed), deselected plus and disabled Add
- **Constraints** Clone picker-result for each row and key selections by identity across pages.
- **Alternatives** Template-selection previews before replacing.
- **Example** [static/workout-draft.js:267](../app/frontend/static/workout-draft.js#L267)
- [Local gallery](http://127.0.0.1:8023/#picker-row) · [Scenario](gallery/picker-row.html) · Populated, Empty, Loading, Retry, Success
- **Consumers** [static/program-draft.js:253](../app/frontend/static/program-draft.js#L253), [static/workout-draft.js:267](../app/frontend/static/workout-draft.js#L267)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### picker-search

Search Library or Discover in a draft

- Planning · picker_search() in components/picker.html · current · [components/picker.html:74](../app/frontend/templates/components/picker.html#L74)
- **Inputs** Collection name and template flag
- **Variants** Search items or templates
- **States** Query empty or entered
- **Constraints** Keep the query separate from the chosen value.
- **Alternatives** Library search navigates to another address.
- **Example** [components/draft_picker.html:10](../app/frontend/templates/components/draft_picker.html#L10)
- No live example
- **Consumers** [components/draft_picker.html:10](../app/frontend/templates/components/draft_picker.html#L10), [components/template_picker.html:19](../app/frontend/templates/components/template_picker.html#L19)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### picker-search-controls

Change source, Exercise scope or query and cancel a picker

- Planning · pickerSearch() in static/draft-picker.js · current · [static/draft-picker.js:1](../app/frontend/static/draft-picker.js#L1)
- **Inputs** Dialog, initial source and refresh callback
- **Variants** Library or Discover, optional Exercise scopes
- **States** Pressed, inactive, typing or cancelled
- **Constraints** Read values from picker-search. Never submit the editor.
- **Alternatives** Collection filters change the URL.
- **Example** [static/preview.js:297](../app/frontend/static/preview.js#L297)
- No live example
- **Consumers** [static/draft-picker.js:34](../app/frontend/static/draft-picker.js#L34), [static/preview.js:297](../app/frontend/static/preview.js#L297), [static/preview.js:306](../app/frontend/static/preview.js#L306)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### placement-fields

Assign a Workout role and reminder interval in a Program draft

- Planning editor · current · [components/editor_fields.html:55](../app/frontend/templates/components/editor_fields.html#L55)
- **Inputs** Role and days populated on clone
- **Variants** Regular or Supplementary
- **States** Manual or repeated reminder
- **Constraints** Only show the interval for Supplementary Workouts.
- **Alternatives** Choice group shows both roles in a Workout.
- **Example** [components/program_editor.html:89](../app/frontend/templates/components/program_editor.html#L89)
- No live example
- **Consumers** [components/program_editor.html:89](../app/frontend/templates/components/program_editor.html#L89)
- **Verify** `e2e/test_ui_regressions.py::test_shared_field_spacing`

### placement-list

Refresh the ordered Workout disclosures and archive warning

- Program planning · current · [static/program-draft.js:92](../app/frontend/static/program-draft.js#L92)
- **Inputs** Draft rows and expansion state
- **Variants** Existing, copied or nested
- **States** Expanded, collapsed, removed or restored
- **Constraints** Only nested choices open the child editor.
- **Alternatives** Workout list renders Exercise positions.
- **Example** [static/program-draft.js:19](../app/frontend/static/program-draft.js#L19)
- No live example
- **Consumers** [static/program-draft.js:19](../app/frontend/static/program-draft.js#L19), [static/program-draft.js:127](../app/frontend/static/program-draft.js#L127), [static/program-draft.js:145](../app/frontend/static/program-draft.js#L145), [static/program-draft.js:150](../app/frontend/static/program-draft.js#L150), [static/program-draft.js:213](../app/frontend/static/program-draft.js#L213), [static/program-draft.js:256](../app/frontend/static/program-draft.js#L256), [static/program-draft.js:291](../app/frontend/static/program-draft.js#L291), [static/program-draft.js:298](../app/frontend/static/program-draft.js#L298)
- **Verify** `e2e/test_program_edit.py::test_program_rotation_and_schedule`

### placement-order

Reorder, remove or restore a scheduled Workout placement

- Program planning · current · [static/program-draft.js:122](../app/frontend/static/program-draft.js#L122)
- **Inputs** Current row, index and list
- **Variants** Move or undo removal
- **States** First, last, removed or restored
- **Constraints** Undo preserves reassigned days.
- **Alternatives** Draft order supplies buttons without changing rows.
- **Example** [static/program-draft.js:113](../app/frontend/static/program-draft.js#L113)
- No live example
- **Consumers** [static/program-draft.js:113](../app/frontend/static/program-draft.js#L113)
- **Verify** `e2e/test_program_edit.py::test_program_rotation_and_schedule`

### placement-role

Explain placement roles and reveal reminder fields

- Program planning · current · [static/program-draft.js:154](../app/frontend/static/program-draft.js#L154)
- **Inputs** Role and interval
- **Variants** Regular or Supplementary
- **States** In rotation, manual or repeating
- **Constraints** Existing reminders stay on the saved Workout.
- **Alternatives** Draft rotation handles weekday choices.
- **Example** [static/program-draft.js:114](../app/frontend/static/program-draft.js#L114)
- No live example
- **Consumers** [static/program-draft.js:114](../app/frontend/static/program-draft.js#L114)
- **Verify** `e2e/test_program_edit.py::test_program_rotation_and_schedule`

### placement-template

Display the cover, number, role and edit controls of one Workout placement

- Program planning · current · [components/program_editor.html:72](../app/frontend/templates/components/program_editor.html#L72)
- **Inputs** Placement fields, draft order and versioned Program renderer
- **Variants** Regular or Supplementary
- **States** Collapsed, expanded or editable
- **Constraints** Keep movement controls outside the disclosure.
- **Alternatives** Workout positions contain Exercise choices instead.
- **Example** [programs/new.html:6](../app/frontend/templates/programs/new.html#L6)
- No live example
- **Consumers** [programs/new.html:6](../app/frontend/templates/programs/new.html#L6)
- **Verify** `e2e/test_program_edit.py::test_program_rotation_and_schedule`

### plan-breadcrumb

Trace the Workout editor back through its Program

- Library · current · [components/collections.html:79](../app/frontend/templates/components/collections.html#L79)
- **Inputs** Program, label, parent URL and suffix
- **Variants** Nested or standalone Workout
- **States** New, editing or archived parent
- **Constraints** Use the Program archive status to choose the parent list.
- **Alternatives** Use breadcrumbs for other paths.
- **Example** [components/workout_editor.html:10](../app/frontend/templates/components/workout_editor.html#L10)
- No live example
- **Consumers** [components/workout_editor.html:10](../app/frontend/templates/components/workout_editor.html#L10)
- **Verify** `e2e/test_library_navigation.py::test_workout_editor_breadcrumb_keeps_template_reachable`

### plan-close

Dismiss assignment without saving

- plans.css · current · [plans.css:227](../app/frontend/plans.css#L227)
- **Inputs** Dialog cancel button and icon
- **Variants** Circular action
- **States** Ready or hovered
- **Constraints** Supply an accessible name.
- **Alternatives** Sheet-heading includes its own close button.
- **Example** [workouts/_details.html:119](../app/frontend/templates/workouts/_details.html#L119)
- No live example
- **Consumers** [workouts/_details.html:119](../app/frontend/templates/workouts/_details.html#L119)
- **Verify** `e2e/test_program_controls.py::test_program_propagation`

### plan-flag

Identify a next placement or Exercise position

- plans.css · current · [plans.css:267](../app/frontend/plans.css#L267)
- **Inputs** Short text
- **Variants** Inline or stacked
- **States** Next, position or preferred
- **Constraints** Keep short and noninteractive.
- **Alternatives** Run-status identifies a Program week.
- **Example** [programs/_details.html:166](../app/frontend/templates/programs/_details.html#L166)
- No live example
- **Consumers** [programs/_details.html:166](../app/frontend/templates/programs/_details.html#L166), [workouts/_positions.html:103](../app/frontend/templates/workouts/_positions.html#L103), [workouts/next_targets.html:9](../app/frontend/templates/workouts/next_targets.html#L9)
- **Verify** `e2e/test_program_controls.py::test_program_propagation`

### plan-history

Arrange searchable plan results with a chart return link

- Progress · current · [progress/_programs.html:75](../app/frontend/templates/progress/_programs.html#L75)
- **Inputs** Training weeks or Workout attempts
- **Variants** Program or Workout
- **States** Targeted or hidden
- **Constraints** Retain horizontal scrolling on small screens.
- **Alternatives** Exercise table expands individual efforts.
- **Example** [progress/_programs.html:75](../app/frontend/templates/progress/_programs.html#L75)
- No live example
- **Consumers** [progress/_programs.html:75](../app/frontend/templates/progress/_programs.html#L75), [progress/_workouts.html:63](../app/frontend/templates/progress/_workouts.html#L63)
- **Verify** `e2e/test_progress_workout_journey.py::test_progress_chart_and_table_keep_the_return_path`

### plan-link

Link to a related planning action

- plans.css · current · [plans.css:47](../app/frontend/plans.css#L47)
- **Inputs** Native anchor or button with icon and label
- **Variants** Navigation or dialog launch, including Add alternative in standalone and nested Workout drafts. Use data-add to emphasize creation or next targets. Use data-size compact for secondary actions, mobile for paired actions at 600px or below, narrow for short actions beside a heading at 430px or below.
- **States** Enabled, disabled or hovered
- **Constraints** Use a native link for destinations.
- **Alternatives** Use primary-action for form submission.
- **Example** [programs/_details.html:227](../app/frontend/templates/programs/_details.html#L227)
- No live example
- **Consumers** [components/collections.html:65](../app/frontend/templates/components/collections.html#L65), [components/collections.html:69](../app/frontend/templates/components/collections.html#L69), [components/program_editor.html:90](../app/frontend/templates/components/program_editor.html#L90), [components/workout_editor.html:15](../app/frontend/templates/components/workout_editor.html#L15), [exercises/_preview.html:29](../app/frontend/templates/exercises/_preview.html#L29), [programs/_details.html:227](../app/frontend/templates/programs/_details.html#L227), [programs/_details.html:234](../app/frontend/templates/programs/_details.html#L234), [programs/_details.html:289](../app/frontend/templates/programs/_details.html#L289), [programs/_preferences.html:64](../app/frontend/templates/programs/_preferences.html#L64), [sessions/_exercise.html:221](../app/frontend/templates/sessions/_exercise.html#L221), [sessions/_exercise.html:236](../app/frontend/templates/sessions/_exercise.html#L236), [sessions/_exercise.html:268](../app/frontend/templates/sessions/_exercise.html#L268), [workouts/_details.html:176](../app/frontend/templates/workouts/_details.html#L176), [workouts/_positions.html:16](../app/frontend/templates/workouts/_positions.html#L16), [workouts/_positions.html:23](../app/frontend/templates/workouts/_positions.html#L23), [workouts/_positions.html:27](../app/frontend/templates/workouts/_positions.html#L27), [static/workout-draft.js:46](../app/frontend/static/workout-draft.js#L46)
- **Verify** `e2e/test_program_controls.py::test_program_propagation`

### plan-totals

Compare aggregate Workout and Program measures

- Progress · current · [progress/_plan_totals.html:4](../app/frontend/templates/progress/_plan_totals.html#L4)
- **Inputs** Recorded totals, available metrics and changes
- **Variants** Workout or Program
- **States** Up to four primary measures
- **Constraints** Use elapsed display for time and retain precision for other totals.
- **Alternatives** Overview cards include sparklines.
- **Example** [progress/_programs.html:49](../app/frontend/templates/progress/_programs.html#L49)
- No live example
- **Consumers** [progress/_programs.html:49](../app/frontend/templates/progress/_programs.html#L49), [progress/_workouts.html:33](../app/frontend/templates/progress/_workouts.html#L33)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### plot-guides

Read equal intervals and scale labels

- Progress · current · [progress/_frequency_chart.html:31](../app/frontend/templates/progress/_frequency_chart.html#L31)
- **Inputs** Ticks, span and left inset
- **Variants** Line or bar chart
- **States** Compact or full size
- **Constraints** Distribute the supplied ticks evenly.
- **Alternatives** Attempt dates label horizontal positions.
- **Example** [progress/_controls.html:249](../app/frontend/templates/progress/_controls.html#L249)
- No live example
- **Consumers** [progress/_controls.html:249](../app/frontend/templates/progress/_controls.html#L249), [progress/_periods.html:36](../app/frontend/templates/progress/_periods.html#L36)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### plot-hint

Explain chart legends and selection

- Progress · current · [progress/_plan_chart.html:1](../app/frontend/templates/progress/_plan_chart.html#L1)
- **Inputs** Tab, records and prescription changes
- **Variants** Point, bar, star or diamond
- **States** With or without measurement help
- **Constraints** Limit the volume explanation to plan volume.
- **Alternatives** Measure menu changes the series.
- **Example** [progress/_exercise.html:178](../app/frontend/templates/progress/_exercise.html#L178)
- No live example
- **Consumers** [progress/_exercise.html:178](../app/frontend/templates/progress/_exercise.html#L178), [progress/_overview.html:39](../app/frontend/templates/progress/_overview.html#L39), [progress/_programs.html:67](../app/frontend/templates/progress/_programs.html#L67), [progress/_workouts.html:50](../app/frontend/templates/progress/_workouts.html#L50)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### plot-target

Select a chart column even at zero

- Progress · current · [progress/_frequency_chart.html:14](../app/frontend/templates/progress/_frequency_chart.html#L14)
- **Inputs** Center and numeric stride
- **Variants** Bar or point
- **States** Active or idle
- **Constraints** Bound the width and keep selection clear of the date.
- **Alternatives** Calendar cells select a day.
- **Example** [progress/_frequency_chart.html:57](../app/frontend/templates/progress/_frequency_chart.html#L57)
- No live example
- **Consumers** [progress/_controls.html:243](../app/frontend/templates/progress/_controls.html#L243), [progress/_frequency_chart.html:57](../app/frontend/templates/progress/_frequency_chart.html#L57)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### preference-fields

Choose session goal, weight increment and hold timer cues

- components/preferences.html · current · [components/preferences.html:1](../app/frontend/templates/components/preferences.html#L1)
- **Inputs** User, field, submitted hold values and goal error
- **Variants** All compact, goal, weight or hold
- **States** Saved, edited, rejected
- **Constraints** Use account-specific ids for the combined form.
- **Alternatives** select-field for an unrelated choice.
- **Example** [_account.html:103](../app/frontend/templates/_account.html#L103)
- No live example
- **Consumers** [_account.html:103](../app/frontend/templates/_account.html#L103), [_hold_preferences.html:11](../app/frontend/templates/_hold_preferences.html#L11), [_weight_step.html:11](../app/frontend/templates/_weight_step.html#L11), [components/preferences.html:43](../app/frontend/templates/components/preferences.html#L43)
- **Verify** `e2e/test_weekly_goal.py::test_account_keyboard_and_saved_values`

### preference-link

Open a Program setting with its current value

- programs/_preferences.html · current · [programs/_preferences.html:49](../app/frontend/templates/programs/_preferences.html#L49)
- **Inputs** Dialog key, icon, title and value
- **Variants** Recovery, Equipment or Progression
- **States** Disabled before enhancement, then enabled
- **Constraints** Use saved summaries only.
- **Alternatives** Plan-link navigates without a value.
- **Example** [programs/_preferences.html:97](../app/frontend/templates/programs/_preferences.html#L97)
- No live example
- **Consumers** [programs/_preferences.html:97](../app/frontend/templates/programs/_preferences.html#L97), [programs/_preferences.html:99](../app/frontend/templates/programs/_preferences.html#L99), [programs/_preferences.html:101](../app/frontend/templates/programs/_preferences.html#L101)
- **Verify** `e2e/test_program_controls.py::test_program_propagation`

### preference-list

Group personal Program settings

- programs/_preferences.html · current · [programs/_preferences.html:95](../app/frontend/templates/programs/_preferences.html#L95)
- **Inputs** Availability and saved values
- **Variants** Row or column
- **States** Editable or equipment only
- **Constraints** Keep weekly scheduling separate.
- **Alternatives** Preference-link opens one setting.
- **Example** [programs/_preferences.html:95](../app/frontend/templates/programs/_preferences.html#L95)
- No live example
- **Consumers** [programs/_preferences.html:95](../app/frontend/templates/programs/_preferences.html#L95)
- **Verify** `e2e/test_program_controls.py::test_program_preferences`

### preference-save

Save a Program preference once

- programs/_preferences.html · current · [programs/_preferences.html:1](../app/frontend/templates/programs/_preferences.html#L1)
- **Inputs** Submit label
- **Variants** Setup or progression
- **States** Available, busy or restored
- **Constraints** Use action with a live saving status in the POST form.
- **Alternatives** Input-dialog owns the Recovery submission.
- **Example** [programs/_equipment.html:103](../app/frontend/templates/programs/_equipment.html#L103)
- No live example
- **Consumers** [programs/_equipment.html:103](../app/frontend/templates/programs/_equipment.html#L103), [programs/_preferences.html:45](../app/frontend/templates/programs/_preferences.html#L45)
- **Verify** `e2e/test_program_controls.py::test_program_preferences`

### preference-sheet

Dismiss a Program preference or submit its form

- programs/_preferences.html · current · [programs/_preferences.html:9](../app/frontend/templates/programs/_preferences.html#L9)
- **Inputs** Equipment or progression key and title
- **Variants** Equipment uses the default sheet width for coverage. Progression uses data-compact for a shorter line length in notes.
- **States** Closed or modal
- **Constraints** Use sheet-heading and no custom caller content.
- **Alternatives** Input-dialog is for one-line entry.
- **Example** [programs/_preferences.html:107](../app/frontend/templates/programs/_preferences.html#L107)
- No live example
- **Consumers** [programs/_preferences.html:107](../app/frontend/templates/programs/_preferences.html#L107), [programs/_preferences.html:109](../app/frontend/templates/programs/_preferences.html#L109)
- **Verify** `e2e/test_program_controls.py::test_program_preferences`

### preference-toast

Announce a successful preferences save

- base.css · current · [base.css:912](../app/frontend/base.css#L912)
- **Inputs** Server message
- **Variants** Polite live region
- **States** Empty, visible, cleared
- **Constraints** Keep above the mobile dock.
- **Alternatives** Use feedback for a rejected save.
- **Example** [components/shell.html:17](../app/frontend/templates/components/shell.html#L17)
- No live example
- **Consumers** [components/shell.html:17](../app/frontend/templates/components/shell.html#L17)
- **Verify** `e2e/test_weekly_goal.py::test_account_keyboard_and_saved_values`

### prescription-change

Explain changes from the preceding prescription

- Progress · current · [progress/_workouts.html:130](../app/frontend/templates/progress/_workouts.html#L130)
- **Inputs** Change summary and previous finish date
- **Variants** First, changed or unchanged
- **States** Visible in table and selected attempt
- **Constraints** Compare with qualifying history outside the filter too.
- **Alternatives** Comparison tag describes performance.
- **Example** [progress/_workouts.html:130](../app/frontend/templates/progress/_workouts.html#L130)
- No live example
- **Consumers** [progress/_workouts.html:130](../app/frontend/templates/progress/_workouts.html#L130)
- **Verify** `e2e/test_progress_workout_journey.py::test_workout_progress_switches_metric_and_links_finished_attempts`

### prescription-editor

Add or change a prescribed Exercise

- workouts/_prescribe.html · current · [workouts/_prescribe.html:47](../app/frontend/templates/workouts/_prescribe.html#L47)
- **Inputs** Workout, draft values, errors and current selection
- **Variants** Add, alternative, edit or Plank conversion
- **States** Empty, selected, rejected or submitting
- **Constraints** Preserve the edit identity and private creation return path.
- **Alternatives** Workout form edits a whole draft.
- **Example** [workouts/detail.html:35](../app/frontend/templates/workouts/detail.html#L35)
- No live example
- **Consumers** [workouts/detail.html:35](../app/frontend/templates/workouts/detail.html#L35)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### preview-banner

Display the cover on a shared Program or Workout

- Library and Discover · current · [components/preview_banner.html:1](../app/frontend/templates/components/preview_banner.html#L1)
- **Inputs** Listing, title and Workout flag
- **Variants** Workout overlays credit and bookmark
- **States** Page or dialog
- **Constraints** Bound the cover index to 0–5.
- **Alternatives** Workout-cover describes a draft or review.
- **Example** [programs/_preview_summary.html:5](../app/frontend/templates/programs/_preview_summary.html#L5)
- No live example
- **Consumers** [programs/_preview_summary.html:5](../app/frontend/templates/programs/_preview_summary.html#L5), [workouts/_preview.html:7](../app/frontend/templates/workouts/_preview.html#L7)
- **Verify** `e2e/test_catalog_journeys.py::test_follow_restore_and_start_a_catalog_program_on_mobile_and_desktop`

### preview-bookmark

Save a listing or remove it from its preview

- Library and Discover · current · [components/bookmark.html:1](../app/frontend/templates/components/bookmark.html#L1)
- **Inputs** Kind, ID, saved state, suffix and native return
- **Variants** Native Saved return or synchronized dialog
- **States** Saved or unsaved
- **Constraints** Submit the listing ID.
- **Alternatives** Remove-bookmark acts on Saved cards.
- **Example** [programs/_preview_summary.html:8](../app/frontend/templates/programs/_preview_summary.html#L8)
- No live example
- **Consumers** [components/preview_banner.html:12](../app/frontend/templates/components/preview_banner.html#L12), [exercises/_preview.html:111](../app/frontend/templates/exercises/_preview.html#L111), [programs/_preview_summary.html:8](../app/frontend/templates/programs/_preview_summary.html#L8)
- **Verify** `e2e/test_preview.py::test_bookmark_round_trip`

### preview-credit

Identify a publication by source, author and revision

- Library and Discover · current · [components/preview_banner.html:19](../app/frontend/templates/components/preview_banner.html#L19)
- **Inputs** Kind, Community flag, public name, revision
- **Variants** Exercise byline, Program text or Workout badge. Grid cards share credit alignment with previews. List resets the badge to inline text.
- **States** Official or Community
- **Constraints** Use public credit only.
- **Alternatives** Tile credit is abbreviated.
- **Example** [programs/_preview_summary.html:7](../app/frontend/templates/programs/_preview_summary.html#L7)
- No live example
- **Consumers** [components/preview_banner.html:9](../app/frontend/templates/components/preview_banner.html#L9), [exercises/_preview.html:101](../app/frontend/templates/exercises/_preview.html#L101), [programs/_preview_summary.html:7](../app/frontend/templates/programs/_preview_summary.html#L7)
- **Verify** `e2e/test_workout_publication.py::test_publish_workout_variation_on_phone`

### preview-dialog

Mount the shared preview dialog and load its behavior

- Library and Discover · current · [components/preview.html:1](../app/frontend/templates/components/preview.html#L1)
- **Inputs** Versioned preview asset
- **Variants** Empty host for result lists, editors and detail views
- **States** Closed or opened after fetch
- **Constraints** Include once.
- **Alternatives** Choice-sheet serves fixed content.
- **Example** [components/library_cards.html:125](../app/frontend/templates/components/library_cards.html#L125)
- No live example
- **Consumers** [components/library_cards.html:125](../app/frontend/templates/components/library_cards.html#L125), [workouts/_details.html:287](../app/frontend/templates/workouts/_details.html#L287)
- **Verify** `e2e/test_catalog_journeys.py::test_nested_program_return`

### preview-host

Provide a dialog target for saved results

- Library · current · [components/library_cards.html:124](../app/frontend/templates/components/library_cards.html#L124)
- **Inputs** Shared preview partial
- **Variants** Library host
- **States** Closed until requested
- **Constraints** Include once outside the grid.
- **Alternatives** Private items use detail pages.
- **Example** [workouts/saved.html:16](../app/frontend/templates/workouts/saved.html#L16)
- No live example
- **Consumers** [components/discovery.html:128](../app/frontend/templates/components/discovery.html#L128), [components/preview_sheet.html:67](../app/frontend/templates/components/preview_sheet.html#L67), [exercises/collection.html:16](../app/frontend/templates/exercises/collection.html#L16), [programs/new.html:13](../app/frontend/templates/programs/new.html#L13), [programs/published.html:15](../app/frontend/templates/programs/published.html#L15), [programs/saved.html:22](../app/frontend/templates/programs/saved.html#L22), [workouts/new.html:18](../app/frontend/templates/workouts/new.html#L18), [workouts/published.html:15](../app/frontend/templates/workouts/published.html#L15), [workouts/saved.html:16](../app/frontend/templates/workouts/saved.html#L16)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### preview-muscles

Inspect muscle focus across Workout alternatives

- Library and Discover · current · [workouts/_preview_muscles.html:3](../app/frontend/templates/workouts/_preview_muscles.html#L3)
- **Inputs** Workout, muscle colors and role names
- **Variants** Overview or sequence disclosure
- **States** Absent, collapsed or expanded
- **Constraints** Include every alternative.
- **Alternatives** Exercise-anatomy describes a single movement.
- **Example** [programs/_preview_workouts.html:49](../app/frontend/templates/programs/_preview_workouts.html#L49)
- No live example
- **Consumers** [programs/_preview_workouts.html:49](../app/frontend/templates/programs/_preview_workouts.html#L49), [workouts/_preview.html:20](../app/frontend/templates/workouts/_preview.html#L20)
- **Verify** `e2e/test_workout_publication.py::test_program_preview_alternatives`

### preview-navigation

Open fetched previews and restore history, focus and scroll

- Library and Discover · current · [static/preview.js:1](../app/frontend/static/preview.js#L1)
- **Inputs** Preview links, dialog, browser history and response
- **Variants** Direct links, nested Exercise and draft picker
- **States** Loading, open, Back, Forward, failed or aborted
- **Constraints** Fall back to the address on failure.
- **Alternatives** Preserve a draft on failure. Bookmark-sync handles POST responses.
- **Example** [static/preview.js:126](../app/frontend/static/preview.js#L126)
- No live example
- **Consumers** [static/preview.js:126](../app/frontend/static/preview.js#L126)
- **Verify** `e2e/test_catalog_journeys.py::test_nested_program_return`

### preview-position

Compare numbered Exercise choices and inspect guidance

- Library and Discover · current · [workouts/_preview_position.html:3](../app/frontend/templates/workouts/_preview_position.html#L3)
- **Inputs** Position, ID prefix, choices and review mode
- **Variants** Linked preview or expanded review
- **States** Single, repeated, alternatives or missing Exercise
- **Constraints** Preserve positions and notes.
- **Alternatives** Preview-targets formats effort only.
- **Example** [programs/_preview_workouts.html:54](../app/frontend/templates/programs/_preview_workouts.html#L54)
- No live example
- **Consumers** [programs/_preview_workouts.html:54](../app/frontend/templates/programs/_preview_workouts.html#L54), [workouts/_preview.html:25](../app/frontend/templates/workouts/_preview.html#L25), [workouts/_publication.html:61](../app/frontend/templates/workouts/_publication.html#L61), [workouts/_template.html:18](../app/frontend/templates/workouts/_template.html#L18)
- **Verify** `e2e/test_workout_publication.py::test_workout_preview_alternatives`

### preview-return

Return to a filtered Discover collection

- Library and Discover · current · [components/preview_sheet.html:70](../app/frontend/templates/components/preview_sheet.html#L70)
- **Inputs** Kind, title and results URL
- **Variants** Workout adds a compact return link
- **States** Direct or in a dialog
- **Constraints** Preserve the query.
- **Alternatives** Use collection-heading for Library.
- **Example** [components/preview_sheet.html:42](../app/frontend/templates/components/preview_sheet.html#L42)
- No live example
- **Consumers** [components/preview_sheet.html:42](../app/frontend/templates/components/preview_sheet.html#L42)
- **Verify** `e2e/test_catalog_journeys.py::test_discover_source_bookmark_and_position`

### preview-sequence

Expand Workouts grouped by role or in draft order

- Library and Discover · current · [programs/_preview_workouts.html:9](../app/frontend/templates/programs/_preview_workouts.html#L9)
- **Inputs** Snapshot, preserve order and review flags
- **Variants** Regular and Supplementary Workouts
- **States** Collapsed, reviewing or template
- **Constraints** Prefix position IDs by role and order.
- **Alternatives** Preview-position describes a single choice group.
- **Example** [programs/_template.html:34](../app/frontend/templates/programs/_template.html#L34)
- No live example
- **Consumers** [programs/_preview.html:22](../app/frontend/templates/programs/_preview.html#L22), [programs/_publication.html:43](../app/frontend/templates/programs/_publication.html#L43), [programs/_template.html:34](../app/frontend/templates/programs/_template.html#L34)
- **Verify** `e2e/test_workout_publication.py::test_program_preview_alternatives`

### preview-sheet

Read a catalog item directly or inside a dialog

- Library and Discover · current · [components/preview_sheet.html:1](../app/frontend/templates/components/preview_sheet.html#L1)
- **Inputs** Kind, name, optional bookmark suppression and matching route context
- **Variants** Exercise article, Program sequence or independent Workout
- **States** Private, shared, nested or direct
- **Constraints** Compose only the named summaries and actions.
- **Alternatives** Choice sheets handle single decisions.
- **Example** [exercises/detail.html:21](../app/frontend/templates/exercises/detail.html#L21)
- No live example
- **Consumers** [exercises/detail.html:21](../app/frontend/templates/exercises/detail.html#L21), [programs/preview.html:11](../app/frontend/templates/programs/preview.html#L11), [workouts/publication.html:13](../app/frontend/templates/workouts/publication.html#L13)
- **Verify** `e2e/test_preview.py::test_preview_propagation`

### preview-targets

Read sets, effort units and rest for a published Exercise

- Library and Discover · current · [workouts/_targets.html:2](../app/frontend/templates/workouts/_targets.html#L2)
- **Inputs** Prescription and Exercise
- **Variants** Strength repetitions, timed work or cardio
- **States** Targets, rest only or guidance fallback
- **Constraints** Preserve the prescribed unit.
- **Alternatives** Preview-position holds notes and equipment.
- **Example** [workouts/_preview_position.html:40](../app/frontend/templates/workouts/_preview_position.html#L40)
- No live example
- **Consumers** [workouts/_preview_position.html:40](../app/frontend/templates/workouts/_preview_position.html#L40)
- **Verify** `e2e/test_workout_publication.py::test_tendon_discovery`

### preview-title

Name the current preview for readers and keyboards

- Library and Discover · current · [components/preview_title.html:1](../app/frontend/templates/components/preview_title.html#L1)
- **Inputs** Item name and location
- **Variants** Cover, dialog, shared or private Exercise
- **States** Direct heading or dialog label
- **Constraints** One visible level-one subject.
- **Alternatives** Collection-heading identifies the section.
- **Example** [components/preview_sheet.html:31](../app/frontend/templates/components/preview_sheet.html#L31)
- No live example
- **Consumers** [components/preview_banner.html:15](../app/frontend/templates/components/preview_banner.html#L15), [components/preview_sheet.html:31](../app/frontend/templates/components/preview_sheet.html#L31), [components/preview_sheet.html:34](../app/frontend/templates/components/preview_sheet.html#L34)
- **Verify** `e2e/test_preview.py::test_preview_propagation`

### primary-action

Emphasize the primary action · submit, save, follow a link or open a disclosure

- Shared CSS · .btn-primary · current · [base.css:153](../app/frontend/base.css#L153)
- **Inputs** Native button, anchor or summary, visible label, optional SVG
- **Variants** Use data-timer-action for tinted Cardio Start and Stop. Use data-log for the sticky Log action and data-correction for full-width review actions. Use data-conflict for named Resume, data-guide for guide footer links, data-done for the centered Done link after Finish. data-schedule-action for Save, Reset, Defer and Start visit, data-recommend for publication advice, data-reminder-start for the compact play icon, data-training for a featured lead start or active cover, data-availability for the full-width Resume link, data-target-action for the sticky review footer, data-start for full-width starts and data-prescribe for a responsive Exercise submit. Button, [landing sign-in](../app/frontend/templates/home/landing.html#L18) via sign-in, link or disclosure summary in [Create](../app/frontend/templates/components/create.html#L5) and [Exercise Progress](../app/frontend/templates/progress/_exercise.html#L112) with [hidden marker](../app/frontend/base.css#L929-L930)
- **States** Rest, focus, hover, pressed, open or closed disclosure, disabled button, reduced motion
- **Constraints** Use native disabled on buttons only. Keep the label visible.
- **Alternatives** Secondary action .btn-ghost or .btn-ghost-accent (secondary-action)
- **Example** [components/shell.html:23](../app/frontend/templates/components/shell.html#L23)
- [Local gallery](http://127.0.0.1:8023/#primary-action) · [Scenario](gallery/primary-action.html) · Ready, Disabled, Busy
- **Consumers** [components/choice_sheet.html:63](../app/frontend/templates/components/choice_sheet.html#L63), [components/collections.html:53](../app/frontend/templates/components/collections.html#L53), [components/collections.html:124](../app/frontend/templates/components/collections.html#L124), [components/collections.html:134](../app/frontend/templates/components/collections.html#L134), [components/collections.html:145](../app/frontend/templates/components/collections.html#L145), [components/create.html:5](../app/frontend/templates/components/create.html#L5), [components/discovery.html:66](../app/frontend/templates/components/discovery.html#L66), [components/draft_actions.html:30](../app/frontend/templates/components/draft_actions.html#L30), [components/draft_actions.html:45](../app/frontend/templates/components/draft_actions.html#L45), [components/draft_actions.html:95](../app/frontend/templates/components/draft_actions.html#L95), [components/draft_picker.html:29](../app/frontend/templates/components/draft_picker.html#L29), [components/forms.html:13](../app/frontend/templates/components/forms.html#L13), [components/library_cards.html:104](../app/frontend/templates/components/library_cards.html#L104), [components/picker.html:94](../app/frontend/templates/components/picker.html#L94), [components/private_exercises.html:35](../app/frontend/templates/components/private_exercises.html#L35), [components/publication.html:114](../app/frontend/templates/components/publication.html#L114), [components/publication.html:118](../app/frontend/templates/components/publication.html#L118), [components/resume.html:20](../app/frontend/templates/components/resume.html#L20), [components/resume.html:22](../app/frontend/templates/components/resume.html#L22), [components/resume.html:24](../app/frontend/templates/components/resume.html#L24), [components/schedule.html:4](../app/frontend/templates/components/schedule.html#L4), [components/schedule.html:46](../app/frontend/templates/components/schedule.html#L46), [components/shell.html:23](../app/frontend/templates/components/shell.html#L23), [error.html:35](../app/frontend/templates/error.html#L35), [error.html:53](../app/frontend/templates/error.html#L53), [error.html:64](../app/frontend/templates/error.html#L64), [exercises/_preview.html:127](../app/frontend/templates/exercises/_preview.html#L127), [exercises/_preview.html:160](../app/frontend/templates/exercises/_preview.html#L160), [exercises/_preview.html:165](../app/frontend/templates/exercises/_preview.html#L165), [exercises/_preview.html:178](../app/frontend/templates/exercises/_preview.html#L178), [home/_reminders.html:81](../app/frontend/templates/home/_reminders.html#L81), [home/_reminders.html:101](../app/frontend/templates/home/_reminders.html#L101), [home/_suggestions.html:46](../app/frontend/templates/home/_suggestions.html#L46), [home/_workout_row.html:75](../app/frontend/templates/home/_workout_row.html#L75), [programs/_follow_actions.html:5](../app/frontend/templates/programs/_follow_actions.html#L5), [programs/_follow_actions.html:11](../app/frontend/templates/programs/_follow_actions.html#L11), [programs/_runs.html:51](../app/frontend/templates/programs/_runs.html#L51), [programs/restart_options.html:55](../app/frontend/templates/programs/restart_options.html#L55), [progress/_controls.html:278](../app/frontend/templates/progress/_controls.html#L278), [progress/_exercise.html:112](../app/frontend/templates/progress/_exercise.html#L112), [sessions/_cardio.html:204](../app/frontend/templates/sessions/_cardio.html#L204), [sessions/_cardio.html:267](../app/frontend/templates/sessions/_cardio.html#L267), [sessions/_exercise.html:249](../app/frontend/templates/sessions/_exercise.html#L249), [sessions/_exercise.html:259](../app/frontend/templates/sessions/_exercise.html#L259), [sessions/_history.html:38](../app/frontend/templates/sessions/_history.html#L38), [sessions/_report.html:245](../app/frontend/templates/sessions/_report.html#L245), [sessions/_review.html:65](../app/frontend/templates/sessions/_review.html#L65), [sessions/_review.html:88](../app/frontend/templates/sessions/_review.html#L88), [sessions/_sets.html:248](../app/frontend/templates/sessions/_sets.html#L248), [sessions/_sets.html:273](../app/frontend/templates/sessions/_sets.html#L273), [sessions/_sets.html:280](../app/frontend/templates/sessions/_sets.html#L280), [sessions/_visit.html:24](../app/frontend/templates/sessions/_visit.html#L24), [workouts/_details.html:45](../app/frontend/templates/workouts/_details.html#L45), [workouts/_details.html:59](../app/frontend/templates/workouts/_details.html#L59), [workouts/_details.html:155](../app/frontend/templates/workouts/_details.html#L155), [workouts/_details.html:161](../app/frontend/templates/workouts/_details.html#L161), [workouts/_positions.html:281](../app/frontend/templates/workouts/_positions.html#L281), [workouts/_prescribe.html:162](../app/frontend/templates/workouts/_prescribe.html#L162), [workouts/_preview.html:85](../app/frontend/templates/workouts/_preview.html#L85), [workouts/_reminder.html:170](../app/frontend/templates/workouts/_reminder.html#L170), [workouts/_settings.html:83](../app/frontend/templates/workouts/_settings.html#L83), [workouts/next_targets.html:170](../app/frontend/templates/workouts/next_targets.html#L170), [workouts/next_targets.html:182](../app/frontend/templates/workouts/next_targets.html#L182), [workouts/review.html:91](../app/frontend/templates/workouts/review.html#L91)
- **Verify** `e2e/test_ui_regressions.py::test_ui_screenshots_training`

### private-decisions

Resolve private Exercise choices or cancel

- Community publication and review · current · [components/private_exercises.html:66](../app/frontend/templates/components/private_exercises.html#L66)
- **Inputs** Parent and blocked choices
- **Variants** Program or Workout
- **States** Consent available or replacement only
- **Constraints** Preserve the cancel route.
- **Alternatives** Confirmation requires decisions already made.
- **Example** [programs/private_exercises.html:11](../app/frontend/templates/programs/private_exercises.html#L11)
- No live example
- **Consumers** [programs/private_exercises.html:11](../app/frontend/templates/programs/private_exercises.html#L11)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### private-editor

Open private Exercise creation without navigating away from a Workout

- Private Exercise creation · current · [exercises/_picker.html:1](../app/frontend/templates/exercises/_picker.html#L1)
- **Inputs** Search term and selection callback
- **Variants** Workout draft or existing Workout
- **States** Open, dismissed or returning a choice
- **Constraints** Keep the form in a separate frame.
- **Alternatives** Draft picker searches existing Exercises.
- **Example** [workouts/new.html:16](../app/frontend/templates/workouts/new.html#L16)
- No live example
- **Consumers** [workouts/_prescribe.html:94](../app/frontend/templates/workouts/_prescribe.html#L94), [workouts/new.html:16](../app/frontend/templates/workouts/new.html#L16)
- **Verify** `e2e/test_exercise_editor.py::test_exercise_editor_propagates_shared_designs`

### private-label

Mark a private Exercise

- exercises/_source.html · current · [exercises/_source.html:5](../app/frontend/templates/exercises/_source.html#L5)
- **Inputs** Exercise or recorded choice with sharing status
- **Variants** Inline privacy tag
- **States** Private or omitted
- **Constraints** Absence of attribution alone does not imply privacy.
- **Alternatives** Exercise label credits public authors.
- **Example** [exercises/_source.html:44](../app/frontend/templates/exercises/_source.html#L44)
- No live example
- **Consumers** [exercises/_source.html:44](../app/frontend/templates/exercises/_source.html#L44), [progress/_controls.html:48](../app/frontend/templates/progress/_controls.html#L48), [progress/_exercise.html:73](../app/frontend/templates/progress/_exercise.html#L73), [sessions/_exercise.html:59](../app/frontend/templates/sessions/_exercise.html#L59), [sessions/_results.html:96](../app/frontend/templates/sessions/_results.html#L96), [workouts/review.html:48](../app/frontend/templates/workouts/review.html#L48)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### private-report

Report a reviewed revision confidentially and acknowledge receipt

- Community publication and review · current · [components/publication.html:22](../app/frontend/templates/components/publication.html#L22)
- **Inputs** Kind, destination, revision and receipt flag
- **Variants** Exercise or plan wording
- **States** Closed, open, required reason, saving or received
- **Constraints** Only show to other accounts. Never render submitted reasons.
- **Alternatives** Feedback alone cannot collect a revision-bound reason.
- **Example** [programs/_preview.html:32](../app/frontend/templates/programs/_preview.html#L32)
- No live example
- **Consumers** [exercises/_preview.html:115](../app/frontend/templates/exercises/_preview.html#L115), [programs/_preview.html:32](../app/frontend/templates/programs/_preview.html#L32), [workouts/_preview.html:30](../app/frontend/templates/workouts/_preview.html#L30)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### program-audience

Describe training goals, experience and frequency

- Community publication and review · current · [programs/_publication.html:49](../app/frontend/templates/programs/_publication.html#L49)
- **Inputs** Snapshot, options, submitted data and errors
- **Variants** Regular, mixed or Supplementary
- **States** Initial, prefilled or invalid
- **Constraints** Omit frequency without Regular Workouts.
- **Alternatives** Workout advice is optional free text.
- **Example** [programs/_publication.html:122](../app/frontend/templates/programs/_publication.html#L122)
- No live example
- **Consumers** [programs/_publication.html:122](../app/frontend/templates/programs/_publication.html#L122)
- **Verify** `e2e/test_catalog_journeys.py::test_publish_preview_journey_on_phone_and_desktop`

### program-basics

Describe a Program and its duration

- Planning editor · current · [components/forms.html:139](../app/frontend/templates/components/forms.html#L139)
- **Inputs** Form values and errors
- **Variants** Name, weeks and description
- **States** Empty, populated, invalid
- **Constraints** Duration is optional and bounded to 1–52 weeks.
- **Alternatives** workout-basics for prescriptions
- **Example** [components/program_editor.html:63](../app/frontend/templates/components/program_editor.html#L63)
- [Local gallery](http://127.0.0.1:8023/#program-basics) · [Scenario](gallery/program-basics.html) · Empty, Invalid, Populated
- **Consumers** [components/program_editor.html:63](../app/frontend/templates/components/program_editor.html#L63)
- **Verify** `e2e/test_ui_regressions.py::test_shared_form_controls`

### program-cover

Identify a personal Program and open Progress or Runs

- programs/_details.html · current · [programs/_details.html:36](../app/frontend/templates/programs/_details.html#L36)
- **Inputs** Program, status, Run number, outcome
- **Variants** Personal, Followed or Archived
- **States** Ready, in progress, stopped or completed
- **Constraints** Bound artwork to covers 0 through 5. Show restore only in archive.
- **Alternatives** Preview-banner introduces a listing.
- **Example** [programs/detail.html:12](../app/frontend/templates/programs/detail.html#L12)
- No live example
- **Consumers** [programs/detail.html:12](../app/frontend/templates/programs/detail.html#L12)
- **Verify** `e2e/test_run_journey.py::test_past_programs`

### program-draft

Initialize the unsaved Program and its placement editors

- Program planning · current · [static/program-draft.js:1](../app/frontend/static/program-draft.js#L1)
- **Inputs** Form and existing placement data
- **Variants** Create or edit
- **States** Empty or populated
- **Constraints** Keep current rows scoped to one draft.
- **Alternatives** Program save commits those rows.
- **Example** [static/program-draft.js:21](../app/frontend/static/program-draft.js#L21)
- No live example
- **Consumers** [static/program-draft.js:21](../app/frontend/static/program-draft.js#L21)
- **Verify** `e2e/test_draft_feedback.py::test_draft_feedback`

### program-facts

Summarize published frequency and Workout counts

- Library and Discover · current · [components/catalog_card.html:45](../app/frontend/templates/components/catalog_card.html#L45)
- **Inputs** Public Program snapshot
- **Variants** Fixed or ranged frequency
- **States** Regular, Supplementary or optional
- **Constraints** Exclude optional Workouts from Regular frequency.
- **Alternatives** Personal Program facts count the private copy.
- **Example** [components/catalog_card.html:175](../app/frontend/templates/components/catalog_card.html#L175)
- No live example
- **Consumers** [components/catalog_card.html:175](../app/frontend/templates/components/catalog_card.html#L175), [programs/_preview_summary.html:11](../app/frontend/templates/programs/_preview_summary.html#L11)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### program-fields

Pair two related Program fields in a responsive grid

- Program planning · current · [program-editor.css:8](../app/frontend/program-editor.css#L8)
- **Inputs** Two labeled controls
- **Variants** Name and duration or equipment and recovery
- **States** Wide or compact
- **Constraints** Let both columns shrink on phones.
- **Alternatives** Draft items arrange actions alongside a count.
- **Example** [components/editor_fields.html:2](../app/frontend/templates/components/editor_fields.html#L2)
- No live example
- **Consumers** [components/editor_fields.html:2](../app/frontend/templates/components/editor_fields.html#L2), [components/forms.html:142](../app/frontend/templates/components/forms.html#L142)
- **Verify** `e2e/test_draft_feedback.py::test_draft_feedback`

### program-form

Submit Program details and ordered placements under one draft identity

- Program planning · current · [components/program_editor.html:32](../app/frontend/templates/components/program_editor.html#L32)
- **Inputs** Title, draft ID, existing rows and edit revision
- **Variants** New or existing Program
- **States** Empty, editing or rejected
- **Constraints** Keep the revision and original placement identities when editing.
- **Alternatives** Workout form submits one prescription.
- **Example** [programs/new.html:5](../app/frontend/templates/programs/new.html#L5)
- No live example
- **Consumers** [programs/new.html:5](../app/frontend/templates/programs/new.html#L5)
- **Verify** `e2e/test_draft_feedback.py::test_draft_feedback`

### program-goals

Summarize training goals

- Library and Discover · current · [components/catalog_card.html:41](../app/frontend/templates/components/catalog_card.html#L41)
- **Inputs** Program listing
- **Variants** One or multiple goals
- **States** Named goals or Program fallback
- **Constraints** Use public goals only.
- **Alternatives** Program facts describe frequency.
- **Example** [components/catalog_card.html:174](../app/frontend/templates/components/catalog_card.html#L174)
- No live example
- **Consumers** [components/catalog_card.html:174](../app/frontend/templates/components/catalog_card.html#L174)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### program-guidance

Read the Program description and Progression

- programs/_details.html · current · [programs/_details.html:97](../app/frontend/templates/programs/_details.html#L97)
- **Inputs** Personal description and progression text
- **Variants** Either or both
- **States** Hidden, collapsed or expanded
- **Constraints** Preserve line breaks.
- **Alternatives** Progression-notes edits guidance.
- **Example** [programs/detail.html:15](../app/frontend/templates/programs/detail.html#L15)
- No live example
- **Consumers** [programs/detail.html:15](../app/frontend/templates/programs/detail.html#L15)
- **Verify** `e2e/test_program_controls.py::test_program_preferences`

### program-header

Identify a Followed Program and its Run

- home/_program.html · current · [home/_program.html:12](../app/frontend/templates/home/_program.html#L12)
- **Inputs** Personal Program, available Workouts, status and lead
- **Variants** Current, expanded or stacked
- **States** Ready, provisional, paused or in progress
- **Constraints** Use personal totals and distinct expanded title IDs.
- **Alternatives** Program-summary describes a publication.
- **Example** [home/_choices.html:2](../app/frontend/templates/home/_choices.html#L2)
- No live example
- **Consumers** [home/_choices.html:2](../app/frontend/templates/home/_choices.html#L2)
- **Verify** `e2e/test_training_propagation.py::test_training_propagation`

### program-management

Publish, archive or stop following

- programs/_details.html · current · [programs/_details.html:285](../app/frontend/templates/programs/_details.html#L285)
- **Inputs** Program ID, ownership and archive state
- **Variants** Original or followed copy
- **States** Available or guarded by Active Session
- **Constraints** Hide on archived views.
- **Alternatives** Run-decisions explains consequences.
- **Example** [programs/detail.html:19](../app/frontend/templates/programs/detail.html#L19)
- No live example
- **Consumers** [programs/detail.html:19](../app/frontend/templates/programs/detail.html#L19)
- **Verify** `e2e/test_run_journey.py::test_past_programs`

### program-options

Expand the featured Program summary

- home/_training.html · current · [home/_training.html:57](../app/frontend/templates/home/_training.html#L57)
- **Inputs** Training choices for the lead
- **Variants** Cover disclosure
- **States** Open or closed
- **Constraints** Reuse the same choices as Current.
- **Alternatives** Other-training expands only additional Workouts.
- **Example** [home/_training.html:57](../app/frontend/templates/home/_training.html#L57)
- No live example
- **Consumers** [home/_training.html:57](../app/frontend/templates/home/_training.html#L57)
- **Verify** `e2e/test_access_and_dashboard.py::test_featured_workout_and_current_schedule`

### program-overview

Inspect a shared Program before following

- Library and Discover · current · [programs/_preview.html:1](../app/frontend/templates/programs/_preview.html#L1)
- **Inputs** Snapshot, listing, actions, setup and comparison context
- **Variants** Community variation or Official plan
- **States** Available, retired or archived copy
- **Constraints** Use publication data for the sequence.
- **Alternatives** Program details show a personal plan.
- **Example** [components/preview_sheet.html:47](../app/frontend/templates/components/preview_sheet.html#L47)
- No live example
- **Consumers** [components/preview_sheet.html:47](../app/frontend/templates/components/preview_sheet.html#L47)
- **Verify** `e2e/test_catalog_journeys.py::test_nested_program_return`

### program-placement

Open or start a Workout placement and check reminders

- programs/_details.html · current · [programs/_details.html:147](../app/frontend/templates/programs/_details.html#L147)
- **Inputs** Workout, path, Supplementary flag and sequence number
- **Variants** Regular or Supplementary
- **States** Next, due, on demand or Archived
- **Constraints** Use server availability and carry Library filters.
- **Alternatives** Preview-sequence lists published positions.
- **Example** [programs/_details.html:253](../app/frontend/templates/programs/_details.html#L253)
- No live example
- **Consumers** [programs/_details.html:253](../app/frontend/templates/programs/_details.html#L253)
- **Verify** `e2e/test_run_journey.py::test_placement_return_and_week`

### program-preferences

Reset and focus Program preference dialogs

- static/program-detail.js · current · [static/program-detail.js:69](../app/frontend/static/program-detail.js#L69)
- **Inputs** Setting triggers and saved values
- **Variants** Button activation for Recovery, Equipment or Progression
- **States** Saved, dismissed or reopened
- **Constraints** Recalculate previews after reset.
- **Alternatives** Run-dialogs has no editable preference.
- **Example** [static/program-detail.js:81](../app/frontend/static/program-detail.js#L81)
- No live example
- **Consumers** [static/program-detail.js:81](../app/frontend/static/program-detail.js#L81)
- **Verify** `e2e/test_program_controls.py::test_program_preferences`

### program-replacement

Replace a Program draft from a template and undo replacement

- Program planning · current · [static/program-draft.js:261](../app/frontend/static/program-draft.js#L261)
- **Inputs** Template snapshot and current fields and placements
- **Variants** Catalog or Library
- **States** Previewed, replaced or restored
- **Constraints** Restore weekday selections together with their rows.
- **Alternatives** Workout picker appends without replacing.
- **Example** [static/program-draft.js:17](../app/frontend/static/program-draft.js#L17)
- No live example
- **Consumers** [static/program-draft.js:17](../app/frontend/static/program-draft.js#L17)
- **Verify** `e2e/test_workout_creation.py::test_program_template_and_library_copy`

### program-review

Compare a Program snapshot with its publication details

- Community publication and review · current · [programs/_publication.html:127](../app/frontend/templates/programs/_publication.html#L127)
- **Inputs** Preview and prior listing
- **Variants** New or previously listed
- **States** Active or withdrawn
- **Constraints** Pair the form with its own snapshot.
- **Alternatives** Private decisions precede final review.
- **Example** [programs/publish.html:10](../app/frontend/templates/programs/publish.html#L10)
- No live example
- **Consumers** [programs/publish.html:10](../app/frontend/templates/programs/publish.html#L10)
- **Verify** `e2e/test_catalog_journeys.py::test_publish_preview_journey_on_phone_and_desktop`

### program-rotation

Browse active and archived Workout placements

- programs/_details.html · current · [programs/_details.html:216](../app/frontend/templates/programs/_details.html#L216)
- **Inputs** Ordered Workouts and archive count
- **Variants** Active list, expanded archive or direct archive
- **States** Empty, populated or archived
- **Constraints** Group Supplementary Workouts after the Regular sequence.
- **Alternatives** Placement-list edits a draft.
- **Example** [programs/detail.html:18](../app/frontend/templates/programs/detail.html#L18)
- No live example
- **Consumers** [programs/detail.html:18](../app/frontend/templates/programs/detail.html#L18)
- **Verify** `e2e/test_run_journey.py::test_placement_return_and_week`

### program-save

Save a Program draft and announce rejected fields

- Planning editor · current · [static/program-draft.js:304](../app/frontend/static/program-draft.js#L304)
- **Inputs** Draft fields, placements and schedule
- **Variants** Create or update
- **States** Saving, invalid, retry, redirect
- **Constraints** Keep values until the server accepts the draft.
- **Alternatives** native-save for ordinary POST
- **Example** [static/program-draft.js:18](../app/frontend/static/program-draft.js#L18)
- No live example
- **Consumers** [static/program-draft.js:18](../app/frontend/static/program-draft.js#L18)
- **Verify** `e2e/test_ui_regressions.py::test_busy_submit_once`

### program-settings

Open Program settings and the weekly schedule

- programs/_details.html · current · [programs/_details.html:117](../app/frontend/templates/programs/_details.html#L117)
- **Inputs** Personal plan, availability, training dates and setup choices
- **Variants** Editable or equipment only
- **States** Regular, Supplementary or archived
- **Constraints** Keep the schedule above preference-list.
- **Alternatives** Account-sheet manages site preferences.
- **Example** [programs/detail.html:16](../app/frontend/templates/programs/detail.html#L16)
- No live example
- **Consumers** [programs/detail.html:16](../app/frontend/templates/programs/detail.html#L16)
- **Verify** `e2e/test_run_journey.py::test_placement_return_and_week`

### program-snapshot

Review shared Program progression and Workout sequence

- Community publication and review · current · [programs/_publication.html:1](../app/frontend/templates/programs/_publication.html#L1)
- **Inputs** Preview, listing and withdrawal state
- **Variants** Original or variation
- **States** First publication, update or republication
- **Constraints** Only reviewed fields and bounded cover numbers.
- **Alternatives** Program overview includes follower controls.
- **Example** [programs/_publication.html:130](../app/frontend/templates/programs/_publication.html#L130)
- No live example
- **Consumers** [programs/_publication.html:130](../app/frontend/templates/programs/_publication.html#L130)
- **Verify** `e2e/test_catalog_journeys.py::test_publish_preview_journey_on_phone_and_desktop`

### program-summary

Read a shared Program title, workload, goals and rest days

- Library and Discover · current · [programs/_preview_summary.html:4](../app/frontend/templates/programs/_preview_summary.html#L4)
- **Inputs** Listing, snapshot and preview flag
- **Variants** Read-only template or bookmarkable listing
- **States** Open ended or timed, optional Workouts
- **Constraints** Use published facts.
- **Alternatives** Personal-program-facts describes an editable copy.
- **Example** [programs/_template.html:27](../app/frontend/templates/programs/_template.html#L27)
- No live example
- **Consumers** [programs/_preview.html:3](../app/frontend/templates/programs/_preview.html#L3), [programs/_template.html:27](../app/frontend/templates/programs/_template.html#L27)
- **Verify** `e2e/test_catalog_journeys.py::test_nested_program_return`

### program-template

Preview a Program template before applying it

- Planning · program_template() in programs/_template.html · current · [programs/_template.html:1](../app/frontend/templates/programs/_template.html#L1)
- **Inputs** Snapshot with progression, recovery and ordered Workouts and revision
- **Variants** Library or Discover
- **States** Fetched preview
- **Constraints** Submit the selected revision with the draft.
- **Alternatives** A public preview offers bookmark actions.
- **Example** [programs/_template.html:43](../app/frontend/templates/programs/_template.html#L43)
- No live example
- **Consumers** [programs/_template.html:43](../app/frontend/templates/programs/_template.html#L43)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### program-totals

Count personal Workouts and Exercise positions

- programs/_details.html · current · [programs/_details.html:13](../app/frontend/templates/programs/_details.html#L13)
- **Inputs** Workouts and duration
- **Variants** Fixed weeks or open-ended
- **States** Empty or populated
- **Constraints** Count alternatives as one position.
- **Alternatives** Personal-program-facts adds official advice.
- **Example** [programs/_details.html:53](../app/frontend/templates/programs/_details.html#L53)
- No live example
- **Consumers** [programs/_details.html:53](../app/frontend/templates/programs/_details.html#L53)
- **Verify** `e2e/test_run_journey.py::test_placement_return_and_week`

### program-trend

Inspect Program training by local week

- Progress · current · [progress/_programs.html:63](../app/frontend/templates/progress/_programs.html#L63)
- **Inputs** Program, Run, measure and latest active week
- **Variants** Weekly totals
- **States** Selected or idle
- **Constraints** Use the filtered period destination.
- **Alternatives** Workout trend tracks individual attempts.
- **Example** [progress/_programs.html:63](../app/frontend/templates/progress/_programs.html#L63)
- No live example
- **Consumers** [progress/_programs.html:63](../app/frontend/templates/progress/_programs.html#L63)
- **Verify** `e2e/test_cardio_plan_progress.py::test_cardio_workout_and_program_progress_filters_and_drills_into_session`

### program-week

Check Program assignments and completions by day

- programs/_preferences.html · current · [programs/_preferences.html:73](../app/frontend/templates/programs/_preferences.html#L73)
- **Inputs** Local dates and matching Run finishes
- **Variants** Dated names in a responsive grid
- **States** Flexible, assigned, today or completed
- **Constraints** Focus the selected day in the Personal schedule.
- **Alternatives** Training-week uses icons for compact Current cards.
- **Example** [programs/_preferences.html:73](../app/frontend/templates/programs/_preferences.html#L73)
- No live example
- **Consumers** [programs/_preferences.html:73](../app/frontend/templates/programs/_preferences.html#L73)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### programs-response

Compose the Programs results fragment

- Progress · current · [progress/_programs.html:26](../app/frontend/templates/progress/_programs.html#L26)
- **Inputs** Server-selected filters and Program status, Runs and weekly totals
- **Variants** Direct address or HTMX replacement
- **States** Empty or populated
- **Constraints** Keep a single progress-view target and use progress-filters when choices exist.
- **Alternatives** Progress header stays outside replacement content.
- **Example** [progress/overview.html:8](../app/frontend/templates/progress/overview.html#L8)
- No live example
- **Consumers** [progress/overview.html:8](../app/frontend/templates/progress/overview.html#L8)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

### progress-behavior

Initialize a replacement view and return focus

- Progress · current · [static/progress.js:49](../app/frontend/static/progress.js#L49)
- **Inputs** View and history synchronizer
- **Variants** Period, dialog or session selection
- **States** Replaced, opened, closed or restored
- **Constraints** Bind once per response.
- **Alternatives** History behavior restores local Sessions searches.
- **Example** [static/progress.js:40](../app/frontend/static/progress.js#L40)
- No live example
- **Consumers** [static/progress.js:40](../app/frontend/static/progress.js#L40), [static/progress.js:45](../app/frontend/static/progress.js#L45)
- **Verify** `e2e/test_progress_visuals.py::test_calendar_returns_to_chosen_finish`

### progress-cardio

Summarize Cardio separately on Overview

- Progress · current · [progress/_overview.html:87](../app/frontend/templates/progress/_overview.html#L87)
- **Inputs** Additional statistics
- **Variants** Cardio statistics cards
- **States** Present or omitted
- **Constraints** Reuse overview cards when Cardio results exist.
- **Alternatives** Strength totals use the first group.
- **Example** [progress/_overview.html:87](../app/frontend/templates/progress/_overview.html#L87)
- No live example
- **Consumers** [progress/_overview.html:87](../app/frontend/templates/progress/_overview.html#L87)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### progress-empty

Recover from missing training results

- Progress · current · [progress/_controls.html:267](../app/frontend/templates/progress/_controls.html#L267)
- **Inputs** Message, first-use flag, heading ID and all-history URL
- **Variants** Inline Overview or standalone subject
- **States** No history, no matches or all dates exhausted
- **Constraints** Keep the subject when widening the range.
- **Alternatives** Library empty links to Discover.
- **Example** [progress/_overview.html:79](../app/frontend/templates/progress/_overview.html#L79)
- No live example
- **Consumers** [progress/_exercise.html:88](../app/frontend/templates/progress/_exercise.html#L88), [progress/_exercise.html:307](../app/frontend/templates/progress/_exercise.html#L307), [progress/_overview.html:79](../app/frontend/templates/progress/_overview.html#L79), [progress/_programs.html:40](../app/frontend/templates/progress/_programs.html#L40), [progress/_programs.html:47](../app/frontend/templates/progress/_programs.html#L47), [progress/_workouts.html:24](../app/frontend/templates/progress/_workouts.html#L24), [progress/_workouts.html:169](../app/frontend/templates/progress/_workouts.html#L169)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

### progress-enhancement

Show chart and calendar tooltips in the current result view

- Progress · current · [progress/_controls_script.html:12](../app/frontend/templates/progress/_controls_script.html#L12)
- **Inputs** Current tab and qualifying results
- **Variants** Calendar date, weekly bar or attempt
- **States** Hidden, hovered or focused
- **Constraints** Reuse the focused point title and leave pointer events on the plot.
- **Alternatives** Progress header loads the persistent listeners.
- **Example** [progress/_overview.html:92](../app/frontend/templates/progress/_overview.html#L92)
- No live example
- **Consumers** [progress/_exercise.html:312](../app/frontend/templates/progress/_exercise.html#L312), [progress/_overview.html:92](../app/frontend/templates/progress/_overview.html#L92), [progress/_programs.html:126](../app/frontend/templates/progress/_programs.html#L126), [progress/_workouts.html:172](../app/frontend/templates/progress/_workouts.html#L172)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

### progress-exercise

Search completed Exercises or narrow an Exercise history

- Progress · current · [progress/_filters.html:164](../app/frontend/templates/progress/_filters.html#L164)
- **Inputs** Exercise, query, choices and plan scope
- **Variants** Search, change or filter by plan
- **States** Unselected, selected or scoped
- **Constraints** Clear dependent values when changing the parent choice.
- **Alternatives** Progress picker replaces a known selection.
- **Example** [progress/_filters.html:31](../app/frontend/templates/progress/_filters.html#L31)
- No live example
- **Consumers** [progress/_filters.html:31](../app/frontend/templates/progress/_filters.html#L31)
- **Verify** `e2e/test_progress_visuals.py::test_progress_controls_and_scoped_records`

### progress-filters

Filter the full or partial progress response

- Progress · current · [progress/_filters.html:1](../app/frontend/templates/progress/_filters.html#L1)
- **Inputs** Tab, navigation, current values, metrics and available history
- **Variants** Overview frequency, Program, Workout or Exercise
- **States** Initial, applied, pending, failed or native submission
- **Constraints** Replace progress-view only and preserve the validated return destination.
- **Alternatives** History filters search locally without a GET.
- **Example** [progress/_overview.html:8](../app/frontend/templates/progress/_overview.html#L8)
- No live example
- **Consumers** [progress/_exercise.html:50](../app/frontend/templates/progress/_exercise.html#L50), [progress/_overview.html:8](../app/frontend/templates/progress/_overview.html#L8), [progress/_programs.html:30](../app/frontend/templates/progress/_programs.html#L30), [progress/_workouts.html:13](../app/frontend/templates/progress/_workouts.html#L13)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

### progress-header

Navigate training history and set a period

- Progress · current · [progress/_header.html:1](../app/frontend/templates/progress/_header.html#L1)
- **Inputs** Current tab, return address, range and progress_nav
- **Variants** Overview or subject breadcrumb
- **States** Returning, direct or filtered
- **Constraints** Keep the title and collection-tabs outside the swapped view. Load HTMX once.
- **Alternatives** Collection heading alone has no period switch.
- **Example** [progress/overview.html:6](../app/frontend/templates/progress/overview.html#L6)
- No live example
- **Consumers** [progress/exercises.html:6](../app/frontend/templates/progress/exercises.html#L6), [progress/overview.html:6](../app/frontend/templates/progress/overview.html#L6), [progress/workouts.html:5](../app/frontend/templates/progress/workouts.html#L5)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

### progress-heading-close

Dismiss a Progress dialog inside a filter form

- Progress · current · [progress/_controls.html:135](../app/frontend/templates/progress/_controls.html#L135)
- **Inputs** Title and optional heading ID
- **Variants** Embedded sheet-heading
- **States** Closed or open
- **Constraints** Never nest a second form or submit the GET.
- **Alternatives** Use sheet-heading directly for independent forms.
- **Example** [progress/_controls_script.html:4](../app/frontend/templates/progress/_controls_script.html#L4)
- No live example
- **Consumers** [progress/_calendar.html:125](../app/frontend/templates/progress/_calendar.html#L125), [progress/_controls.html:91](../app/frontend/templates/progress/_controls.html#L91), [progress/_controls.html:190](../app/frontend/templates/progress/_controls.html#L190), [progress/_controls_script.html:4](../app/frontend/templates/progress/_controls_script.html#L4), [progress/_highlights.html:73](../app/frontend/templates/progress/_highlights.html#L73), [progress/_history.html:70](../app/frontend/templates/progress/_history.html#L70)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

### progress-labels

Shorten chart labels while retaining full names

- Progress · current · [progress/_controls.html:6](../app/frontend/templates/progress/_controls.html#L6)
- **Inputs** Tab and metric label
- **Variants** Workout duration or strength measures
- **States** Mapped or original
- **Constraints** Use the full name for accessible labels.
- **Alternatives** Metric units describe the value.
- **Example** [progress/_controls.html:6](../app/frontend/templates/progress/_controls.html#L6)
- No live example
- **Consumers** [progress/_attempt.html:31](../app/frontend/templates/progress/_attempt.html#L31), [progress/_controls.html:6](../app/frontend/templates/progress/_controls.html#L6), [progress/_controls.html:7](../app/frontend/templates/progress/_controls.html#L7), [progress/_controls.html:24](../app/frontend/templates/progress/_controls.html#L24), [progress/_controls.html:182](../app/frontend/templates/progress/_controls.html#L182)
- **Verify** `e2e/test_progress_visuals.py::test_progress_controls_and_scoped_records`

### progress-link

Follow a training result or inspect more detail

- base.css · current · [base.css:286](../app/frontend/base.css#L286)
- **Inputs** Native link or button
- **Variants** Underlined, data-conflict for the direct Dashboard return, data-resistance for hold review, padded data-on-demand, compact data-report or data-progress-back before the breadcrumb
- **States** Available or hovered
- **Constraints** Keep the destination specific to the displayed result.
- **Alternatives** Plan link supplies larger navigation targets.
- **Example** [sessions/_report.html:7](../app/frontend/templates/sessions/_report.html#L7)
- No live example
- **Consumers** [components/schedule.html:60](../app/frontend/templates/components/schedule.html#L60), [home/_choices.html:67](../app/frontend/templates/home/_choices.html#L67), [home/_choices.html:74](../app/frontend/templates/home/_choices.html#L74), [home/_choices.html:82](../app/frontend/templates/home/_choices.html#L82), [home/_choices.html:87](../app/frontend/templates/home/_choices.html#L87), [home/_dashboard.html:50](../app/frontend/templates/home/_dashboard.html#L50), [home/_dashboard.html:97](../app/frontend/templates/home/_dashboard.html#L97), [home/_recent.html:6](../app/frontend/templates/home/_recent.html#L6), [home/_reminders.html:166](../app/frontend/templates/home/_reminders.html#L166), [home/_training.html:14](../app/frontend/templates/home/_training.html#L14), [home/_week.html:66](../app/frontend/templates/home/_week.html#L66), [progress/_calendar.html:154](../app/frontend/templates/progress/_calendar.html#L154), [progress/_exercise.html:70](../app/frontend/templates/progress/_exercise.html#L70), [progress/_exercise.html:121](../app/frontend/templates/progress/_exercise.html#L121), [progress/_exercise.html:231](../app/frontend/templates/progress/_exercise.html#L231), [progress/_exercise.html:261](../app/frontend/templates/progress/_exercise.html#L261), [progress/_header.html:12](../app/frontend/templates/progress/_header.html#L12), [progress/_overview.html:68](../app/frontend/templates/progress/_overview.html#L68), [progress/_programs.html:110](../app/frontend/templates/progress/_programs.html#L110), [progress/_workouts.html:157](../app/frontend/templates/progress/_workouts.html#L157), [sessions/_report.html:7](../app/frontend/templates/sessions/_report.html#L7), [sessions/_report.html:185](../app/frontend/templates/sessions/_report.html#L185), [sessions/_report.html:207](../app/frontend/templates/sessions/_report.html#L207), [sessions/_results.html:152](../app/frontend/templates/sessions/_results.html#L152), [sessions/_results.html:187](../app/frontend/templates/sessions/_results.html#L187), [sessions/start_conflict.html:25](../app/frontend/templates/sessions/start_conflict.html#L25)
- **Verify** `e2e/test_application_journeys.py::test_filter_session_history_and_return`

### progress-matches

Choose an Exercise from full-page search results

- Progress · current · [progress/_exercise.html:53](../app/frontend/templates/progress/_exercise.html#L53)
- **Inputs** Query and qualifying Exercises
- **Variants** Linked matches or search guidance
- **States** Matching, no matches or first use
- **Constraints** Use server-generated filtered destinations.
- **Alternatives** Progress picker selects in place.
- **Example** [progress/_exercise.html:53](../app/frontend/templates/progress/_exercise.html#L53)
- No live example
- **Consumers** [progress/_exercise.html:53](../app/frontend/templates/progress/_exercise.html#L53), [progress/_exercise.html:63](../app/frontend/templates/progress/_exercise.html#L63), [progress/_filters.html:169](../app/frontend/templates/progress/_filters.html#L169)
- **Verify** `e2e/test_progress_visuals.py::test_progress_controls_and_scoped_records`

### progress-measures

Offer chart metrics as a button group

- Progress · current · [progress/_controls.html:30](../app/frontend/templates/progress/_controls.html#L30)
- **Inputs** Metric options and current metric
- **Variants** Compact switch labels
- **States** Current or available
- **Constraints** Use only supported metrics.
- **Alternatives** Measure menu opens from the chart title.
- **Example** [progress/_controls.html:227](../app/frontend/templates/progress/_controls.html#L227)
- No live example
- **Consumers** [progress/_controls.html:227](../app/frontend/templates/progress/_controls.html#L227)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

### progress-navigation

Restore Progress filters and session history

- Progress · current · [static/progress.js:1](../app/frontend/static/progress.js#L1)
- **Inputs** Response URL and browser history entry
- **Variants** Filter navigation or history sheet
- **States** Initial, swapped, Back or Forward
- **Constraints** Never cache private HTML or replay the account menu.
- **Alternatives** History behavior restores local Sessions searches.
- **Example** [static/progress.js:47](../app/frontend/static/progress.js#L47)
- No live example
- **Consumers** [static/progress.js:47](../app/frontend/static/progress.js#L47)
- **Verify** `e2e/test_progress_visuals.py::test_progress_session_history_dialog`

### progress-picker

Search and select a history subject

- Progress · current · [progress/_controls.html:67](../app/frontend/templates/progress/_controls.html#L67)
- **Inputs** Kind, selection and available subjects
- **Variants** Program, Workout or Exercise
- **States** Open, closed, current, filtered or no matches
- **Constraints** Submit an item ID, never the typed query.
- **Alternatives** Draft picker adds rows to an editor.
- **Example** [progress/_filters.html:25](../app/frontend/templates/progress/_filters.html#L25)
- No live example
- **Consumers** [progress/_filters.html:25](../app/frontend/templates/progress/_filters.html#L25), [progress/_filters.html:28](../app/frontend/templates/progress/_filters.html#L28), [progress/_filters.html:169](../app/frontend/templates/progress/_filters.html#L169)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

### progress-plots

Navigate chart and calendar dates with arrow keys

- Progress · current · [static/progress.js:284](../app/frontend/static/progress.js#L284)
- **Inputs** Responsive SVG, labels and tooltip
- **Variants** Calendar week or chart point
- **States** Selected, hovered, focused or resized
- **Constraints** Make one date tabbable and keep the latest label.
- **Alternatives** History behavior restores local Sessions searches.
- **Example** [static/progress.js:83](../app/frontend/static/progress.js#L83)
- No live example
- **Consumers** [static/progress.js:83](../app/frontend/static/progress.js#L83)
- **Verify** `e2e/test_progress_visuals.py::test_progress_steps_through_chart_and_calendar_dates`

### progress-program

Limit weekly totals to a Program Run

- Progress · current · [progress/_filters.html:84](../app/frontend/templates/progress/_filters.html#L84)
- **Inputs** Program list, selected Program, Runs and account time zone
- **Variants** All runs or a particular Run
- **States** Unstarted, paused, ended, completed or active
- **Constraints** Clear dependent values when changing the parent choice.
- **Alternatives** Workout field has no Run filter.
- **Example** [progress/_filters.html:26](../app/frontend/templates/progress/_filters.html#L26)
- No live example
- **Consumers** [progress/_filters.html:26](../app/frontend/templates/progress/_filters.html#L26)
- **Verify** `e2e/test_progress_visuals.py::test_progress_controls_and_scoped_records`

### progress-switch

Select a training interval or chart measure

- Progress · current · [progress/_controls.html:8](../app/frontend/templates/progress/_controls.html#L8)
- **Inputs** Field name, choices, selected value, group title, optional labels
- **Variants** Period, grouping or metric
- **States** Selected, available or horizontally scrolling
- **Constraints** Keep the pressed value aligned with the applied form.
- **Alternatives** Collection tabs follow links.
- **Example** [progress/_header.html:27](../app/frontend/templates/progress/_header.html#L27)
- [Local gallery](http://127.0.0.1:8023/#progress-switch) · [Scenario](gallery/progress-switch.html) · Period, Grouping
- **Consumers** [progress/_controls.html:31](../app/frontend/templates/progress/_controls.html#L31), [progress/_header.html:27](../app/frontend/templates/progress/_header.html#L27), [progress/_overview.html:24](../app/frontend/templates/progress/_overview.html#L24)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

### progress-table

Read aligned Progress columns

- Progress · current · [base.css:283](../app/frontend/base.css#L283)
- **Inputs** Native caption, headings, data and links
- **Variants** Calendar, frequency, Program or attempt
- **States** Full or compact
- **Constraints** Use row and column headings with actual links.
- **Alternatives** History entry offers a compact preview.
- **Example** [progress/_calendar.html:131](../app/frontend/templates/progress/_calendar.html#L131)
- No live example
- **Consumers** [progress/_calendar.html:131](../app/frontend/templates/progress/_calendar.html#L131), [progress/_exercise.html:205](../app/frontend/templates/progress/_exercise.html#L205), [progress/_overview.html:42](../app/frontend/templates/progress/_overview.html#L42), [progress/_programs.html:82](../app/frontend/templates/progress/_programs.html#L82), [progress/_workouts.html:70](../app/frontend/templates/progress/_workouts.html#L70)
- **Verify** `e2e/test_progress_workout_journey.py::test_progress_chart_and_table_keep_the_return_path`

### progress-workout

Select a Workout in the native form

- Progress · current · [progress/_filters.html:144](../app/frontend/templates/progress/_filters.html#L144)
- **Inputs** Workout choices and selection
- **Variants** Personal, catalog or Program placement
- **States** Current or archived
- **Constraints** Clear dependent values when changing the parent choice.
- **Alternatives** Program choices show Runs.
- **Example** [progress/_filters.html:29](../app/frontend/templates/progress/_filters.html#L29)
- No live example
- **Consumers** [progress/_filters.html:29](../app/frontend/templates/progress/_filters.html#L29)
- **Verify** `e2e/test_progress_visuals.py::test_progress_controls_and_scoped_records`

### progression-guide

Read Program progression from the queue

- sessions/_navigation.html · current · [sessions/_navigation.html:91](../app/frontend/templates/sessions/_navigation.html#L91)
- **Inputs** Program instructions
- **Variants** Sidebar disclosure
- **States** Collapsed or expanded
- **Constraints** Keep line breaks.
- **Alternatives** Options presents progression without a disclosure.
- **Example** [sessions/_navigation.html:112](../app/frontend/templates/sessions/_navigation.html#L112)
- No live example
- **Consumers** [sessions/_navigation.html:112](../app/frontend/templates/sessions/_navigation.html#L112)
- **Verify** `e2e/test_workout_start.py::test_ui_created_workout_starts_resumes_and_blocks_cross_program_start`

### progression-notes

Edit private progression guidance

- programs/_preferences.html · current · [programs/_preferences.html:29](../app/frontend/templates/programs/_preferences.html#L29)
- **Inputs** Personal Program and notes
- **Variants** Multiline with training hint
- **States** Blank, populated, discarded or saved
- **Constraints** Do not infer automatic target changes.
- **Alternatives** Recovery asks for one number.
- **Example** [programs/_preferences.html:21](../app/frontend/templates/programs/_preferences.html#L21)
- No live example
- **Consumers** [programs/_preferences.html:21](../app/frontend/templates/programs/_preferences.html#L21)
- **Verify** `e2e/test_program_controls.py::test_program_preferences`

### public-author

Choose the public author name

- Community publication and review · current · [components/publication.html:134](../app/frontend/templates/components/publication.html#L134)
- **Inputs** Name, program, readonly, error and inline flags
- **Variants** Program help, inline Exercise or standard
- **States** Editable, locked after consent or invalid
- **Constraints** Do not default to account details.
- **Alternatives** Entry field cannot lock the approved name.
- **Example** [programs/_publication.html:121](../app/frontend/templates/programs/_publication.html#L121)
- No live example
- **Consumers** [components/private_exercises.html:10](../app/frontend/templates/components/private_exercises.html#L10), [exercises/_publication.html:31](../app/frontend/templates/exercises/_publication.html#L31), [programs/_publication.html:121](../app/frontend/templates/programs/_publication.html#L121), [workouts/_publication.html:16](../app/frontend/templates/workouts/_publication.html#L16)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### publication-action-row

Lay out revision decisions and cancel actions

- Community publication and review · current · [base.css:421](../app/frontend/base.css#L421)
- **Inputs** Form or button group
- **Variants** Confirm, adopt, keep or cancel
- **States** Stacked or inline
- **Constraints** Keep every action reachable at narrow widths.
- **Alternatives** Publication actions pair one submission with a cancel link.
- **Example** [components/publication.html:15](../app/frontend/templates/components/publication.html#L15)
- No live example
- **Consumers** [components/private_exercises.html:34](../app/frontend/templates/components/private_exercises.html#L34), [components/private_exercises.html:72](../app/frontend/templates/components/private_exercises.html#L72), [components/publication.html:15](../app/frontend/templates/components/publication.html#L15), [programs/restart_options.html:53](../app/frontend/templates/programs/restart_options.html#L53), [workouts/review.html:89](../app/frontend/templates/workouts/review.html#L89)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### publication-actions

Confirm publication or cancel safely

- Community publication and review · current · [components/publication.html:13](../app/frontend/templates/components/publication.html#L13)
- **Inputs** Submit label, cancel URL and symbol
- **Variants** Preview or commit
- **States** Ready, saving or blocked by native validation
- **Constraints** Cancel navigates without submitting.
- **Alternatives** An editor save also manages draft state.
- **Example** [exercises/_publication.html:55](../app/frontend/templates/exercises/_publication.html#L55)
- No live example
- **Consumers** [exercises/_publication.html:55](../app/frontend/templates/exercises/_publication.html#L55), [programs/_publication.html:123](../app/frontend/templates/programs/_publication.html#L123), [workouts/_publication.html:37](../app/frontend/templates/workouts/_publication.html#L37), [workouts/_publication.html:82](../app/frontend/templates/workouts/_publication.html#L82)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### publication-field

Stack labels and publishing fields

- Community publication and review · current · [base.css:413](../app/frontend/base.css#L413)
- **Inputs** Label and native field
- **Variants** Name, advice or report
- **States** Empty or populated
- **Constraints** Keep visible labels.
- **Alternatives** Entry fields own their own control.
- **Example** [components/publication.html:41](../app/frontend/templates/components/publication.html#L41)
- No live example
- **Consumers** [components/publication.html:41](../app/frontend/templates/components/publication.html#L41), [components/publication.html:138](../app/frontend/templates/components/publication.html#L138), [workouts/_publication.html:17](../app/frontend/templates/workouts/_publication.html#L17), [workouts/_publication.html:27](../app/frontend/templates/workouts/_publication.html#L27)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### publication-heading

Identify the Community item and explain visibility

- Community publication and review · current · [components/publication.html:1](../app/frontend/templates/components/publication.html#L1)
- **Inputs** Kind, title and description
- **Variants** Program, Workout or Exercise
- **States** Preparation and review
- **Constraints** Pair type with a visible title.
- **Alternatives** Collection heading identifies a list.
- **Example** [programs/publish.html:9](../app/frontend/templates/programs/publish.html#L9)
- No live example
- **Consumers** [exercises/_publication.html:42](../app/frontend/templates/exercises/_publication.html#L42), [programs/private_exercises.html:10](../app/frontend/templates/programs/private_exercises.html#L10), [programs/publish.html:9](../app/frontend/templates/programs/publish.html#L9), [workouts/_publication.html:10](../app/frontend/templates/workouts/_publication.html#L10)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### publication-kind

Mark Community publication type

- Community publication and review · current · [plans.css:682](../app/frontend/plans.css#L682)
- **Inputs** Icon and type
- **Variants** Type or preview
- **States** Preparation or review
- **Constraints** Accompany visible title.
- **Alternatives** Workout badge identifies templates.
- **Example** [components/publication.html:4](../app/frontend/templates/components/publication.html#L4)
- No live example
- **Consumers** [components/publication.html:4](../app/frontend/templates/components/publication.html#L4), [workouts/_publication.html:47](../app/frontend/templates/workouts/_publication.html#L47)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### publication-panel

Group public details for approval

- Community publication and review · current · [base.css:406](../app/frontend/base.css#L406)
- **Inputs** Form or section
- **Variants** Standard or replacement
- **States** Read only or editable
- **Constraints** Keep approval details together.
- **Alternatives** General panels do not group review fields.
- **Example** [exercises/_release.html:2](../app/frontend/templates/exercises/_release.html#L2)
- No live example
- **Consumers** [components/private_exercises.html:7](../app/frontend/templates/components/private_exercises.html#L7), [components/private_exercises.html:45](../app/frontend/templates/components/private_exercises.html#L45), [exercises/_release.html:2](../app/frontend/templates/exercises/_release.html#L2), [programs/_publication.html:116](../app/frontend/templates/programs/_publication.html#L116), [workouts/_publication.html:14](../app/frontend/templates/workouts/_publication.html#L14)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### publication-proof

Submit reviewed digest and approved Exercise identities

- Community publication and review · current · [components/publication.html:177](../app/frontend/templates/components/publication.html#L177)
- **Inputs** Release or plan preview
- **Variants** Single or bundled
- **States** With or without private movements
- **Constraints** Never infer consent from private choices.
- **Alternatives** Publication actions provide the visible controls.
- **Example** [programs/_publication.html:118](../app/frontend/templates/programs/_publication.html#L118)
- No live example
- **Consumers** [exercises/_publication.html:54](../app/frontend/templates/exercises/_publication.html#L54), [programs/_publication.html:118](../app/frontend/templates/programs/_publication.html#L118), [workouts/_publication.html:74](../app/frontend/templates/workouts/_publication.html#L74)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### publication-review

Arrange publication decisions alongside review

- Community publication and review · current · [base.css:429](../app/frontend/base.css#L429)
- **Inputs** Pair of panels
- **Variants** Snapshot or private choices
- **States** One column or two
- **Constraints** Keep decision order on phones.
- **Alternatives** Library grids hold repeated results.
- **Example** [programs/_publication.html:129](../app/frontend/templates/programs/_publication.html#L129)
- No live example
- **Consumers** [components/private_exercises.html:67](../app/frontend/templates/components/private_exercises.html#L67), [programs/_publication.html:129](../app/frontend/templates/programs/_publication.html#L129)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### publish-workout-link

Open publication review for an independent Workout

- workouts/_details.html · current · [workouts/_details.html:244](../app/frontend/templates/workouts/_details.html#L244)
- **Inputs** Availability and Library path
- **Variants** Standalone link
- **States** Available or omitted
- **Constraints** Keep publication off placement copies.
- **Alternatives** Routine links manages copying and Progress.
- **Example** [workouts/detail.html:34](../app/frontend/templates/workouts/detail.html#L34)
- No live example
- **Consumers** [workouts/detail.html:34](../app/frontend/templates/workouts/detail.html#L34)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### published-exercises

Manage Exercise listings while keeping private originals separate

- Library · current · [components/library_cards.html:90](../app/frontend/templates/components/library_cards.html#L90)
- **Inputs** Published Exercises and Library return suffix
- **Variants** Public link or management fallback
- **States** Published or withdrawn
- **Constraints** Use source identity for management.
- **Alternatives** Saved grid removes bookmarks.
- **Example** [exercises/collection.html:10](../app/frontend/templates/exercises/collection.html#L10)
- No live example
- **Consumers** [exercises/collection.html:10](../app/frontend/templates/exercises/collection.html#L10)
- **Verify** `e2e/test_published_cards.py::test_published_card_opens_listing_or_management`

### published-plans

Review published plans, aggregate counts and owner actions

- Community publication and review · current · [components/publication.html:79](../app/frontend/templates/components/publication.html#L79)
- **Inputs** Listings and Workout flag
- **Variants** Program statistics or Workout summary
- **States** Live, withdrawn, archived or missing source
- **Constraints** Offer withdrawal only for live listings and restoration for archived Workouts.
- **Alternatives** Published Exercises open the personal movement for management.
- **Example** [programs/published.html:11](../app/frontend/templates/programs/published.html#L11)
- No live example
- **Consumers** [programs/published.html:11](../app/frontend/templates/programs/published.html#L11), [workouts/published.html:11](../app/frontend/templates/workouts/published.html#L11)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### published-rest

Check recommended rest days

- Community publication and review · current · [programs/_snapshot_rest_days.html:1](../app/frontend/templates/programs/_snapshot_rest_days.html#L1)
- **Inputs** Snapshot
- **Variants** Official or Community
- **States** Missing, zero or positive
- **Constraints** Show an explicit zero.
- **Alternatives** Personal preferences edit the actual delay.
- **Example** [programs/_preview_summary.html:28](../app/frontend/templates/programs/_preview_summary.html#L28)
- No live example
- **Consumers** [programs/_preview_summary.html:28](../app/frontend/templates/programs/_preview_summary.html#L28), [programs/_publication.html:40](../app/frontend/templates/programs/_publication.html#L40), [programs/_template.html:22](../app/frontend/templates/programs/_template.html#L22)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### published-tile

Open a publication or manage it after withdrawal

- Library and Discover · current · [components/catalog_card.html:135](../app/frontend/templates/components/catalog_card.html#L135)
- **Inputs** Identity, name, label, facts, public and management links, cover or art
- **Variants** Program, Workout or Exercise
- **States** Live, withdrawn or no destination
- **Constraints** Only a public destination opens a preview.
- **Alternatives** Listing card handles saved bookmarks.
- **Example** [components/publication.html:107](../app/frontend/templates/components/publication.html#L107)
- No live example
- **Consumers** [components/library_cards.html:101](../app/frontend/templates/components/library_cards.html#L101), [components/publication.html:107](../app/frontend/templates/components/publication.html#L107)
- **Verify** `e2e/test_published_cards.py::test_published_card_opens_listing_or_management`

### queue-refresh

Refresh the queue and preserve keyboard focus

- static/active-session.js · current · [static/active-session.js:1028](../app/frontend/static/active-session.js#L1028)
- **Inputs** Current cards
- **Variants** Jump or reorder
- **States** Dragging, moving or settled
- **Constraints** Do not replace a dragged row.
- **Alternatives** Queue row creates one item.
- **Example** [static/active-session.js:1083](../app/frontend/static/active-session.js#L1083)
- No live example
- **Consumers** [static/active-session.js:937](../app/frontend/static/active-session.js#L937), [static/active-session.js:1083](../app/frontend/static/active-session.js#L1083)
- **Verify** `e2e/test_workout_order.py::test_active_session_saves_rapid_moves_in_order`

### queue-row

Build an Exercise jump link, badge and permitted moves

- static/active-session.js · current · [static/active-session.js:969](../app/frontend/static/active-session.js#L969)
- **Inputs** Card, index and ordered cards
- **Variants** Choice, strength or Cardio
- **States** Current, draggable, running or completed
- **Constraints** Omit moves across the completed boundary. Count both sides once.
- **Alternatives** History links open reports.
- **Example** [static/active-session.js:1032](../app/frontend/static/active-session.js#L1032)
- No live example
- **Consumers** [static/active-session.js:1032](../app/frontend/static/active-session.js#L1032)
- **Verify** `e2e/test_active_navigation.py::test_active_navigation_propagation`

### range-field

Choose a date range without scripting

- Progress · current · [progress/_controls.html:140](../app/frontend/templates/progress/_controls.html#L140)
- **Inputs** Applied range key
- **Variants** Four preset periods, all history or custom
- **States** Selected or visually hidden
- **Constraints** Keep the native value for GET and HTMX.
- **Alternatives** Progress switch enhances the native select.
- **Example** [progress/_filters.html:33](../app/frontend/templates/progress/_filters.html#L33)
- No live example
- **Consumers** [progress/_filters.html:33](../app/frontend/templates/progress/_filters.html#L33)
- **Verify** `e2e/test_progress_visuals.py::test_progress_native_dates`

### rating-save

Save a private discomfort rating

- static/active-session.js · current · [static/active-session.js:584](../app/frontend/static/active-session.js#L584)
- **Inputs** Form and accepted effort identifiers
- **Variants** Clear or rate
- **States** Draft, pending, failed or saved
- **Constraints** Reject stale efforts after Undo.
- **Alternatives** Set save writes result notes.
- **Example** [static/active-session.js:451](../app/frontend/static/active-session.js#L451)
- No live example
- **Consumers** [static/active-session.js:451](../app/frontend/static/active-session.js#L451), [static/active-session.js:647](../app/frontend/static/active-session.js#L647)
- **Verify** `e2e/test_focused_training.py::test_review_rating_keyboard_and_retry`

### recent-sessions

Reopen recent Finished Sessions

- home/_recent.html · current · [home/_recent.html:2](../app/frontend/templates/home/_recent.html#L2)
- **Inputs** Recent account history
- **Variants** Compact session rows or Library link
- **States** Empty or populated
- **Constraints** Keep View all available.
- **Alternatives** Training-day lists all finishes for a specific date.
- **Example** [home/_dashboard.html:28](../app/frontend/templates/home/_dashboard.html#L28)
- No live example
- **Consumers** [home/_dashboard.html:28](../app/frontend/templates/home/_dashboard.html#L28)
- **Verify** `e2e/test_access_and_dashboard.py::test_dashboard_shortcuts_and_empty_state`

### record-amount

Show a record value and improvement

- Progress · current · [progress/_efforts.html:1](../app/frontend/templates/progress/_efforts.html#L1)
- **Inputs** Record, original unit and positive difference
- **Variants** Individual effort or highlights
- **States** Strict improvement
- **Constraints** Keep the recorded precision for load.
- **Alternatives** Comparison tag can show decreases.
- **Example** [progress/_efforts.html:31](../app/frontend/templates/progress/_efforts.html#L31)
- No live example
- **Consumers** [progress/_efforts.html:31](../app/frontend/templates/progress/_efforts.html#L31), [progress/_highlights.html:19](../app/frontend/templates/progress/_highlights.html#L19)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### record-award

Open the session that earned a personal record

- Progress · current · [progress/_highlights.html:4](../app/frontend/templates/progress/_highlights.html#L4)
- **Inputs** Record and tab
- **Variants** Exercise or metric caption
- **States** Recent or full list
- **Constraints** Include the date and previous best.
- **Alternatives** Record amount shows only values.
- **Example** [progress/_highlights.html:62](../app/frontend/templates/progress/_highlights.html#L62)
- No live example
- **Consumers** [progress/_highlights.html:62](../app/frontend/templates/progress/_highlights.html#L62), [progress/_highlights.html:64](../app/frontend/templates/progress/_highlights.html#L64), [progress/_highlights.html:79](../app/frontend/templates/progress/_highlights.html#L79)
- **Verify** `e2e/test_progress_workout_journey.py::test_personal_records_agree_across_exercise_overview_and_finished_session`

### record-dialog

Inspect all personal records in the range

- Progress · current · [progress/_highlights.html:71](../app/frontend/templates/progress/_highlights.html#L71)
- **Inputs** Scoped records and dates
- **Variants** All matching records
- **States** Open or closed
- **Constraints** Use the shared dialog heading for dismissal.
- **Alternatives** History dialog lists attempts.
- **Example** [progress/_highlights.html:71](../app/frontend/templates/progress/_highlights.html#L71)
- No live example
- **Consumers** [progress/_highlights.html:71](../app/frontend/templates/progress/_highlights.html#L71)
- **Verify** `e2e/test_cardio_exercise_progress.py::test_progress_record_dialog`

### record-highlights

Find recent personal records and their reports

- Progress · current · [progress/_highlights.html:33](../app/frontend/templates/progress/_highlights.html#L33)
- **Inputs** Scoped history and tab
- **Variants** Personal or recent
- **States** Baseline, short list or overflow
- **Constraints** Show at most four before the full dialog.
- **Alternatives** Effort records stay with an occurrence.
- **Example** [progress/_exercise.html:188](../app/frontend/templates/progress/_exercise.html#L188)
- No live example
- **Consumers** [progress/_exercise.html:188](../app/frontend/templates/progress/_exercise.html#L188), [progress/_overview.html:82](../app/frontend/templates/progress/_overview.html#L82), [progress/_programs.html:69](../app/frontend/templates/progress/_programs.html#L69), [progress/_workouts.html:53](../app/frontend/templates/progress/_workouts.html#L53)
- **Verify** `e2e/test_progress_workout_journey.py::test_personal_records_agree_across_exercise_overview_and_finished_session`

### record-summary

Read a personal record against its previous best

- progress/_record.html · current · [progress/_record.html:1](../app/frontend/templates/progress/_record.html#L1)
- **Inputs** Record, unit and optional context
- **Variants** Chart or report
- **States** Improvement
- **Constraints** Keep the unit on both values.
- **Alternatives** Report records links to the chart.
- **Example** [sessions/_results.html:64](../app/frontend/templates/sessions/_results.html#L64)
- No live example
- **Consumers** [progress/_exercise_points.html:12](../app/frontend/templates/progress/_exercise_points.html#L12), [progress/_exercise_points.html:19](../app/frontend/templates/progress/_exercise_points.html#L19), [sessions/_results.html:64](../app/frontend/templates/sessions/_results.html#L64)
- **Verify** `e2e/test_cardio_exercise_progress.py::test_saved_result_propagation`

### recovery-actions

Return from an error or recover a rejected submission

- error.html · current · [error.html:26](../app/frontend/templates/error.html#L26)
- **Inputs** Status and optional return URL and label
- **Variants** Login and home, back and catalog, back and home or explicit return
- **States** Unauthorized, missing, stale submission
- **Constraints** Prefer the supplied return destination.
- **Alternatives** sign-in handles login only.
- **Example** [error.html:22](../app/frontend/templates/error.html#L22)
- No live example
- **Consumers** [error.html:22](../app/frontend/templates/error.html#L22)
- **Verify** `tests/test_community_reports.py::test_withdrawn_report_submission_returns_discover_link`

### recovery-fields

Set Program recovery and progression

- Planning editor · current · [components/editor_fields.html:1](../app/frontend/templates/components/editor_fields.html#L1)
- **Inputs** Form, errors and equipment setup labels
- **Variants** Setup choice, rest days and multiline progression
- **States** Flexible, bounded delay, invalid or retained
- **Constraints** Keep the live recovery preview beside rest days.
- **Alternatives** Program basics sets duration.
- **Example** [components/program_editor.html:13](../app/frontend/templates/components/program_editor.html#L13)
- No live example
- **Consumers** [components/program_editor.html:13](../app/frontend/templates/components/program_editor.html#L13)
- **Verify** `e2e/test_ui_regressions.py::test_shared_field_spacing`

### reminder-cadence

Show fields and units for the selected reminder rule

- static/schedule.js · current · [static/schedule.js:70](../app/frontend/static/schedule.js#L70)
- **Inputs** Mode, count scope and applicable inputs
- **Variants** Private or public
- **States** Manual, days, weeks, weekdays or count
- **Constraints** Disable hidden inputs and require a first selection only for visible groups.
- **Alternatives** Personal-schedule-controls focuses daily assignments.
- **Example** [static/schedule.js:99](../app/frontend/static/schedule.js#L99)
- No live example
- **Consumers** [static/schedule.js:99](../app/frontend/static/schedule.js#L99)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### reminder-date

Snooze a due reminder to a selected date

- schedule.css · current · [schedule.css:59](../app/frontend/schedule.css#L59)
- **Inputs** Date constraints and native submit
- **Variants** Inline or in reminder dialog
- **States** Empty, invalid or saving
- **Constraints** Require a date after today.
- **Alternatives** Reminder-fields sets the initial date.
- **Example** [home/_reminders.html:65](../app/frontend/templates/home/_reminders.html#L65)
- No live example
- **Consumers** [home/_reminders.html:65](../app/frontend/templates/home/_reminders.html#L65)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### reminder-dialog

Promote reminder disclosures to a sheet

- components/choice_sheet.html · current · [components/choice_sheet.html:81](../app/frontend/templates/components/choice_sheet.html#L81)
- **Inputs** Heading id, title and description
- **Variants** Actions or private schedule
- **States** Inline, opened or dismissed
- **Constraints** Keep controls in the disclosure until enhancement.
- **Alternatives** Confirmation requires a single decision.
- **Example** [home/_reminders.html:27](../app/frontend/templates/home/_reminders.html#L27)
- No live example
- **Consumers** [home/_reminders.html:27](../app/frontend/templates/home/_reminders.html#L27), [workouts/_reminder.html:42](../app/frontend/templates/workouts/_reminder.html#L42)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### reminder-enhancement

Move existing disclosure controls into a modal

- static/schedule.js · current · [static/schedule.js:24](../app/frontend/static/schedule.js#L24)
- **Inputs** Details, summary and reminder dialog
- **Variants** Action menu or schedule editor
- **States** Inline, modal or returned focus
- **Constraints** Never duplicate form controls.
- **Alternatives** Create-sheet moves creation links.
- **Example** [static/schedule.js:55](../app/frontend/static/schedule.js#L55)
- No live example
- **Consumers** [static/schedule.js:55](../app/frontend/static/schedule.js#L55)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### reminder-fields

Choose a Supplementary cadence, weekdays and preferred placement

- workouts/_reminder.html · current · [workouts/_reminder.html:47](../app/frontend/templates/workouts/_reminder.html#L47)
- **Inputs** Placement rule, recommendation, first date and Selected Programs
- **Variants** Private reminder or publication advice
- **States** Manual, interval, weekdays or Qualifying Session count
- **Constraints** Keep selected scope, dates and overrides private.
- **Alternatives** Personal-schedule assigns Regular Workouts.
- **Example** [workouts/_settings.html:9](../app/frontend/templates/workouts/_settings.html#L9)
- No live example
- **Consumers** [workouts/_settings.html:9](../app/frontend/templates/workouts/_settings.html#L9)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### reminder-list

Group due, upcoming and on-demand placements

- home/_reminders.html · current · [home/_reminders.html:155](../app/frontend/templates/home/_reminders.html#L155)
- **Inputs** Server-ordered groups and active visit
- **Variants** Supplementary panel or manual list
- **States** Empty, due, expanded or collapsed
- **Constraints** Offer pairing only while no other attempt takes priority.
- **Alternatives** Training suggestions cover Regular Workouts.
- **Example** [home/_training.html:76](../app/frontend/templates/home/_training.html#L76)
- No live example
- **Consumers** [home/_training.html:76](../app/frontend/templates/home/_training.html#L76)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### reminder-option

Reveal actions for one reminder

- schedule.css · current · [schedule.css:39](../app/frontend/schedule.css#L39)
- **Inputs** Labeled summary or link
- **Variants** Menu or direct edit
- **States** Closed or open
- **Constraints** Use a direct link for manual placements.
- **Alternatives** Reminder-toggle expands a group.
- **Example** [home/_reminders.html:11](../app/frontend/templates/home/_reminders.html#L11)
- No live example
- **Consumers** [home/_reminders.html:11](../app/frontend/templates/home/_reminders.html#L11), [home/_reminders.html:20](../app/frontend/templates/home/_reminders.html#L20)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### reminder-options

Defer, skip, edit or disable a Supplementary reminder

- home/_reminders.html · current · [home/_reminders.html:5](../app/frontend/templates/home/_reminders.html#L5)
- **Inputs** Placement path, Program, Workout and availability
- **Variants** Action menu or manual edit link
- **States** Due, upcoming, on demand or saving
- **Constraints** Show snooze and skip only when due. Keep the forms usable without scripting.
- **Alternatives** Reminder-fields changes the rule.
- **Example** [home/_reminders.html:149](../app/frontend/templates/home/_reminders.html#L149)
- No live example
- **Consumers** [home/_reminders.html:149](../app/frontend/templates/home/_reminders.html#L149)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### reminder-reset

Confirm a reminder reset before submitting

- static/schedule.js · current · [static/schedule.js:57](../app/frontend/static/schedule.js#L57)
- **Inputs** Hidden reset trigger and confirmation
- **Variants** Dialog or browser confirmation
- **States** Pending or cancelled
- **Constraints** Reveal only after binding. Cancel preserves the rule. Without scripting, show the warning beside the native submitter.
- **Alternatives** Schedule-link clears a week.
- **Example** [static/schedule.js:68](../app/frontend/static/schedule.js#L68)
- No live example
- **Consumers** [static/schedule.js:68](../app/frontend/static/schedule.js#L68)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### reminder-row

Review a Supplementary reminder and start the placement

- home/_reminders.html · current · [home/_reminders.html:111](../app/frontend/templates/home/_reminders.html#L111)
- **Inputs** Workout, Program, due date and estimate
- **Variants** Scheduled or on demand
- **States** Due, upcoming or manual
- **Constraints** Keep Program identity visible even for duplicate names.
- **Alternatives** Workout-suggestion follows the Regular sequence.
- **Example** [home/_reminders.html:175](../app/frontend/templates/home/_reminders.html#L175)
- No live example
- **Consumers** [home/_reminders.html:175](../app/frontend/templates/home/_reminders.html#L175), [home/_reminders.html:179](../app/frontend/templates/home/_reminders.html#L179), [home/_reminders.html:189](../app/frontend/templates/home/_reminders.html#L189)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### reminder-start

Start a Supplementary Workout directly

- home/_reminders.html · current · [home/_reminders.html:96](../app/frontend/templates/home/_reminders.html#L96)
- **Inputs** Personal placement and Program
- **Variants** Compact play icon
- **States** Due or manual
- **Constraints** Keep the placement and Program in the label.
- **Alternatives** Training-action handles Regular recommendations.
- **Example** [home/_reminders.html:147](../app/frontend/templates/home/_reminders.html#L147)
- No live example
- **Consumers** [home/_reminders.html:147](../app/frontend/templates/home/_reminders.html#L147)
- **Verify** `e2e/test_dashboard_visit.py::test_dashboard_visit`

### reminder-summary

Open saved reminder settings from a placement link

- workouts/_reminder.html · current · [workouts/_reminder.html:32](../app/frontend/templates/workouts/_reminder.html#L32)
- **Inputs** Private schedule summary and recommendation
- **Variants** My schedule or Suggested schedule
- **States** Expanded, closed or targeted by URL
- **Constraints** Keep the private disclosure reachable from its fragment.
- **Alternatives** Reminder-options offers quick actions.
- **Example** [workouts/_reminder.html:32](../app/frontend/templates/workouts/_reminder.html#L32)
- No live example
- **Consumers** [home/_reminders.html:12](../app/frontend/templates/home/_reminders.html#L12), [home/_reminders.html:50](../app/frontend/templates/home/_reminders.html#L50), [programs/_details.html:197](../app/frontend/templates/programs/_details.html#L197), [workouts/_reminder.html:32](../app/frontend/templates/workouts/_reminder.html#L32)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### reminder-toggle

Expand a counted reminder group

- home/_reminders.html · current · [home/_reminders.html:1](../app/frontend/templates/home/_reminders.html#L1)
- **Inputs** Label and entries
- **Variants** Upcoming or on demand
- **States** Closed or expanded
- **Constraints** Keep the native summary keyboard accessible.
- **Alternatives** Reminder-options controls a single entry.
- **Example** [home/_reminders.html:178](../app/frontend/templates/home/_reminders.html#L178)
- No live example
- **Consumers** [home/_reminders.html:178](../app/frontend/templates/home/_reminders.html#L178), [home/_reminders.html:188](../app/frontend/templates/home/_reminders.html#L188)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### reminder-weekdays

Select fixed weekdays for a Supplementary Workout

- workouts/_reminder.html · current · [workouts/_reminder.html:1](../app/frontend/templates/workouts/_reminder.html#L1)
- **Inputs** Rule, weekdays and visibility
- **Variants** Initial in the private sheet or short name in a recommendation
- **States** Selected, unselected, keyboard focus
- **Constraints** Expose full weekday names on each checkbox.
- **Alternatives** Personal-schedule assigns a Regular Workout to a weekday.
- **Example** [workouts/_reminder.html:120](../app/frontend/templates/workouts/_reminder.html#L120)
- No live example
- **Consumers** [workouts/_reminder.html:120](../app/frontend/templates/workouts/_reminder.html#L120)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### remove-bookmark

Remove a saved listing from Library

- Library and Discover · current · [components/catalog_card.html:201](../app/frontend/templates/components/catalog_card.html#L201)
- **Inputs** Collection slug, identity, name and return suffix
- **Variants** Program, Workout or Exercise
- **States** Available or unavailable
- **Constraints** Post to the matching listing and preserve the Saved return path.
- **Alternatives** Discover provides a two-way bookmark toggle.
- **Example** [components/catalog_card.html:194](../app/frontend/templates/components/catalog_card.html#L194)
- No live example
- **Consumers** [components/catalog_card.html:194](../app/frontend/templates/components/catalog_card.html#L194)
- **Verify** `e2e/test_library_navigation.py::test_remove_from_filtered_saved_exercises`

### reorder-toggle

Switch queue interaction mode

- static/active-session.js · current · [static/active-session.js:930](../app/frontend/static/active-session.js#L930)
- **Inputs** Enabled flag
- **Variants** Jump or drag
- **States** Pressed or released
- **Constraints** Synchronize help, icon and move controls.
- **Alternatives** Order save persists moves.
- **Example** [static/active-session.js:907](../app/frontend/static/active-session.js#L907)
- No live example
- **Consumers** [static/active-session.js:907](../app/frontend/static/active-session.js#L907), [static/active-session.js:911](../app/frontend/static/active-session.js#L911), [static/active-session.js:916](../app/frontend/static/active-session.js#L916), [static/active-session.js:925](../app/frontend/static/active-session.js#L925)
- **Verify** `e2e/test_active_session_js.py::test_move_unfinished_by_keyboard`

### report-actions

Open the plan or its Progress

- sessions/_report.html · current · [sessions/_report.html:60](../app/frontend/templates/sessions/_report.html#L60)
- **Inputs** Session and Workout identity
- **Variants** Program, Library or Discover
- **States** Plan accessible or listing only
- **Constraints** Carry the return address.
- **Alternatives** Exercise links target individual movements.
- **Example** [sessions/_report.html:121](../app/frontend/templates/sessions/_report.html#L121)
- No live example
- **Consumers** [sessions/_report.html:121](../app/frontend/templates/sessions/_report.html#L121)
- **Verify** `e2e/test_application_journeys.py::test_filter_session_history_and_return`

### report-awards

Identify winning occurrences

- sessions/_results.html · current · [sessions/_results.html:54](../app/frontend/templates/sessions/_results.html#L54)
- **Inputs** Earned records
- **Variants** Strength or Cardio
- **States** One or multiple wins
- **Constraints** Keep records under the winning occurrence.
- **Alternatives** Report records summarizes across movements.
- **Example** [sessions/_results.html:146](../app/frontend/templates/sessions/_results.html#L146)
- No live example
- **Consumers** [sessions/_results.html:146](../app/frontend/templates/sessions/_results.html#L146)
- **Verify** `e2e/test_application_journeys.py::test_session_filters_and_later_record`

### report-comparison

Compare the previous qualifying attempt

- sessions/_report.html · current · [sessions/_report.html:200](../app/frontend/templates/sessions/_report.html#L200)
- **Inputs** Previous link, prescription and saved changes
- **Variants** Time, sets, reps, volume or Cardio
- **States** Changed or unavailable
- **Constraints** Never infer unknown older targets.
- **Alternatives** Report results shows changes per movement.
- **Example** [sessions/_report.html:236](../app/frontend/templates/sessions/_report.html#L236)
- No live example
- **Consumers** [sessions/_report.html:236](../app/frontend/templates/sessions/_report.html#L236)
- **Verify** `e2e/test_application_journeys.py::test_filter_session_history_and_return`

### report-controls

Expand results and open deletion confirmation

- static/session-dialogs.js · current · [static/session-dialogs.js:403](../app/frontend/static/session-dialogs.js#L403)
- **Inputs** Finished Session report
- **Variants** Show all or Delete session
- **States** Ready or expanded
- **Constraints** Keep native disclosures and the confirmation form.
- **Alternatives** History behavior operates on the list.
- **Example** [static/session-dialogs.js:416](../app/frontend/static/session-dialogs.js#L416)
- No live example
- **Consumers** [static/session-dialogs.js:416](../app/frontend/static/session-dialogs.js#L416)
- **Verify** `e2e/test_session_history.py::test_finished_report`

### report-cover

Identify a finished attempt

- sessions/_report.html · current · [sessions/_report.html:87](../app/frontend/templates/sessions/_report.html#L87)
- **Inputs** Workout, local date, status and totals
- **Variants** Program or standalone
- **States** Completed now or reopened
- **Constraints** Use the displayed session name and a bounded cover number.
- **Alternatives** Routine cover describes the editable plan.
- **Example** [sessions/detail.html:18](../app/frontend/templates/sessions/detail.html#L18)
- No live example
- **Consumers** [sessions/detail.html:18](../app/frontend/templates/sessions/detail.html#L18)
- **Verify** `e2e/test_ui_regressions.py::test_ui_screenshots_finish`

### report-dose

Read a captured strength target

- sessions/_results.html · current · [sessions/_results.html:1](../app/frontend/templates/sessions/_results.html#L1)
- **Inputs** Prescription target, rest and notes
- **Variants** Timed or counted with optional side
- **States** Available or absent
- **Constraints** Use the captured target only.
- **Alternatives** Target label supplies the unit and load.
- **Example** [sessions/_results.html:119](../app/frontend/templates/sessions/_results.html#L119)
- No live example
- **Consumers** [sessions/_results.html:119](../app/frontend/templates/sessions/_results.html#L119)
- **Verify** `tests/test_timed_strength.py::test_separate_hold_prescription`

### report-exercise

Inspect one performed Exercise occurrence

- sessions/_results.html · current · [sessions/_results.html:70](../app/frontend/templates/sessions/_results.html#L70)
- **Inputs** Saved card and initial disclosure state
- **Variants** Strength or Cardio
- **States** Complete, partial, skipped or removed
- **Constraints** Retain the saved identity, notes and Progress destination.
- **Alternatives** Active training permits edits.
- **Example** [sessions/_results.html:196](../app/frontend/templates/sessions/_results.html#L196)
- No live example
- **Consumers** [sessions/_results.html:196](../app/frontend/templates/sessions/_results.html#L196)
- **Verify** `e2e/test_application_journeys.py::test_session_filters_and_later_record`

### report-frame

Constrain the Finished Session reading width

- sessions/detail.html · current · [sessions/detail.html:9](../app/frontend/templates/sessions/detail.html#L9)
- **Inputs** Completion flag and local title date
- **Variants** Centered completion or collection detail
- **States** Reopened or just finished
- **Constraints** Only wrap registered calls.
- **Alternatives** Report grid arranges results and follow-up.
- **Example** [sessions/detail.html:9](../app/frontend/templates/sessions/detail.html#L9)
- No live example
- **Consumers** [sessions/detail.html:9](../app/frontend/templates/sessions/detail.html#L9)
- **Verify** `e2e/test_ui_regressions.py::test_ui_screenshots_finish`

### report-grid

Arrange a Finished Session report below the visit handoff

- sessions/_report.html · current · [sessions/_report.html:228](../app/frontend/templates/sessions/_report.html#L228)
- **Inputs** Results with optional records and follow-up
- **Variants** Stacked or two columns
- **States** With or without aside
- **Constraints** Keep the visit handoff ahead of the report.
- **Alternatives** Visit-handoff manages only the next start.
- **Example** [sessions/detail.html:21](../app/frontend/templates/sessions/detail.html#L21)
- No live example
- **Consumers** [sessions/detail.html:21](../app/frontend/templates/sessions/detail.html#L21)
- **Verify** `e2e/test_ui_regressions.py::test_ui_screenshots_finish`

### report-next

Review future targets from a report

- sessions/_report.html · current · [sessions/_report.html:163](../app/frontend/templates/sessions/_report.html#L163)
- **Inputs** Met and logged counts with Workout destination
- **Variants** Program or independent
- **States** None, some or all met
- **Constraints** Only offer review for an editable Workout.
- **Alternatives** Next targets owns the form and confirmation.
- **Example** [sessions/_report.html:234](../app/frontend/templates/sessions/_report.html#L234)
- No live example
- **Consumers** [sessions/_report.html:234](../app/frontend/templates/sessions/_report.html#L234)
- **Verify** `e2e/test_application_journeys.py::test_filter_session_history_and_return`

### report-notes

Read saved session notes

- sessions/_report.html · current · [sessions/_report.html:193](../app/frontend/templates/sessions/_report.html#L193)
- **Inputs** Session notes
- **Variants** Multiline text
- **States** Nonempty only
- **Constraints** Preserve line breaks.
- **Alternatives** Report sets shows individual notes.
- **Example** [sessions/_report.html:235](../app/frontend/templates/sessions/_report.html#L235)
- No live example
- **Consumers** [sessions/_report.html:235](../app/frontend/templates/sessions/_report.html#L235)
- **Verify** `e2e/test_cardio_session.py::test_mobile_mixed_session_records_repeated_cardio_and_strength`

### report-records

Open winning measures from an attempt

- sessions/_report.html · current · [sessions/_report.html:125](../app/frontend/templates/sessions/_report.html#L125)
- **Inputs** Ranked awards and session identity
- **Variants** Strength or Cardio
- **States** Up to four links with overflow count
- **Constraints** Use the chart measure for distance milestones.
- **Alternatives** Report awards lists every record per occurrence.
- **Example** [sessions/_report.html:233](../app/frontend/templates/sessions/_report.html#L233)
- No live example
- **Consumers** [sessions/_report.html:233](../app/frontend/templates/sessions/_report.html#L233)
- **Verify** `e2e/test_application_journeys.py::test_filter_session_history_and_return`

### report-results

Review the ordered Exercise list

- sessions/_results.html · current · [sessions/_results.html:174](../app/frontend/templates/sessions/_results.html#L174)
- **Inputs** Cards, logged count and totals
- **Variants** Single or multiple disclosures
- **States** Open, collapsed, all open or empty
- **Constraints** Expand small reports, first result and winning occurrences.
- **Alternatives** Report exercise handles one occurrence.
- **Example** [sessions/_report.html:239](../app/frontend/templates/sessions/_report.html#L239)
- No live example
- **Consumers** [sessions/_report.html:239](../app/frontend/templates/sessions/_report.html#L239)
- **Verify** `e2e/test_application_journeys.py::test_filter_session_history_and_return`

### report-sets

Read saved set and side outcomes

- sessions/_results.html · current · [sessions/_results.html:17](../app/frontend/templates/sessions/_results.html#L17)
- **Inputs** Session Sets and partial pairs
- **Variants** Reps or holds, together or separate
- **States** Completed, partial or skipped
- **Constraints** Keep notes with their own side.
- **Alternatives** Cardio outcome has no numbered sets.
- **Example** [sessions/_results.html:145](../app/frontend/templates/sessions/_results.html#L145)
- No live example
- **Consumers** [sessions/_results.html:145](../app/frontend/templates/sessions/_results.html#L145)
- **Verify** `tests/test_timed_strength.py::test_separate_hold_prescription`

### report-totals

Separate training time from effort totals

- sessions/_report.html · current · [sessions/_report.html:24](../app/frontend/templates/sessions/_report.html#L24)
- **Inputs** Saved totals and hold seconds
- **Variants** Elapsed, strength, Cardio or mixed
- **States** Recorded or omitted
- **Constraints** Do not sum Cardio into elapsed time.
- **Alternatives** Summary stat formats one value.
- **Example** [sessions/_report.html:120](../app/frontend/templates/sessions/_report.html#L120)
- No live example
- **Consumers** [sessions/_report.html:120](../app/frontend/templates/sessions/_report.html#L120)
- **Verify** `e2e/test_cardio_session.py::test_mobile_mixed_session_records_repeated_cardio_and_strength`

### resistance-review

Confirm resistance after three successful holds

- sessions/_sets.html · current · [sessions/_sets.html:2](../app/frontend/templates/sessions/_sets.html#L2)
- **Inputs** Eligible prescription
- **Variants** Weight and comfort confirmation
- **States** Collapsed, invalid or confirmed
- **Constraints** Fill empty loads only. Logging remains explicit.
- **Alternatives** Use last copies a single effort.
- **Example** [sessions/active.html:48](../app/frontend/templates/sessions/active.html#L48)
- No live example
- **Consumers** [sessions/active.html:48](../app/frontend/templates/sessions/active.html#L48)
- **Verify** `e2e/test_hold_progress.py::test_confirm_resistance_after_three_holds`

### resistance-steps

Adjust the proposed weight by one preferred increment

- workouts/next_targets.html · current · [workouts/next_targets.html:82](../app/frontend/templates/workouts/next_targets.html#L82)
- **Inputs** Target labels and account weight step
- **Variants** Increase and decrease
- **States** Weight supported or omitted
- **Constraints** Keep nudges out of native submission.
- **Alternatives** Target fields allow exact values.
- **Example** [workouts/next_targets.html:79](../app/frontend/templates/workouts/next_targets.html#L79)
- No live example
- **Consumers** [workouts/next_targets.html:79](../app/frontend/templates/workouts/next_targets.html#L79)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### rest-actions

Extend or skip prescribed rest

- sessions/_sets.html · current · [sessions/_sets.html:233](../app/frontend/templates/sessions/_sets.html#L233)
- **Inputs** Countdown and remaining proportion
- **Variants** Wide or compact
- **States** Running or hidden
- **Constraints** Add thirty seconds per extension.
- **Alternatives** Hold timers measure work.
- **Example** [sessions/_sets.html:246](../app/frontend/templates/sessions/_sets.html#L246)
- No live example
- **Consumers** [sessions/_sets.html:246](../app/frontend/templates/sessions/_sets.html#L246)
- **Verify** `e2e/test_active_session_js.py::test_adjust_strength_and_rest`

### rest-advice

Explain the suggested return after rest

- home/_rest.html · current · [home/_rest.html:2](../app/frontend/templates/home/_rest.html#L2)
- **Inputs** Local return date and full days off
- **Variants** Training cover, Program choices or Workout details
- **States** Future return with early start available
- **Constraints** Keep the date advisory.
- **Alternatives** Rest-preview estimates a settings change.
- **Example** [home/_workout_row.html:59](../app/frontend/templates/home/_workout_row.html#L59)
- No live example
- **Consumers** [home/_choices.html:35](../app/frontend/templates/home/_choices.html#L35), [home/_workout_row.html:59](../app/frontend/templates/home/_workout_row.html#L59), [workouts/_details.html:33](../app/frontend/templates/workouts/_details.html#L33)
- **Verify** `e2e/test_training_propagation.py::test_training_propagation`

### rest-clock

Count down, extend or skip prescribed rest

- static/active-session.js · current · [static/active-session.js:1263](../app/frontend/static/active-session.js#L1263)
- **Inputs** Accepted completion time and rest seconds
- **Variants** New or resumed countdown
- **States** Active, extended, skipped or ended
- **Constraints** Key deadlines by effort and completion time. Bound progress to the bar.
- **Alternatives** Hold clocks measure exertion.
- **Example** [static/active-session.js:745](../app/frontend/static/active-session.js#L745)
- No live example
- **Consumers** [static/active-session.js:745](../app/frontend/static/active-session.js#L745)
- **Verify** `e2e/test_active_session_js.py::test_adjust_strength_and_rest`

### rest-marker

Carry the accepted completion time into rest

- sessions/_sets.html · current · [sessions/_sets.html:86](../app/frontend/templates/sessions/_sets.html#L86)
- **Inputs** Saved effort and target
- **Variants** Prescribed seconds
- **States** Unlogged or saved
- **Constraints** Omit when rest is absent.
- **Alternatives** Rest actions show the countdown.
- **Example** [sessions/active.html:79](../app/frontend/templates/sessions/active.html#L79)
- No live example
- **Consumers** [sessions/active.html:79](../app/frontend/templates/sessions/active.html#L79)
- **Verify** `e2e/test_active_session_js.py::test_adjust_strength_and_rest`

### rest-preview

Preview the Return date after a Regular Workout · rest days

- Program Recovery · supporting content inside the one-line input dialog · current · [static/program-detail.js:16](../app/frontend/static/program-detail.js#L16)
- **Inputs** Optional full days off, ISO start date, start label, Session, Rest and Train icons
- **Variants** Last session or hypothetical finish today
- **States** Blank or zero shows no delay, invalid input clears the preview, positive days show Return and up to seven days
- **Constraints** Use UTC day increments and the Program rest input. Leave editing and saving with the parent dialog.
- **Alternatives** Personal-schedule assigns Workouts to days.
- **Example** [programs/_rest_preview.html:7](../app/frontend/templates/programs/_rest_preview.html#L7)
- [Local gallery](http://127.0.0.1:8023/#rest-preview) · [Scenario](gallery/rest-preview.html) · Populated, Empty, Validation error
- **Consumers** [programs/_rest_preview.html:7](../app/frontend/templates/programs/_rest_preview.html#L7)
- **Verify** `e2e/test_program_edit.py::test_edit_program`

### restart-options

Keep personal edits or adopt a revision

- programs/restart_options.html · current · [programs/restart_options.html:10](../app/frontend/templates/programs/restart_options.html#L10)
- **Inputs** Program, listing, ended Run and review digest
- **Variants** Keep, adopt or cancel
- **States** Available, stale or missing update
- **Constraints** Explain lost schedule assignments and submit the selected choice.
- **Alternatives** Run-decisions ends the current Run.
- **Example** [programs/restart.html:6](../app/frontend/templates/programs/restart.html#L6)
- No live example
- **Consumers** [programs/restart.html:6](../app/frontend/templates/programs/restart.html#L6)
- **Verify** `e2e/test_run_journey.py::test_past_programs`

### restart-reminders

Restore selected Supplementary schedules

- programs/restart_options.html · current · [programs/restart_options.html:81](../app/frontend/templates/programs/restart_options.html#L81)
- **Inputs** Placement keys and published and private rules
- **Variants** Per Workout
- **States** Unchecked or selected
- **Constraints** Send only selected defaults with adoption.
- **Alternatives** Routine-selection sets initial reminders.
- **Example** [programs/restart_options.html:51](../app/frontend/templates/programs/restart_options.html#L51)
- No live example
- **Consumers** [programs/restart_options.html:51](../app/frontend/templates/programs/restart_options.html#L51)
- **Verify** `e2e/test_run_journey.py::test_restore_one_recommendation`

### restart-review

Review a published revision before restarting

- programs/restart_options.html · current · [programs/restart_options.html:1](../app/frontend/templates/programs/restart_options.html#L1)
- **Inputs** Program name, update and stale flag
- **Variants** Comparison or unavailable
- **States** Current or stale
- **Constraints** Use revision-review for private changes.
- **Alternatives** Revision-notice shows only public changes.
- **Example** [programs/restart.html:5](../app/frontend/templates/programs/restart.html#L5)
- No live example
- **Consumers** [programs/restart.html:5](../app/frontend/templates/programs/restart.html#L5)
- **Verify** `e2e/test_run_journey.py::test_past_programs`

### result-count

Announce result count and choose layout

- Library and Discover · current · [components/collections.html:153](../app/frontend/templates/components/collections.html#L153)
- **Inputs** Plural collection name, total and Library flag
- **Variants** Grid or List
- **States** Singular, plural, empty or restored
- **Constraints** Use the full count including later pages.
- **Alternatives** Use collection paging to reveal additional results.
- **Example** [components/collections.html:205](../app/frontend/templates/components/collections.html#L205)
- No live example
- **Consumers** [components/collections.html:205](../app/frontend/templates/components/collections.html#L205), [exercises/discover.html:12](../app/frontend/templates/exercises/discover.html#L12), [programs/discover.html:10](../app/frontend/templates/programs/discover.html#L10), [workouts/discover.html:10](../app/frontend/templates/workouts/discover.html#L10)
- **Verify** `e2e/test_library_navigation.py::test_collection_card_hover_and_list_art`

### result-editor

Review and correct a saved effort and discomfort

- sessions/_sets.html · current · [sessions/_sets.html:262](../app/frontend/templates/sessions/_sets.html#L262)
- **Inputs** Selected result, rating and review list
- **Variants** List or correction
- **States** Pending, saved, failed or finished
- **Constraints** Clone actual effort fields and retain drafts on failure.
- **Alternatives** Inline edits do not open a dialog.
- **Example** [sessions/_options.html:107](../app/frontend/templates/sessions/_options.html#L107)
- No live example
- **Consumers** [sessions/_options.html:107](../app/frontend/templates/sessions/_options.html#L107)
- **Verify** `e2e/test_focused_training.py::test_retry_last_result_correction`

### result-history

Browse recent attempts or training weeks

- Progress · current · [progress/_history.html:50](../app/frontend/templates/progress/_history.html#L50)
- **Inputs** Filtered history
- **Variants** Weeks or sessions
- **States** First six or expanded
- **Constraints** Keep the complete table available separately.
- **Alternatives** History dialog lists matching reports.
- **Example** [progress/_exercise.html:191](../app/frontend/templates/progress/_exercise.html#L191)
- No live example
- **Consumers** [progress/_exercise.html:191](../app/frontend/templates/progress/_exercise.html#L191), [progress/_programs.html:71](../app/frontend/templates/progress/_programs.html#L71), [progress/_workouts.html:59](../app/frontend/templates/progress/_workouts.html#L59)
- **Verify** `e2e/test_progress_visuals.py::test_progress_session_history_dialog`

### result-line

Select a saved effort for correction

- sessions/_sets.html · current · [sessions/_sets.html:253](../app/frontend/templates/sessions/_sets.html#L253)
- **Inputs** Saved values, name and note
- **Variants** Session Set or Cardio
- **States** Editable or read only
- **Constraints** Populate text from accepted values only.
- **Alternatives** Report rows never edit training results.
- **Example** [sessions/_sets.html:283](../app/frontend/templates/sessions/_sets.html#L283)
- No live example
- **Consumers** [sessions/_sets.html:283](../app/frontend/templates/sessions/_sets.html#L283)
- **Verify** `e2e/test_focused_training.py::test_review_all_logged`

### resume-action

Resume an Active Session by attempt ID

- components/resume.html · current · [components/resume.html:10](../app/frontend/templates/components/resume.html#L10)
- **Inputs** Session, placement and optional suggested Workout ID
- **Variants** Shell with clock, cover, suggestion, named start conflict or availability guard
- **States** Matching or different Workout
- **Constraints** Identify a different active Workout in the accessible name.
- **Alternatives** Run-pause resumes progression.
- **Example** [home/_workout_row.html:67](../app/frontend/templates/home/_workout_row.html#L67)
- No live example
- **Consumers** [components/resume.html:44](../app/frontend/templates/components/resume.html#L44), [components/resume.html:67](../app/frontend/templates/components/resume.html#L67), [home/_suggestions.html:30](../app/frontend/templates/home/_suggestions.html#L30), [home/_workout_row.html:67](../app/frontend/templates/home/_workout_row.html#L67), [sessions/start_conflict.html:22](../app/frontend/templates/sessions/start_conflict.html#L22)
- **Verify** `e2e/test_resume_link.py::test_resume_from_training_pages`

### resume-links

Return to active attempts above page content

- components/resume.html · current · [components/resume.html:41](../app/frontend/templates/components/resume.html#L41)
- **Inputs** Ordered attempts for this account
- **Variants** Full width on phones
- **States** Single or multiple attempts
- **Constraints** Omit in editors, Dashboard and active training.
- **Alternatives** Dashboard includes saved effort totals.
- **Example** [base.html:45](../app/frontend/templates/base.html#L45)
- No live example
- **Consumers** [base.html:45](../app/frontend/templates/base.html#L45)
- **Verify** `e2e/test_resume_link.py::test_resume_from_training_pages`

### return-review

Restore the all logged review after navigation

- static/active-session.js · current · [static/active-session.js:852](../app/frontend/static/active-session.js#L852)
- **Inputs** Current training selection
- **Variants** Back to review
- **States** Correcting or reviewing
- **Constraints** Reset scroll and focus the summary.
- **Alternatives** Dialog dismissal returns to its opener.
- **Example** [static/active-session.js:879](../app/frontend/static/active-session.js#L879)
- No live example
- **Consumers** [static/active-session.js:879](../app/frontend/static/active-session.js#L879)
- **Verify** `e2e/test_training_review.py::test_training_review_propagation`

### review-dialog

Open review or edit the retained draft

- static/active-session.js · current · [static/active-session.js:865](../app/frontend/static/active-session.js#L865)
- **Inputs** Notes only flag
- **Variants** Workout notes, Finish early or Finish workout
- **States** Blocked, editing or reviewing
- **Constraints** Reset unfinished disclosure and focus the notes when requested.
- **Alternatives** Timer decision follows confirmation.
- **Example** [static/active-session.js:878](../app/frontend/static/active-session.js#L878)
- No live example
- **Consumers** [static/active-session.js:878](../app/frontend/static/active-session.js#L878), [static/active-session.js:900](../app/frontend/static/active-session.js#L900), [static/active-session.js:1173](../app/frontend/static/active-session.js#L1173), [static/active-session.js:1174](../app/frontend/static/active-session.js#L1174)
- **Verify** `e2e/test_training_review.py::test_training_review_propagation`

### review-events

Connect Finish and Back to review

- static/active-session.js · current · [static/active-session.js:877](../app/frontend/static/active-session.js#L877)
- **Inputs** Header form, review dialog and return button
- **Variants** Header and summary
- **States** Opened or submitted
- **Constraints** Close review on submission before the running timer decision.
- **Alternatives** Training menu opens notes separately.
- **Example** [static/active-session.js:882](../app/frontend/static/active-session.js#L882)
- No live example
- **Consumers** [static/active-session.js:882](../app/frontend/static/active-session.js#L882)
- **Verify** `e2e/test_training_review.py::test_training_review_propagation`

### review-list

Build the logged Exercise list in training order

- static/active-session.js · current · [static/active-session.js:836](../app/frontend/static/active-session.js#L836)
- **Inputs** Ordered Exercise cards
- **Variants** Review button for each occurrence
- **States** Initial or rebuilt
- **Constraints** Clone logged entries and connect each to its own result editor.
- **Alternatives** Exercise order lists include unfinished work.
- **Example** [static/active-session.js:1066](../app/frontend/static/active-session.js#L1066)
- No live example
- **Consumers** [static/active-session.js:1066](../app/frontend/static/active-session.js#L1066)
- **Verify** `e2e/test_training_review.py::test_training_review_propagation`

### review-return

Go back to review after revisiting an Exercise

- sessions/_review.html · current · [sessions/_review.html:44](../app/frontend/templates/sessions/_review.html#L44)
- **Inputs** Completion and correction state
- **Variants** Back to review
- **States** Hidden or available
- **Constraints** Restore summary focus without scrolling past it.
- **Alternatives** Keep training dismisses a dialog.
- **Example** [sessions/_review.html:41](../app/frontend/templates/sessions/_review.html#L41)
- No live example
- **Consumers** [sessions/_review.html:41](../app/frontend/templates/sessions/_review.html#L41)
- **Verify** `e2e/test_training_review.py::test_training_review_propagation`

### review-totals

Compare accepted totals before Finish

- sessions/_review.html · current · [sessions/_review.html:1](../app/frontend/templates/sessions/_review.html#L1)
- **Inputs** Duration, sets, volume, holds, Cardio time, distance and calories
- **Variants** All exercises logged and Finish
- **States** Elapsed only or populated
- **Constraints** Hide missing measurements. Refresh both displays after correction.
- **Alternatives** Report metrics come from the Finished Session.
- **Example** [sessions/_review.html:38](../app/frontend/templates/sessions/_review.html#L38)
- No live example
- **Consumers** [sessions/_review.html:38](../app/frontend/templates/sessions/_review.html#L38), [sessions/_review.html:110](../app/frontend/templates/sessions/_review.html#L110)
- **Verify** `e2e/test_training_review.py::test_training_review_propagation`

### review-values

Refresh saved totals, pending work and draft warnings

- static/active-session.js · current · [static/active-session.js:761](../app/frontend/static/active-session.js#L761)
- **Inputs** Accepted values and current fields
- **Variants** All logged, Finish, discard and timer decision
- **States** Skipped, paused, dirty or complete
- **Constraints** Count accepted values only and keep repeated efforts distinct.
- **Alternatives** Report totals use historical values.
- **Example** [static/active-session.js:752](../app/frontend/static/active-session.js#L752)
- No live example
- **Consumers** [static/active-session.js:752](../app/frontend/static/active-session.js#L752), [static/active-session.js:849](../app/frontend/static/active-session.js#L849), [static/active-session.js:872](../app/frontend/static/active-session.js#L872), [static/active-session.js:903](../app/frontend/static/active-session.js#L903), [static/active-session.js:1069](../app/frontend/static/active-session.js#L1069)
- **Verify** `e2e/test_focused_training.py::test_review_waits_for_prior_sets`

### reviewed-details

Read guidance from a reviewed Exercise revision

- exercises/_source.html · current · [exercises/_source.html:11](../app/frontend/templates/exercises/_source.html#L11)
- **Inputs** Description, instructions and video URL
- **Variants** Prescribed option or source comparison
- **States** Missing, text or demo
- **Constraints** Render only the revision selected by the caller.
- **Alternatives** Exercise factsheet shows the current movement.
- **Example** [workouts/_positions.html:293](../app/frontend/templates/workouts/_positions.html#L293)
- No live example
- **Consumers** [workouts/_positions.html:293](../app/frontend/templates/workouts/_positions.html#L293), [workouts/review.html:72](../app/frontend/templates/workouts/review.html#L72)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### revision-changes

Read revision differences including unchanged sections

- Community publication and review · current · [programs/_revision_changes.html:1](../app/frontend/templates/programs/_revision_changes.html#L1)
- **Inputs** Ordered lines
- **Variants** Public or personal comparison
- **States** Changes or none
- **Constraints** Preserve multiline descriptions.
- **Alternatives** Revision review groups these lists.
- **Example** [programs/_comparison.html:23](../app/frontend/templates/programs/_comparison.html#L23)
- No live example
- **Consumers** [programs/_comparison.html:23](../app/frontend/templates/programs/_comparison.html#L23), [programs/_preview.html:50](../app/frontend/templates/programs/_preview.html#L50)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### revision-notice

Explain available publication changes before restart

- Library and Discover · current · [programs/_preview.html:36](../app/frontend/templates/programs/_preview.html#L36)
- **Inputs** Comparison with old and current revisions
- **Variants** Initial or numbered revision
- **States** Absent or update available
- **Constraints** Show comparison without adopting it.
- **Alternatives** Run decisions belong to restart.
- **Example** [programs/_preview.html:8](../app/frontend/templates/programs/_preview.html#L8)
- No live example
- **Consumers** [programs/_preview.html:8](../app/frontend/templates/programs/_preview.html#L8)
- **Verify** `e2e/test_catalog_journeys.py::test_community_revision_withdraw_and_republish_on_phone_and_desktop`

### revision-review

Compare Program changes before choosing a Run

- Community publication and review · current · [programs/_comparison.html:1](../app/frontend/templates/programs/_comparison.html#L1)
- **Inputs** Reviewed update and stale flag
- **Variants** Grouped changes or warning
- **States** Available, stale or unavailable
- **Constraints** Keep private comparison distinct from public changes.
- **Alternatives** Revision notice summarizes published changes.
- **Example** [programs/restart_options.html:6](../app/frontend/templates/programs/restart_options.html#L6)
- No live example
- **Consumers** [programs/restart_options.html:6](../app/frontend/templates/programs/restart_options.html#L6)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### routine-cover

Identify the Workout, role and workload

- workouts/_details.html · current · [workouts/_details.html:1](../app/frontend/templates/workouts/_details.html#L1)
- **Inputs** Workout, Program, user, prescription and visit context
- **Variants** Library, Regular or Supplementary
- **States** Available, paused or archived
- **Constraints** Count positions once and constrain the artwork index.
- **Alternatives** Workout cover summarizes a template without live actions.
- **Example** [workouts/detail.html:27](../app/frontend/templates/workouts/detail.html#L27)
- No live example
- **Consumers** [workouts/detail.html:27](../app/frontend/templates/workouts/detail.html#L27)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### routine-latest

Open the last Session for this Workout

- workouts/_details.html · current · [workouts/_details.html:169](../app/frontend/templates/workouts/_details.html#L169)
- **Inputs** Latest Session summary and Workout cover
- **Variants** Strength totals, hold time and cardio measures
- **States** Completed or omitted
- **Constraints** Use the historical title when present.
- **Alternatives** Option history compares one Exercise.
- **Example** [workouts/detail.html:29](../app/frontend/templates/workouts/detail.html#L29)
- No live example
- **Consumers** [workouts/detail.html:29](../app/frontend/templates/workouts/detail.html#L29)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### routine-layout

Inspect Exercise order beside muscle focus

- workouts/_positions.html · current · [workouts/_positions.html:1](../app/frontend/templates/workouts/_positions.html#L1)
- **Inputs** Ordered prescription rows, equipment status, draft and path
- **Variants** Read-only or editable
- **States** Empty, populated, unmatched or archived
- **Constraints** Keep choices in the same position.
- **Alternatives** Workout layout is for unsaved drafts.
- **Example** [workouts/detail.html:32](../app/frontend/templates/workouts/detail.html#L32)
- No live example
- **Consumers** [workouts/detail.html:32](../app/frontend/templates/workouts/detail.html#L32)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### routine-links

Open Progress or manage the relationship to Library

- workouts/_details.html · current · [workouts/_details.html:71](../app/frontend/templates/workouts/_details.html#L71)
- **Inputs** Workout, parent Program, path and availability
- **Variants** Save, source review or assignment
- **States** Independent, linked, unlinked or archived
- **Constraints** Return Progress to this exact placement.
- **Alternatives** Catalog actions copy published versions.
- **Example** [workouts/_details.html:30](../app/frontend/templates/workouts/_details.html#L30)
- No live example
- **Consumers** [workouts/_details.html:30](../app/frontend/templates/workouts/_details.html#L30)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### routine-option

Identify a movement and open its details

- workouts/_positions.html · current · [workouts/_positions.html:83](../app/frontend/templates/workouts/_positions.html#L83)
- **Inputs** Row, prescription, ordering and preferred flags
- **Variants** Anatomy or cardio icon
- **States** Collapsed, expanded or preferred
- **Constraints** Use the prescribed name and distinct Exercise identity.
- **Alternatives** Preview position is read-only.
- **Example** [workouts/_positions.html:78](../app/frontend/templates/workouts/_positions.html#L78)
- No live example
- **Consumers** [workouts/_positions.html:78](../app/frontend/templates/workouts/_positions.html#L78)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### routine-position

Group alternatives at a prescribed position

- workouts/_positions.html · current · [workouts/_positions.html:61](../app/frontend/templates/workouts/_positions.html#L61)
- **Inputs** Position, options and preferred selection
- **Variants** One movement or multiple choices
- **States** Single, preferred or fallback
- **Constraints** Only the first option carries ordering controls.
- **Alternatives** Workout position manages draft alternatives.
- **Example** [workouts/_positions.html:35](../app/frontend/templates/workouts/_positions.html#L35)
- No live example
- **Consumers** [workouts/_positions.html:35](../app/frontend/templates/workouts/_positions.html#L35)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### routine-selection

Choose Tendon Health reminders before following

- programs/_routine_selection.html · current · [programs/_routine_selection.html:2](../app/frontend/templates/programs/_routine_selection.html#L2)
- **Inputs** Published areas, intervals and keys
- **Variants** Focused and combined routines
- **States** On demand or checked with interval and optional first date
- **Constraints** Submit choices through setup-form.
- **Alternatives** Restart-reminders restores an existing recommendation.
- **Example** [programs/_preview.html:18](../app/frontend/templates/programs/_preview.html#L18)
- No live example
- **Consumers** [programs/_preview.html:18](../app/frontend/templates/programs/_preview.html#L18)
- **Verify** `e2e/test_tendon_health.py::test_tendon_health`

### routine-start

Start or restore the current Workout

- workouts/_details.html · current · [workouts/_details.html:39](../app/frontend/templates/workouts/_details.html#L39)
- **Inputs** Run status, estimate, due pair and placements
- **Variants** Independent, scheduled, paired, follow or restore
- **States** Ready, paused, archived or unavailable
- **Constraints** Start only when the server allows the selected role.
- **Alternatives** Workout start handles catalog attempts.
- **Example** [workouts/_details.html:29](../app/frontend/templates/workouts/_details.html#L29)
- No live example
- **Consumers** [workouts/_details.html:29](../app/frontend/templates/workouts/_details.html#L29)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### routine-targets

Read sets, effort, rest, units and notes

- workouts/_positions.html · current · [workouts/_positions.html:116](../app/frontend/templates/workouts/_positions.html#L116)
- **Inputs** Option row, prescription and accessible name
- **Variants** Strength or cardio summary
- **States** Reps, timed, sided, weighted or measured
- **Constraints** Keep zero rest visible.
- **Alternatives** Target label supplies compact text only.
- **Example** [workouts/_positions.html:108](../app/frontend/templates/workouts/_positions.html#L108)
- No live example
- **Consumers** [workouts/_positions.html:108](../app/frontend/templates/workouts/_positions.html#L108)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### run-decisions

Confirm stop, completion or archive

- programs/_runs.html · current · [programs/_runs.html:68](../app/frontend/templates/programs/_runs.html#L68)
- **Inputs** Run number, expected identity and original or copy
- **Variants** Stop following, complete Run or archive
- **States** Confirm or cancel
- **Constraints** Use confirmation and send the expected Run.
- **Alternatives** Restart-options restores a closed plan.
- **Example** [programs/detail.html:14](../app/frontend/templates/programs/detail.html#L14)
- No live example
- **Consumers** [programs/detail.html:14](../app/frontend/templates/programs/detail.html#L14)
- **Verify** `e2e/test_run_journey.py::test_past_programs`

### run-dialogs

Open Run history or a guarded confirmation

- static/program-detail.js · current · [static/program-detail.js:1](../app/frontend/static/program-detail.js#L1)
- **Inputs** Run dialog triggers
- **Variants** History or decision
- **States** Disabled, open or dismissed
- **Constraints** Allow native focus return.
- **Alternatives** Program-preferences resets editable fields.
- **Example** [static/program-detail.js:13](../app/frontend/static/program-detail.js#L13)
- No live example
- **Consumers** [static/program-detail.js:13](../app/frontend/static/program-detail.js#L13)
- **Verify** `e2e/test_run_journey.py::test_past_programs`

### run-history

Inspect previous Runs and open their Progress

- programs/_runs.html · current · [programs/_runs.html:1](../app/frontend/templates/programs/_runs.html#L1)
- **Inputs** Attempts, dates, session counts and local timezone
- **Variants** Current or historical
- **States** Empty, paused, stopped, completed or archived
- **Constraints** Return to the same Program from Progress.
- **Alternatives** Run-status shows the current attempt.
- **Example** [programs/detail.html:13](../app/frontend/templates/programs/detail.html#L13)
- No live example
- **Consumers** [programs/detail.html:13](../app/frontend/templates/programs/detail.html#L13)
- **Verify** `e2e/test_run_journey.py::test_past_programs`

### run-pause

Pause or resume the current Program Run

- programs/_pause.html · current · [programs/_pause.html:4](../app/frontend/templates/programs/_pause.html#L4)
- **Inputs** Program, server action, return path and compact header flag
- **Variants** Icon with visible or accessible label
- **States** Available, blocked by Active Session or saving
- **Constraints** Guard pause only and keep the current destination.
- **Alternatives** Run-decisions ends an attempt.
- **Example** [programs/_run.html:26](../app/frontend/templates/programs/_run.html#L26)
- No live example
- **Consumers** [programs/_details.html:61](../app/frontend/templates/programs/_details.html#L61), [programs/_run.html:26](../app/frontend/templates/programs/_run.html#L26)
- **Verify** `e2e/test_program_controls.py::test_program_propagation`

### run-status

Show Program week and availability

- programs/_run.html · current · [programs/_run.html:5](../app/frontend/templates/programs/_run.html#L5)
- **Inputs** Program status and compact header flag
- **Variants** Dashboard, Current, Program and paused Workout
- **States** Ready, provisional, established or paused
- **Constraints** Use server week and do not offer pause during provisional training.
- **Alternatives** Run-history links past attempts.
- **Example** [programs/_details.html:49](../app/frontend/templates/programs/_details.html#L49)
- No live example
- **Consumers** [home/_program.html:26](../app/frontend/templates/home/_program.html#L26), [programs/_details.html:49](../app/frontend/templates/programs/_details.html#L49), [workouts/_details.html:53](../app/frontend/templates/workouts/_details.html#L53)
- **Verify** `e2e/test_program_controls.py::test_program_propagation`

### running-effort

Find the active effort for Finish

- static/cardio-timers.js · current · [static/cardio-timers.js:21](../app/frontend/static/cardio-timers.js#L21)
- **Inputs** Current snapshot and visible controls
- **Variants** Hold or Cardio
- **States** Running or absent
- **Constraints** Ignore replaced choices.
- **Alternatives** Session clock is independent.
- **Example** [static/cardio-timers.js:285](../app/frontend/static/cardio-timers.js#L285)
- No live example
- **Consumers** [static/cardio-timers.js:285](../app/frontend/static/cardio-timers.js#L285), [static/cardio-timers.js:306](../app/frontend/static/cardio-timers.js#L306)
- **Verify** `e2e/test_hold_timer.py::test_mobile_hold_and_cardio`

### saved-bar

Edit or undo the latest eligible result

- sessions/_sets.html · current · [sessions/_sets.html:218](../app/frontend/templates/sessions/_sets.html#L218)
- **Inputs** Session ID
- **Variants** Strength or Cardio
- **States** Hidden, available or undoing
- **Constraints** Use only the server supplied undo destination.
- **Alternatives** Result lists can edit older efforts.
- **Example** [sessions/active.html:104](../app/frontend/templates/sessions/active.html#L104)
- No live example
- **Consumers** [sessions/active.html:104](../app/frontend/templates/sessions/active.html#L104)
- **Verify** `e2e/test_focused_training.py::test_undo_reopens_final_set_and_keeps_sibling_draft`

### saved-event

Announce accepted result revisions

- static/active-session.js · current · [static/active-session.js:31](../app/frontend/static/active-session.js#L31)
- **Inputs** Row and response headers
- **Variants** Set or Cardio
- **States** Accepted or corrected
- **Constraints** Forward the authoritative Undo ID.
- **Alternatives** Live status provides visible messages.
- **Example** [static/active-session.js:187](../app/frontend/static/active-session.js#L187)
- No live example
- **Consumers** [static/active-session.js:187](../app/frontend/static/active-session.js#L187), [static/active-session.js:370](../app/frontend/static/active-session.js#L370)
- **Verify** `e2e/test_application_journeys.py::test_active_workout_logs_set_and_finishes_session`

### saved-grid

Review bookmarked results with removal controls

- Library · current · [components/library_cards.html:1](../app/frontend/templates/components/library_cards.html#L1)
- **Inputs** Collection and saved items
- **Variants** Exercise list or plan articles
- **States** Available or unavailable
- **Constraints** Unavailable Programs have separate removal rows.
- **Alternatives** Personal grid contains private originals.
- **Example** [programs/saved.html:13](../app/frontend/templates/programs/saved.html#L13)
- No live example
- **Consumers** [exercises/collection.html:12](../app/frontend/templates/exercises/collection.html#L12), [programs/saved.html:13](../app/frontend/templates/programs/saved.html#L13), [workouts/saved.html:12](../app/frontend/templates/workouts/saved.html#L12)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### saved-measurements

Read saved Cardio measurements and notes

- sessions/_cardio.html · current · [sessions/_cardio.html:137](../app/frontend/templates/sessions/_cardio.html#L137)
- **Inputs** Result and editable flag
- **Variants** Pending editable result or read-only
- **States** Awaiting effort, saved or corrected
- **Constraints** Reserve the notes destination for live updates.
- **Alternatives** Cardio prescription shows the original targets.
- **Example** [sessions/_cardio.html:110](../app/frontend/templates/sessions/_cardio.html#L110)
- No live example
- **Consumers** [sessions/_cardio.html:110](../app/frontend/templates/sessions/_cardio.html#L110), [sessions/_cardio.html:164](../app/frontend/templates/sessions/_cardio.html#L164)
- **Verify** `e2e/test_cardio_exercise_progress.py::test_saved_result_propagation`

### saved-message

Summarize the latest result

- static/session-review.js · current · [static/session-review.js:19](../app/frontend/static/session-review.js#L19)
- **Inputs** Row and time formatter
- **Variants** Set or Cardio duration
- **States** New or resumed
- **Constraints** Keep the saved units.
- **Alternatives** Result lines also include notes.
- **Example** [static/active-session.js:685](../app/frontend/static/active-session.js#L685)
- No live example
- **Consumers** [static/active-session.js:685](../app/frontend/static/active-session.js#L685)
- **Verify** `e2e/test_focused_training.py::test_undo_reopens_final_set_and_keeps_sibling_draft`

### saved-values

Describe the saved result in review

- static/session-review.js · current · [static/session-review.js:7](../app/frontend/static/session-review.js#L7)
- **Inputs** Accepted fields or measurements
- **Variants** Kg, reps, seconds or Cardio
- **States** Values or logged without measures
- **Constraints** Read default values to exclude drafts.
- **Alternatives** The saved message also includes a name.
- **Example** [static/session-review.js:22](../app/frontend/static/session-review.js#L22)
- No live example
- **Consumers** [static/session-review.js:22](../app/frontend/static/session-review.js#L22), [static/session-review.js:221](../app/frontend/static/session-review.js#L221), [static/session-review.js:225](../app/frontend/static/session-review.js#L225)
- **Verify** `e2e/test_focused_training.py::test_review_all_logged`

### saving

Mark an action as saving without changing its name

- Shared controls · current · [static/account.js:174](../app/frontend/static/account.js#L174)
- **Inputs** Submit button and pending flag
- **Variants** Optional data-saving status
- **States** Disabled during save, enabled on failure
- **Constraints** Check disabled before starting the write.
- **Alternatives** native-save for ordinary POST
- **Example** [static/program-draft.js:318](../app/frontend/static/program-draft.js#L318)
- No live example
- **Consumers** [static/account.js:125](../app/frontend/static/account.js#L125), [static/account.js:136](../app/frontend/static/account.js#L136), [static/account.js:192](../app/frontend/static/account.js#L192), [static/account.js:201](../app/frontend/static/account.js#L201), [static/account.js:260](../app/frontend/static/account.js#L260), [static/private-editor.js:30](../app/frontend/static/private-editor.js#L30), [static/private-editor.js:48](../app/frontend/static/private-editor.js#L48), [static/program-draft.js:318](../app/frontend/static/program-draft.js#L318), [static/program-draft.js:363](../app/frontend/static/program-draft.js#L363), [static/progress.js:158](../app/frontend/static/progress.js#L158), [static/progress.js:208](../app/frontend/static/progress.js#L208), [static/session-dialogs.js:236](../app/frontend/static/session-dialogs.js#L236), [static/workout-draft.js:569](../app/frontend/static/workout-draft.js#L569), [static/workout-draft.js:608](../app/frontend/static/workout-draft.js#L608)
- **Verify** `e2e/test_ui_regressions.py::test_busy_submit_once`

### schedule-actions

Wrap schedule actions in a narrow sheet

- schedule.css · current · [schedule.css:18](../app/frontend/schedule.css#L18)
- **Inputs** Native actions
- **Variants** Default or tighter reminder spacing
- **States** One or multiple actions
- **Constraints** Allow wrapping for large text.
- **Alternatives** Run-actions groups Program decisions.
- **Example** [home/_schedule.html:46](../app/frontend/templates/home/_schedule.html#L46)
- No live example
- **Consumers** [components/choice_sheet.html:45](../app/frontend/templates/components/choice_sheet.html#L45), [home/_schedule.html:46](../app/frontend/templates/home/_schedule.html#L46), [workouts/_reminder.html:184](../app/frontend/templates/workouts/_reminder.html#L184)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### schedule-controls

Enable schedule editors and paired starts

- components/schedule.html · current · [components/schedule.html:10](../app/frontend/templates/components/schedule.html#L10)
- **Inputs** Page containing Personal or Supplementary controls
- **Variants** Dashboard, Current or detail
- **States** Deferred enhancement
- **Constraints** Load once after the server renders available choices.
- **Alternatives** Training suggestions manage recommendations.
- **Example** [home/_training.html:81](../app/frontend/templates/home/_training.html#L81)
- No live example
- **Consumers** [home/_training.html:81](../app/frontend/templates/home/_training.html#L81), [programs/_preferences.html:113](../app/frontend/templates/programs/_preferences.html#L113), [workouts/detail.html:25](../app/frontend/templates/workouts/detail.html#L25)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### schedule-description

Explain the next step in a training sheet

- schedule.css · current · [schedule.css:2](../app/frontend/schedule.css#L2)
- **Inputs** Plain explanatory paragraph
- **Variants** Day, reminder, plan or confirmation
- **States** Visible on open
- **Constraints** Keep controls outside the paragraph.
- **Alternatives** Feedback announces submission.
- **Example** [home/_arrange.html:18](../app/frontend/templates/home/_arrange.html#L18)
- No live example
- **Consumers** [components/choice_sheet.html:39](../app/frontend/templates/components/choice_sheet.html#L39), [components/choice_sheet.html:85](../app/frontend/templates/components/choice_sheet.html#L85), [home/_arrange.html:18](../app/frontend/templates/home/_arrange.html#L18), [home/_schedule.html:13](../app/frontend/templates/home/_schedule.html#L13), [home/_week.html:30](../app/frontend/templates/home/_week.html#L30)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### schedule-link

Clear or reset schedule choices

- schedule.css · current · [schedule.css:26](../app/frontend/schedule.css#L26)
- **Inputs** Native button
- **Variants** Reset week, clear assignments or reset reminder
- **States** Ready or saving
- **Constraints** Keep immediate reset distinct from a saved change.
- **Alternatives** Schedule-save persists new choices.
- **Example** [home/_schedule.html:49](../app/frontend/templates/home/_schedule.html#L49)
- No live example
- **Consumers** [home/_schedule.html:49](../app/frontend/templates/home/_schedule.html#L49), [home/_schedule.html:56](../app/frontend/templates/home/_schedule.html#L56), [workouts/_reminder.html:190](../app/frontend/templates/workouts/_reminder.html#L190), [workouts/_reminder.html:199](../app/frontend/templates/workouts/_reminder.html#L199)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### schedule-save

Save a private schedule once

- components/schedule.html · current · [components/schedule.html:1](../app/frontend/templates/components/schedule.html#L1)
- **Inputs** Native form with server destination
- **Variants** Regular assignments or Supplementary cadence
- **States** Ready or saving
- **Constraints** Keep the live status in the submitted form.
- **Alternatives** A public recommendation submits a named action.
- **Example** [home/_schedule.html:60](../app/frontend/templates/home/_schedule.html#L60)
- No live example
- **Consumers** [home/_schedule.html:60](../app/frontend/templates/home/_schedule.html#L60), [workouts/_reminder.html:185](../app/frontend/templates/workouts/_reminder.html#L185)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### scheduled-copies

Start a scheduled copy from its Library source

- workouts/_details.html · current · [workouts/_details.html:222](../app/frontend/templates/workouts/_details.html#L222)
- **Inputs** Available Supplementary placements
- **Variants** Program and day labeled starts
- **States** Available or omitted
- **Constraints** Route to the chosen placement, preserving schedule credit.
- **Alternatives** Routine start offers the independent choice.
- **Example** [workouts/detail.html:30](../app/frontend/templates/workouts/detail.html#L30)
- No live example
- **Consumers** [workouts/detail.html:30](../app/frontend/templates/workouts/detail.html#L30)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### scope-field

Restrict Exercise history by plan

- Progress · current · [progress/_filters.html:199](../app/frontend/templates/progress/_filters.html#L199)
- **Inputs** Label, choices and selected ID
- **Variants** Program or Workout
- **States** All, selected or archived
- **Constraints** Clear dependent values when changing the parent choice.
- **Alternatives** Workout field selects the primary subject.
- **Example** [progress/_filters.html:190](../app/frontend/templates/progress/_filters.html#L190)
- [Local gallery](http://127.0.0.1:8023/#scope-field) · [Scenario](gallery/scope-field.html) · All, Filtered
- **Consumers** [progress/_filters.html:190](../app/frontend/templates/progress/_filters.html#L190), [progress/_filters.html:191](../app/frontend/templates/progress/_filters.html#L191)
- **Verify** `e2e/test_progress_visuals.py::test_progress_controls_and_scoped_records`

### scope-toggle

Show or hide secondary filters on phones

- Progress · current · [progress/_controls.html:123](../app/frontend/templates/progress/_controls.html#L123)
- **Inputs** Whether a scope is active
- **Variants** Program Run or Exercise scope
- **States** Expanded or collapsed
- **Constraints** Keep applied choices expanded after a swap.
- **Alternatives** Progress switch applies a value.
- **Example** [progress/_filters.html:104](../app/frontend/templates/progress/_filters.html#L104)
- No live example
- **Consumers** [progress/_filters.html:104](../app/frontend/templates/progress/_filters.html#L104), [progress/_filters.html:175](../app/frontend/templates/progress/_filters.html#L175)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

### secondary-action

Offer a secondary or cancel action

- Shared controls · current · [base.css:178](../app/frontend/base.css#L178)
- **Inputs** Native link or button and text
- **Variants** Use data-timer-action for hold Start emphasis and data-cardio-action for inline saving. Use data-review for the Finish launcher, data-training-close for dialogs, data-session-control for round header actions, data-running-effort for timer return, data-history for Library recovery, data-more for hidden paging or data-on-cover with optional progress alignment over report artwork. Quiet .btn-ghost, data-schedule-action for reset cancellation, data-run-action compact for icon-only Pause and Resume, data-target-action with optional data-nudge for next targets, compact data-order links or movement controls with add emphasis, compact preview return, rounded data-pill for paired archive and restore, data-wrap for long action names, data-report for a full-width phone submission, data-replacement for an inline swap icon or emphasized .btn-ghost-accent
- **States** Focus, hover, pressed, disabled, destructive
- **Constraints** Use data-destructive only on explicit destructive submits.
- **Alternatives** Primary action for save
- **Example** [components/draft_actions.html:27](../app/frontend/templates/components/draft_actions.html#L27)
- [Local gallery](http://127.0.0.1:8023/#secondary-action) · [Scenario](gallery/secondary-action.html) · Cancel, Accent
- **Consumers** [components/choice_sheet.html:56](../app/frontend/templates/components/choice_sheet.html#L56), [components/collections.html:145](../app/frontend/templates/components/collections.html#L145), [components/discovery.html:21](../app/frontend/templates/components/discovery.html#L21), [components/draft_actions.html:27](../app/frontend/templates/components/draft_actions.html#L27), [components/draft_actions.html:84](../app/frontend/templates/components/draft_actions.html#L84), [components/forms.html:6](../app/frontend/templates/components/forms.html#L6), [components/forms.html:13](../app/frontend/templates/components/forms.html#L13), [components/picker.html:93](../app/frontend/templates/components/picker.html#L93), [components/private_exercises.html:54](../app/frontend/templates/components/private_exercises.html#L54), [components/private_exercises.html:74](../app/frontend/templates/components/private_exercises.html#L74), [components/publication.html:54](../app/frontend/templates/components/publication.html#L54), [components/publication.html:71](../app/frontend/templates/components/publication.html#L71), [components/publication.html:123](../app/frontend/templates/components/publication.html#L123), [components/schedule.html:60](../app/frontend/templates/components/schedule.html#L60), [components/workout_editor.html:86](../app/frontend/templates/components/workout_editor.html#L86), [components/workout_editor.html:106](../app/frontend/templates/components/workout_editor.html#L106), [components/workout_editor.html:117](../app/frontend/templates/components/workout_editor.html#L117), [error.html:41](../app/frontend/templates/error.html#L41), [error.html:47](../app/frontend/templates/error.html#L47), [error.html:60](../app/frontend/templates/error.html#L60), [exercises/_pagination.html:12](../app/frontend/templates/exercises/_pagination.html#L12), [exercises/_pagination.html:25](../app/frontend/templates/exercises/_pagination.html#L25), [exercises/_preview.html:60](../app/frontend/templates/exercises/_preview.html#L60), [exercises/_preview.html:105](../app/frontend/templates/exercises/_preview.html#L105), [exercises/_preview.html:137](../app/frontend/templates/exercises/_preview.html#L137), [exercises/_preview.html:143](../app/frontend/templates/exercises/_preview.html#L143), [exercises/_publication.html:17](../app/frontend/templates/exercises/_publication.html#L17), [exercises/_publication.html:32](../app/frontend/templates/exercises/_publication.html#L32), [exercises/_source.html:25](../app/frontend/templates/exercises/_source.html#L25), [home/_recent.html:14](../app/frontend/templates/home/_recent.html#L14), [home/_suggestions.html:49](../app/frontend/templates/home/_suggestions.html#L49), [home/_workout_row.html:75](../app/frontend/templates/home/_workout_row.html#L75), [programs/_details.html:55](../app/frontend/templates/programs/_details.html#L55), [programs/_details.html:66](../app/frontend/templates/programs/_details.html#L66), [programs/_details.html:136](../app/frontend/templates/programs/_details.html#L136), [programs/_details.html:139](../app/frontend/templates/programs/_details.html#L139), [programs/_details.html:294](../app/frontend/templates/programs/_details.html#L294), [programs/_pause.html:7](../app/frontend/templates/programs/_pause.html#L7), [programs/_preview.html:67](../app/frontend/templates/programs/_preview.html#L67), [programs/_preview.html:80](../app/frontend/templates/programs/_preview.html#L80), [programs/_runs.html:42](../app/frontend/templates/programs/_runs.html#L42), [programs/_unavailable.html:22](../app/frontend/templates/programs/_unavailable.html#L22), [programs/restart_options.html:64](../app/frontend/templates/programs/restart_options.html#L64), [progress/_controls.html:282](../app/frontend/templates/progress/_controls.html#L282), [progress/_controls.html:286](../app/frontend/templates/progress/_controls.html#L286), [progress/_exercise.html:108](../app/frontend/templates/progress/_exercise.html#L108), [sessions/_cardio.html:128](../app/frontend/templates/sessions/_cardio.html#L128), [sessions/_cardio.html:204](../app/frontend/templates/sessions/_cardio.html#L204), [sessions/_cardio.html:272](../app/frontend/templates/sessions/_cardio.html#L272), [sessions/_cardio.html:276](../app/frontend/templates/sessions/_cardio.html#L276), [sessions/_history.html:49](../app/frontend/templates/sessions/_history.html#L49), [sessions/_history.html:78](../app/frontend/templates/sessions/_history.html#L78), [sessions/_navigation.html:4](../app/frontend/templates/sessions/_navigation.html#L4), [sessions/_navigation.html:29](../app/frontend/templates/sessions/_navigation.html#L29), [sessions/_navigation.html:50](../app/frontend/templates/sessions/_navigation.html#L50), [sessions/_navigation.html:122](../app/frontend/templates/sessions/_navigation.html#L122), [sessions/_report.html:64](../app/frontend/templates/sessions/_report.html#L64), [sessions/_report.html:71](../app/frontend/templates/sessions/_report.html#L71), [sessions/_report.html:78](../app/frontend/templates/sessions/_report.html#L78), [sessions/_review.html:82](../app/frontend/templates/sessions/_review.html#L82), [sessions/_sets.html:30](../app/frontend/templates/sessions/_sets.html#L30), [sessions/_sets.html:212](../app/frontend/templates/sessions/_sets.html#L212), [sessions/_sets.html:267](../app/frontend/templates/sessions/_sets.html#L267), [sessions/_training.html:13](../app/frontend/templates/sessions/_training.html#L13), [sessions/_visit.html:31](../app/frontend/templates/sessions/_visit.html#L31), [workouts/_catalog_actions.html:17](../app/frontend/templates/workouts/_catalog_actions.html#L17), [workouts/_catalog_actions.html:69](../app/frontend/templates/workouts/_catalog_actions.html#L69), [workouts/_catalog_actions.html:80](../app/frontend/templates/workouts/_catalog_actions.html#L80), [workouts/_catalog_actions.html:94](../app/frontend/templates/workouts/_catalog_actions.html#L94), [workouts/_catalog_actions.html:98](../app/frontend/templates/workouts/_catalog_actions.html#L98), [workouts/_catalog_actions.html:110](../app/frontend/templates/workouts/_catalog_actions.html#L110), [workouts/_details.html:75](../app/frontend/templates/workouts/_details.html#L75), [workouts/_details.html:83](../app/frontend/templates/workouts/_details.html#L83), [workouts/_details.html:90](../app/frontend/templates/workouts/_details.html#L90), [workouts/_details.html:94](../app/frontend/templates/workouts/_details.html#L94), [workouts/_details.html:101](../app/frontend/templates/workouts/_details.html#L101), [workouts/_details.html:233](../app/frontend/templates/workouts/_details.html#L233), [workouts/_details.html:248](../app/frontend/templates/workouts/_details.html#L248), [workouts/_details.html:262](../app/frontend/templates/workouts/_details.html#L262), [workouts/_details.html:272](../app/frontend/templates/workouts/_details.html#L272), [workouts/_positions.html:181](../app/frontend/templates/workouts/_positions.html#L181), [workouts/_positions.html:188](../app/frontend/templates/workouts/_positions.html#L188), [workouts/_positions.html:247](../app/frontend/templates/workouts/_positions.html#L247), [workouts/_positions.html:278](../app/frontend/templates/workouts/_positions.html#L278), [workouts/_prescribe.html:89](../app/frontend/templates/workouts/_prescribe.html#L89), [workouts/_prescribe.html:96](../app/frontend/templates/workouts/_prescribe.html#L96), [workouts/_prescribe.html:108](../app/frontend/templates/workouts/_prescribe.html#L108), [workouts/_preview.html:67](../app/frontend/templates/workouts/_preview.html#L67), [workouts/next_targets.html:88](../app/frontend/templates/workouts/next_targets.html#L88), [workouts/next_targets.html:165](../app/frontend/templates/workouts/next_targets.html#L165), [workouts/next_targets.html:177](../app/frontend/templates/workouts/next_targets.html#L177), [workouts/review.html:94](../app/frontend/templates/workouts/review.html#L94), [static/cardio-timers.js:248](../app/frontend/static/cardio-timers.js#L248)
- **Verify** `e2e/test_ui_regressions.py::test_shared_form_controls`

### select-field

Choose a single value with a label and description

- Shared controls · current · [components/forms.html:50](../app/frontend/templates/components/forms.html#L50)
- **Inputs** Name, label, options, value, description, error, required flag, optional field id, unit and compact flag
- **Variants** Optional or required native select, compact in the combined preferences sheet
- **States** Selected or invalid with linked error
- **Constraints** Keep submitted values unchanged. Format sessions, grams as kg or countdown seconds through the unit option.
- **Alternatives** choice-group for visible radio choices
- **Example** [components/forms.html:89](../app/frontend/templates/components/forms.html#L89)
- [Local gallery](http://127.0.0.1:8023/#select-field) · [Scenario](gallery/select-field.html) · Selected, Invalid
- **Consumers** [components/forms.html:89](../app/frontend/templates/components/forms.html#L89), [components/preferences.html:5](../app/frontend/templates/components/preferences.html#L5), [components/preferences.html:8](../app/frontend/templates/components/preferences.html#L8), [components/preferences.html:11](../app/frontend/templates/components/preferences.html#L11)
- **Verify** `e2e/test_ui_regressions.py::test_shared_form_controls`

### select-form

Save one required select choice

- Shared controls · current · [components/forms.html:87](../app/frontend/templates/components/forms.html#L87)
- **Inputs** Destination, select-field data and submit wording
- **Variants** Native POST with check icon
- **States** Ready, invalid, saving
- **Constraints** Use one submit destination.
- **Alternatives** select-field for larger forms
- **Example** [settings.html:20](../app/frontend/templates/settings.html#L20)
- [Local gallery](http://127.0.0.1:8023/#select-form) · [Scenario](gallery/select-form.html) · Ready, Invalid
- **Consumers** [settings.html:20](../app/frontend/templates/settings.html#L20)
- **Verify** `e2e/test_ui_regressions.py::test_shared_form_controls`

### selected-movement

Review or clear a selected Exercise

- workouts/_prescribe.html · current · [workouts/_prescribe.html:175](../app/frontend/templates/workouts/_prescribe.html#L175)
- **Inputs** Exercise ID, revision, label and privacy
- **Variants** Attributed or private
- **States** Selected or cleared
- **Constraints** Clear both identity and revision.
- **Alternatives** Choice label shows a draft option.
- **Example** [workouts/_prescribe.html:139](../app/frontend/templates/workouts/_prescribe.html#L139)
- No live example
- **Consumers** [workouts/_prescribe.html:139](../app/frontend/templates/workouts/_prescribe.html#L139)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### selection-gradient

Highlight the active chart column

- Progress · current · [progress/_frequency_chart.html:1](../app/frontend/templates/progress/_frequency_chart.html#L1)
- **Inputs** Accent wash
- **Variants** Bar or point
- **States** Hovered, focused or selected
- **Constraints** Fade to transparent below the selection.
- **Alternatives** Series gradient fills measured areas.
- **Example** [progress/_frequency_chart.html:32](../app/frontend/templates/progress/_frequency_chart.html#L32)
- No live example
- **Consumers** [progress/_frequency_chart.html:32](../app/frontend/templates/progress/_frequency_chart.html#L32)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### series-gradient

Shade the area below a line series

- Progress · current · [progress/_controls.html:229](../app/frontend/templates/progress/_controls.html#L229)
- **Inputs** Chart palette
- **Variants** Vertical fade
- **States** Visible on connected samples
- **Constraints** Keep the fade under the series.
- **Alternatives** Selection gradient shades one column.
- **Example** [progress/_controls.html:248](../app/frontend/templates/progress/_controls.html#L248)
- No live example
- **Consumers** [progress/_controls.html:248](../app/frontend/templates/progress/_controls.html#L248)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### session-duration

Format training durations

- static/active-session.js · current · [static/active-session.js:1](../app/frontend/static/active-session.js#L1)
- **Inputs** Seconds
- **Variants** Minutes or hours
- **States** Elapsed or saved
- **Constraints** Pad each time segment.
- **Alternatives** Elapsed clock discovers Resume links.
- **Example** [static/active-session.js:16](../app/frontend/static/active-session.js#L16)
- No live example
- **Consumers** [static/active-session.js:16](../app/frontend/static/active-session.js#L16), [static/active-session.js:270](../app/frontend/static/active-session.js#L270), [static/active-session.js:797](../app/frontend/static/active-session.js#L797), [static/active-session.js:798](../app/frontend/static/active-session.js#L798), [static/active-session.js:833](../app/frontend/static/active-session.js#L833), [static/active-session.js:1274](../app/frontend/static/active-session.js#L1274)
- **Verify** `e2e/test_active_session_js.py::test_training_options_and_resume`

### session-exercise-link

Open the movement recorded in a Session

- exercises/_source.html · current · [exercises/_source.html:47](../app/frontend/templates/exercises/_source.html#L47)
- **Inputs** Session card and live-name presentation
- **Variants** Session-specific prescription
- **States** Current or historical name
- **Constraints** Prefer the snapshot name and author.
- **Alternatives** Exercise link needs resolved identity and text.
- **Example** [sessions/_exercise.html:130](../app/frontend/templates/sessions/_exercise.html#L130)
- No live example
- **Consumers** [sessions/_exercise.html:130](../app/frontend/templates/sessions/_exercise.html#L130)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### session-icon

Clone a training icon

- static/active-session.js · current · [static/active-session.js:7](../app/frontend/static/active-session.js#L7)
- **Inputs** Symbol name
- **Variants** Status or action
- **States** Static or regenerated
- **Constraints** Use training symbols only.
- **Alternatives** Icon supplies server paths.
- **Example** [static/active-session.js:990](../app/frontend/static/active-session.js#L990)
- No live example
- **Consumers** [static/active-session.js:935](../app/frontend/static/active-session.js#L935), [static/active-session.js:990](../app/frontend/static/active-session.js#L990), [static/active-session.js:1019](../app/frontend/static/active-session.js#L1019), [static/active-session.js:1023](../app/frontend/static/active-session.js#L1023), [static/active-session.js:1107](../app/frontend/static/active-session.js#L1107), [static/active-session.js:1109](../app/frontend/static/active-session.js#L1109), [static/active-session.js:1118](../app/frontend/static/active-session.js#L1118), [static/active-session.js:1125](../app/frontend/static/active-session.js#L1125), [static/active-session.js:1142](../app/frontend/static/active-session.js#L1142)
- **Verify** `e2e/test_active_session_js.py::test_move_unfinished_by_keyboard`

### session-notes

Edit optional Session notes before finishing

- sessions/_review.html · current · [sessions/_review.html:51](../app/frontend/templates/sessions/_review.html#L51)
- **Inputs** Draft notes for the Finish form
- **Variants** Workout notes or Finish
- **States** Editing, dismissed or retained
- **Constraints** Done closes without saving. Keep the same multiline field across openings.
- **Alternatives** Entry fields submit through their enclosing editor.
- **Example** [sessions/_review.html:114](../app/frontend/templates/sessions/_review.html#L114)
- No live example
- **Consumers** [sessions/_review.html:114](../app/frontend/templates/sessions/_review.html#L114)
- **Verify** `e2e/test_training_review.py::test_training_review_propagation`

### session-sheet

Wait for target review or start recovery

- sessions/_sheet.html · current · [sessions/_sheet.html:1](../app/frontend/templates/sessions/_sheet.html#L1)
- **Inputs** Signed-in page
- **Variants** Next targets or start conflict
- **States** Loading, loaded or failed
- **Constraints** Preserve the Close action when replacing content.
- **Alternatives** Confirmation asks a fixed question.
- **Example** [base.html:48](../app/frontend/templates/base.html#L48)
- No live example
- **Consumers** [base.html:48](../app/frontend/templates/base.html#L48)
- **Verify** `e2e/test_active_navigation.py::test_active_navigation_propagation`

### set-comparison

Compare previous performance with a rep target

- sessions/_set_comparison.html · current · [sessions/_set_comparison.html:3](../app/frontend/templates/sessions/_set_comparison.html#L3)
- **Inputs** Previous result, target and local date
- **Variants** Load or bodyweight
- **States** Below, met or incomparable
- **Constraints** Never recommend reps for a hold.
- **Alternatives** Set history handles the prior-only fallback.
- **Example** [sessions/_set_comparison.html:3](../app/frontend/templates/sessions/_set_comparison.html#L3)
- No live example
- **Consumers** [sessions/_set_comparison.html:3](../app/frontend/templates/sessions/_set_comparison.html#L3)
- **Verify** `e2e/test_focused_training.py::test_focused_training`

### set-completion

Count completed sets for each Exercise

- static/active-session.js · current · [static/active-session.js:960](../app/frontend/static/active-session.js#L960)
- **Inputs** Session Set rows
- **Variants** Together or on each side
- **States** Partial or completed
- **Constraints** Count a set once after both prescribed sides.
- **Alternatives** Workout progress counts individual efforts.
- **Example** [static/active-session.js:769](../app/frontend/static/active-session.js#L769)
- No live example
- **Consumers** [static/active-session.js:769](../app/frontend/static/active-session.js#L769), [static/active-session.js:830](../app/frontend/static/active-session.js#L830), [static/active-session.js:972](../app/frontend/static/active-session.js#L972)
- **Verify** `e2e/test_workout_order.py::test_queue_counts_both_sides_as_one_set`

### set-fields

Pair load and performance for a Session Set

- sessions/_sets.html · current · [sessions/_sets.html:154](../app/frontend/templates/sessions/_sets.html#L154)
- **Inputs** Row, timed flag and comparison flag
- **Variants** Reps or seconds
- **States** Pending, editable or saved
- **Constraints** Delegate Log to this row only.
- **Alternatives** Cardio uses independent measurements.
- **Example** [sessions/active.html:86](../app/frontend/templates/sessions/active.html#L86)
- No live example
- **Consumers** [sessions/active.html:86](../app/frontend/templates/sessions/active.html#L86)
- **Verify** `e2e/test_set_controls.py::test_set_control_propagation`

### set-history

Choose the comparison for an effort

- sessions/_sets.html · current · [sessions/_sets.html:96](../app/frontend/templates/sessions/_sets.html#L96)
- **Inputs** Row, target, comparison flag and viewer
- **Variants** Reps or prior result. Cardio uses data-cardio-prior with wrapping notes.
- **States** No history or dated result
- **Constraints** Keep time local and hold units intact.
- **Alternatives** Set position copies prior values.
- **Example** [sessions/active.html:81](../app/frontend/templates/sessions/active.html#L81)
- No live example
- **Consumers** [sessions/active.html:81](../app/frontend/templates/sessions/active.html#L81)
- **Verify** `e2e/test_focused_training.py::test_focused_training`

### set-notes

Enter optional set notes or RPE

- sessions/_sets.html · current · [sessions/_sets.html:168](../app/frontend/templates/sessions/_sets.html#L168)
- **Inputs** Session Set
- **Variants** Entry or correction. Use data-more-measurements for the Cardio disclosure.
- **States** Collapsed, open or disabled
- **Constraints** Preserve the accepted note when cloning.
- **Alternatives** Workout notes apply to the session.
- **Example** [sessions/active.html:87](../app/frontend/templates/sessions/active.html#L87)
- No live example
- **Consumers** [sessions/active.html:87](../app/frontend/templates/sessions/active.html#L87)
- **Verify** `e2e/test_set_controls.py::test_set_control_propagation`

### set-position

Identify progress and copy the last effort

- sessions/_sets.html · current · [sessions/_sets.html:58](../app/frontend/templates/sessions/_sets.html#L58)
- **Inputs** Card, row, target and unit
- **Variants** Together or named side. Cardio uses data-actuals for Use last beside its heading.
- **States** New, partial or saved
- **Constraints** Copy values only on Use last.
- **Alternatives** Set comparison is read only.
- **Example** [sessions/active.html:78](../app/frontend/templates/sessions/active.html#L78)
- No live example
- **Consumers** [sessions/active.html:78](../app/frontend/templates/sessions/active.html#L78)
- **Verify** `e2e/test_focused_training.py::test_focused_training`

### set-row

Group one Session Set and its live status

- sessions/active.html · current · [sessions/active.html:71](../app/frontend/templates/sessions/active.html#L71)
- **Inputs** Session, set, side and completion
- **Variants** Hold or counted
- **States** Hidden, current or completed
- **Constraints** One editor per effort with its own destination.
- **Alternatives** Set strip controls visibility.
- **Example** [sessions/active.html:71](../app/frontend/templates/sessions/active.html#L71)
- No live example
- **Consumers** [sessions/active.html:71](../app/frontend/templates/sessions/active.html#L71)
- **Verify** `e2e/test_set_controls.py::test_set_control_propagation`

### set-save

Log a Session Set or retry a correction

- static/active-session.js · current · [static/active-session.js:55](../app/frontend/static/active-session.js#L55)
- **Inputs** Row, submitted fields and optional dialog
- **Variants** Log, Edit, Save or Retry
- **States** Saving, rejected, saved or finished
- **Constraints** Gate repeated requests. Replace drafts with accepted values only after a response.
- **Alternatives** Rating save has separate recovery.
- **Example** [static/active-session.js:466](../app/frontend/static/active-session.js#L466)
- No live example
- **Consumers** [static/active-session.js:466](../app/frontend/static/active-session.js#L466)
- **Verify** `e2e/test_application_journeys.py::test_active_workout_logs_set_and_finishes_session`

### set-strip

Choose a numbered Session Set

- sessions/_sets.html · current · [sessions/_sets.html:45](../app/frontend/templates/sessions/_sets.html#L45)
- **Inputs** Ordered efforts
- **Variants** Together or per side
- **States** Current, partial or completed
- **Constraints** Keep the controlled editor ID stable.
- **Alternatives** Order selects an Exercise.
- **Example** [sessions/active.html:65](../app/frontend/templates/sessions/active.html#L65)
- No live example
- **Consumers** [sessions/active.html:65](../app/frontend/templates/sessions/active.html#L65)
- **Verify** `e2e/test_set_controls.py::test_set_control_propagation`

### set-summary

Summarize recorded sets in history

- Progress · current · [progress/_history.html:2](../app/frontend/templates/progress/_history.html#L2)
- **Inputs** Ordered sets
- **Variants** Reps, weight or seconds
- **States** Recorded or unknown
- **Constraints** Retain load precision.
- **Alternatives** Strength lines add notes and sides.
- **Example** [progress/_history.html:26](../app/frontend/templates/progress/_history.html#L26)
- No live example
- **Consumers** [progress/_history.html:26](../app/frontend/templates/progress/_history.html#L26)
- **Verify** `e2e/test_progress_workout_journey.py::test_repeated_hold_attempt_keeps_positions_sides_and_notes`

### settings-list

Expand a list of settings

- base.css · current · [base.css:298](../app/frontend/base.css#L298)
- **Inputs** Details and summary rows
- **Variants** data-workout aligns the role or reminder summary. Exercise settings use simple disclosures.
- **States** Closed, open, hover
- **Constraints** Preserve native keyboard access.
- **Alternatives** Use settings-panels for independent account forms.
- **Example** [workouts/_settings.html:4](../app/frontend/templates/workouts/_settings.html#L4)
- No live example
- **Consumers** [exercises/_management.html:3](../app/frontend/templates/exercises/_management.html#L3), [workouts/_settings.html:4](../app/frontend/templates/workouts/_settings.html#L4)
- **Verify** `e2e/test_application_journeys.py::test_plans_can_be_archived_and_restored_from_planning`

### settings-panels

Review time zone and save account settings independently

- settings.html · current · [settings.html:7](../app/frontend/templates/settings.html#L7)
- **Inputs** Current account, available zones and validation feedback
- **Variants** Stacked Settings panels
- **States** Saved, invalid, saving
- **Constraints** Keep each form separate.
- **Alternatives** account-sheet combines the training settings.
- **Example** [settings.html:4](../app/frontend/templates/settings.html#L4)
- No live example
- **Consumers** [settings.html:4](../app/frontend/templates/settings.html#L4)
- **Verify** `e2e/test_access_and_dashboard.py::test_local_sign_in_sign_out_navigation_and_theme`

### setup-contents

Inspect selected setup contents

- programs/_equipment.html · current · [programs/_equipment.html:61](../app/frontend/templates/programs/_equipment.html#L61)
- **Inputs** Included equipment
- **Variants** List or no dedicated equipment
- **States** Open or closed
- **Constraints** Describe the selected setup only.
- **Alternatives** Setup-inventories compares all setups.
- **Example** [programs/_equipment.html:99](../app/frontend/templates/programs/_equipment.html#L99)
- No live example
- **Consumers** [programs/_equipment.html:99](../app/frontend/templates/programs/_equipment.html#L99)
- **Verify** `e2e/test_equipment_setups.py::test_discover_and_train_with_setup`

### setup-coverage

Measure positions with a compatible alternative

- programs/_equipment.html · current · [programs/_equipment.html:1](../app/frontend/templates/programs/_equipment.html#L1)
- **Inputs** Covered and total counts
- **Variants** Meter or prompt
- **States** No Exercises, partial or complete
- **Constraints** Count each position once.
- **Alternatives** Equipment-alternatives names choices.
- **Example** [programs/_equipment.html:97](../app/frontend/templates/programs/_equipment.html#L97)
- No live example
- **Consumers** [programs/_equipment.html:97](../app/frontend/templates/programs/_equipment.html#L97)
- **Verify** `e2e/test_equipment_setups.py::test_discover_and_train_with_setup`

### setup-inventories

Compare equipment setups and accessories

- programs/_setup_inventories.html · current · [programs/_setup_inventories.html:2](../app/frontend/templates/programs/_setup_inventories.html#L2)
- **Inputs** Setup names and item descriptions
- **Variants** Discover filters and Program previews
- **States** Collapsed or expanded
- **Constraints** List all setups before following.
- **Alternatives** Setup-contents covers the selected setup.
- **Example** [programs/_setup.html:22](../app/frontend/templates/programs/_setup.html#L22)
- No live example
- **Consumers** [components/discovery.html:47](../app/frontend/templates/components/discovery.html#L47), [programs/_setup.html:22](../app/frontend/templates/programs/_setup.html#L22)
- **Verify** `e2e/test_equipment_setups.py::test_discover_and_train_with_setup`

### sheet-display

Focus a loaded session sheet

- static/session-dialogs.js · current · [static/session-dialogs.js:147](../app/frontend/static/session-dialogs.js#L147)
- **Inputs** Dialog and loaded content
- **Variants** Targets or start conflict
- **States** Loaded
- **Constraints** Name and focus the heading.
- **Alternatives** Sheet error focuses Close.
- **Example** [static/session-dialogs.js:240](../app/frontend/static/session-dialogs.js#L240)
- No live example
- **Consumers** [static/session-dialogs.js:240](../app/frontend/static/session-dialogs.js#L240), [static/session-dialogs.js:384](../app/frontend/static/session-dialogs.js#L384)
- **Verify** `e2e/test_session_history.py::test_finished_report`

### sheet-error

Recover from a failed sheet request

- static/session-dialogs.js · current · [static/session-dialogs.js:157](../app/frontend/static/session-dialogs.js#L157)
- **Inputs** Dialog and failure text
- **Variants** Targets or start
- **States** Unavailable or network failure
- **Constraints** Use text and focus Close.
- **Alternatives** Sheet display handles success.
- **Example** [static/session-dialogs.js:217](../app/frontend/static/session-dialogs.js#L217)
- No live example
- **Consumers** [static/session-dialogs.js:217](../app/frontend/static/session-dialogs.js#L217), [static/session-dialogs.js:257](../app/frontend/static/session-dialogs.js#L257), [static/session-dialogs.js:371](../app/frontend/static/session-dialogs.js#L371), [static/session-dialogs.js:386](../app/frontend/static/session-dialogs.js#L386), [static/session-dialogs.js:392](../app/frontend/static/session-dialogs.js#L392)
- **Verify** `e2e/test_session_history.py::test_finished_report`

### sheet-heading

Title and close a choice sheet

- Shared controls · current · [components/choice_sheet.html:1](../app/frontend/templates/components/choice_sheet.html#L1)
- **Inputs** Heading id, title, history flag and embedded flag
- **Variants** Embedded uses a non-submit Close in a Progress dialog inside another form. Create menu entries, confirmation or history-backed account heading with a larger Close target. Use data-compact for a 460px sheet with short lines instead of the default 520px
- **States** Open, closed, reduced motion
- **Constraints** Render directly inside a dialog with aria-labelledby.
- **Alternatives** confirmation adds a decision and POST.
- **Example** [components/create.html:22](../app/frontend/templates/components/create.html#L22)
- [Local gallery](http://127.0.0.1:8023/#sheet-heading) · [Scenario](gallery/sheet-heading.html) · Open
- **Consumers** [_account.html:97](../app/frontend/templates/_account.html#L97), [components/choice_sheet.html:38](../app/frontend/templates/components/choice_sheet.html#L38), [components/choice_sheet.html:84](../app/frontend/templates/components/choice_sheet.html#L84), [components/create.html:22](../app/frontend/templates/components/create.html#L22), [components/input_dialog.html:11](../app/frontend/templates/components/input_dialog.html#L11), [components/resume.html:62](../app/frontend/templates/components/resume.html#L62), [home/_arrange.html:10](../app/frontend/templates/home/_arrange.html#L10), [home/_schedule.html:12](../app/frontend/templates/home/_schedule.html#L12), [home/_week.html:29](../app/frontend/templates/home/_week.html#L29), [programs/_preferences.html:19](../app/frontend/templates/programs/_preferences.html#L19), [programs/_runs.html:12](../app/frontend/templates/programs/_runs.html#L12), [progress/_controls.html:137](../app/frontend/templates/progress/_controls.html#L137)
- **Verify** `e2e/test_application_journeys.py::test_plans_can_be_archived_and_restored_from_planning`

### sheet-open

Show a session sheet

- static/session-dialogs.js · current · [static/session-dialogs.js:128](../app/frontend/static/session-dialogs.js#L128)
- **Inputs** Optional dismissal callback
- **Variants** History return or close
- **States** Loading or dismissed
- **Constraints** Return focus to the opener.
- **Alternatives** Sheet display supplies loaded content.
- **Example** [static/session-dialogs.js:182](../app/frontend/static/session-dialogs.js#L182)
- No live example
- **Consumers** [static/session-dialogs.js:182](../app/frontend/static/session-dialogs.js#L182), [static/session-dialogs.js:372](../app/frontend/static/session-dialogs.js#L372), [static/session-dialogs.js:384](../app/frontend/static/session-dialogs.js#L384), [static/session-dialogs.js:387](../app/frontend/static/session-dialogs.js#L387), [static/session-dialogs.js:393](../app/frontend/static/session-dialogs.js#L393)
- **Verify** `e2e/test_session_history.py::test_finished_report`

### sign-in

Sign in with Google

- components/shell.html · current · [components/shell.html:21](../app/frontend/templates/components/shell.html#L21)
- **Inputs** Placement
- **Variants** Header, hero or recovery
- **States** Visitor, login required
- **Constraints** Keep /auth/login and use the primary action.
- **Alternatives** Account menu for signed-in people.
- **Example** [home/landing.html:18](../app/frontend/templates/home/landing.html#L18)
- No live example
- **Consumers** [components/shell.html:12](../app/frontend/templates/components/shell.html#L12), [error.html:40](../app/frontend/templates/error.html#L40), [home/landing.html:18](../app/frontend/templates/home/landing.html#L18)
- **Verify** `e2e/test_access_and_dashboard.py::test_local_sign_in_sign_out_navigation_and_theme`

### site-header

Return home and reach private destinations or sign in

- components/shell.html · current · [components/shell.html:1](../app/frontend/templates/components/shell.html#L1)
- **Inputs** Current user and active destination
- **Variants** Visitor or signed in
- **States** Wide header, narrow dock, truncated name
- **Constraints** Only supply authenticated users. Keep skip-content before the header.
- **Alternatives** page-frame aligns the content below it.
- **Example** [base.html:34](../app/frontend/templates/base.html#L34)
- No live example
- **Consumers** [base.html:34](../app/frontend/templates/base.html#L34)
- **Verify** `e2e/test_main_navigation.py::test_landing_and_shell_layout`

### skipped-efforts

Reveal unfinished exercises before Finish

- sessions/_sets.html · current · [sessions/_sets.html:285](../app/frontend/templates/sessions/_sets.html#L285)
- **Inputs** Current skipped count and names
- **Variants** Training disclosure
- **States** Hidden, collapsed or expanded
- **Constraints** Keep saved efforts out of this list.
- **Alternatives** Timer decision reviews the running effort.
- **Example** [sessions/_review.html:111](../app/frontend/templates/sessions/_review.html#L111)
- No live example
- **Consumers** [sessions/_review.html:111](../app/frontend/templates/sessions/_review.html#L111)
- **Verify** `e2e/test_active_session_js.py::test_review_unfinished_exercises_before_finishing`

### source-comparison

Compare a placement with its Library source

- workouts/review.html · current · [workouts/review.html:8](../app/frontend/templates/workouts/review.html#L8)
- **Inputs** Revision status and two versions
- **Variants** Stacked or paired
- **States** Changed or matching source
- **Constraints** Identify both copies independently.
- **Alternatives** Revision changes describes publication updates.
- **Example** [workouts/review.html:4](../app/frontend/templates/workouts/review.html#L4)
- No live example
- **Consumers** [workouts/review.html:4](../app/frontend/templates/workouts/review.html#L4)
- **Verify** `e2e/test_exercise_alternatives.py::test_reuse_workout_and_review_library_changes`

### source-decision

Keep a placement or adopt the reviewed source

- workouts/review.html · current · [workouts/review.html:81](../app/frontend/templates/workouts/review.html#L81)
- **Inputs** Placement path and review token
- **Variants** Keep link or explicit POST
- **States** Ready or submitting
- **Constraints** Keep history and schedule separate from copied values.
- **Alternatives** Publication actions confirms public disclosure.
- **Example** [workouts/review.html:5](../app/frontend/templates/workouts/review.html#L5)
- No live example
- **Consumers** [workouts/review.html:5](../app/frontend/templates/workouts/review.html#L5)
- **Verify** `e2e/test_exercise_alternatives.py::test_reuse_workout_and_review_library_changes`

### source-version

Read a complete side of the source comparison

- workouts/review.html · current · [workouts/review.html:20](../app/frontend/templates/workouts/review.html#L20)
- **Inputs** Version label, Workout, rows and number
- **Variants** Placement or Library source
- **States** Empty, mixed or with alternatives
- **Constraints** Preserve notes, equipment and reviewed identity.
- **Alternatives** Preview position omits personal revision context.
- **Example** [workouts/review.html:15](../app/frontend/templates/workouts/review.html#L15)
- No live example
- **Consumers** [workouts/review.html:15](../app/frontend/templates/workouts/review.html#L15)
- **Verify** `e2e/test_exercise_alternatives.py::test_reuse_workout_and_review_library_changes`

### start-conflict

Resolve conflicting Workout starts

- sessions/start_conflict.html · current · [sessions/start_conflict.html:8](../app/frontend/templates/sessions/start_conflict.html#L8)
- **Inputs** Active attempts for the signed-in person
- **Variants** Direct response or fetched sheet
- **States** Single or multiple attempts
- **Constraints** Resume by attempt ID. Keep Dashboard on direct responses.
- **Alternatives** Availability protects a plan change.
- **Example** [sessions/start_conflict.html:5](../app/frontend/templates/sessions/start_conflict.html#L5)
- No live example
- **Consumers** [sessions/start_conflict.html:5](../app/frontend/templates/sessions/start_conflict.html#L5)
- **Verify** `e2e/test_active_navigation.py::test_active_navigation_propagation`

### start-request

Resolve a Workout or visit start without duplicate requests

- static/session-dialogs.js · current · [static/session-dialogs.js:336](../app/frontend/static/session-dialogs.js#L336)
- **Inputs** Same-origin start or visit submission
- **Variants** Redirect, JSON destination or HTML conflict
- **States** Busy, failed, redirected or awaiting Resume
- **Constraints** Keep native POST available without scripts.
- **Alternatives** Training start only manages busy controls.
- **Example** [static/session-dialogs.js:401](../app/frontend/static/session-dialogs.js#L401)
- No live example
- **Consumers** [static/session-dialogs.js:401](../app/frontend/static/session-dialogs.js#L401)
- **Verify** `e2e/test_active_navigation.py::test_active_navigation_propagation`

### streak-summaries

Read weekly consistency below the calendar

- Progress · current · [progress/_calendar.html:111](../app/frontend/templates/progress/_calendar.html#L111)
- **Inputs** Current and longest streak, weekly average
- **Variants** Weeks and sessions per week
- **States** Single or multiple weeks
- **Constraints** Keep the fractional average to one decimal place.
- **Alternatives** Activity preview lists recent weeks.
- **Example** [progress/_calendar.html:111](../app/frontend/templates/progress/_calendar.html#L111)
- No live example
- **Consumers** [progress/_calendar.html:111](../app/frontend/templates/progress/_calendar.html#L111)
- **Verify** `e2e/test_progress_visuals.py::test_calendar_returns_to_chosen_finish`

### strength-fields

Set strength targets for one Exercise

- workouts/_prescribe.html · current · [workouts/_prescribe.html:206](../app/frontend/templates/workouts/_prescribe.html#L206)
- **Inputs** Defaults and submitted values
- **Variants** Reps or seconds, load, side and rest
- **States** Hidden, restored or editable
- **Constraints** Disable the unused unit.
- **Alternatives** Draft targets manages multiple rows.
- **Example** [workouts/_prescribe.html:140](../app/frontend/templates/workouts/_prescribe.html#L140)
- No live example
- **Consumers** [workouts/_prescribe.html:140](../app/frontend/templates/workouts/_prescribe.html#L140)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### strength-lines

Inspect individual sets by position and side

- Progress · current · [progress/_efforts.html:66](../app/frontend/templates/progress/_efforts.html#L66)
- **Inputs** Ordered sets and Exercise equipment
- **Variants** Reps or holds
- **States** Missing, recorded or repeated
- **Constraints** Keep missing measurements distinct from zero.
- **Alternatives** Cardio lines group efforts.
- **Example** [progress/_exercise.html:298](../app/frontend/templates/progress/_exercise.html#L298)
- No live example
- **Consumers** [progress/_exercise.html:298](../app/frontend/templates/progress/_exercise.html#L298)
- **Verify** `e2e/test_progress_workout_journey.py::test_repeated_hold_attempt_keeps_positions_sides_and_notes`

### subject-description

Disambiguate similarly named history choices

- Progress · current · [progress/_controls.html:45](../app/frontend/templates/progress/_controls.html#L45)
- **Inputs** Subject and kind, current week
- **Variants** Equipment, hold, activity, plan origin or week
- **States** Archived, private or current
- **Constraints** Keep historical context with the selected item.
- **Alternatives** Exercise focus lists muscles.
- **Example** [progress/_controls.html:71](../app/frontend/templates/progress/_controls.html#L71)
- No live example
- **Consumers** [progress/_controls.html:71](../app/frontend/templates/progress/_controls.html#L71), [progress/_controls.html:112](../app/frontend/templates/progress/_controls.html#L112)
- **Verify** `e2e/test_progress_visuals.py::test_progress_controls_and_scoped_records`

### subject-options

Choose a filtered history result

- Progress · current · [progress.css:77](../app/frontend/progress.css#L77)
- **Inputs** Rendered progress-options content
- **Variants** Subject buttons with check or next icon
- **States** Matching or empty
- **Constraints** Keep the label associated with its result.
- **Alternatives** Progress switch shows a fixed set of choices.
- **Example** [progress/_controls.html:102](../app/frontend/templates/progress/_controls.html#L102)
- No live example
- **Consumers** [progress/_controls.html:102](../app/frontend/templates/progress/_controls.html#L102)
- **Verify** `e2e/test_progress_visuals.py::test_progress_controls_and_scoped_records`

### subject-picture

Recognize a subject by its picture

- Progress · current · [progress/_controls.html:34](../app/frontend/templates/progress/_controls.html#L34)
- **Inputs** Item, kind and muscle palette
- **Variants** Compact exercise art or plan cover
- **States** Selected, alternative or absent
- **Constraints** Use cover indices zero through five.
- **Alternatives** Catalog covers use a wider frame.
- **Example** [progress/_exercise.html:68](../app/frontend/templates/progress/_exercise.html#L68)
- No live example
- **Consumers** [progress/_controls.html:69](../app/frontend/templates/progress/_controls.html#L69), [progress/_controls.html:110](../app/frontend/templates/progress/_controls.html#L110), [progress/_exercise.html:68](../app/frontend/templates/progress/_exercise.html#L68)
- **Verify** `e2e/test_progress_visuals.py::test_progress_controls_and_scoped_records`

### subject-search

Place a search icon inside a Progress picker

- Progress · current · [progress.css:118](../app/frontend/progress.css#L118)
- **Inputs** Rendered subject-search content
- **Variants** Inset search control
- **States** Ready or typing
- **Constraints** Keep the label associated with its result.
- **Alternatives** Progress switch shows a fixed set of choices.
- **Example** [progress/_controls.html:92](../app/frontend/templates/progress/_controls.html#L92)
- No live example
- **Consumers** [progress/_controls.html:92](../app/frontend/templates/progress/_controls.html#L92)
- **Verify** `e2e/test_progress_visuals.py::test_progress_controls_and_scoped_records`

### summary-stat

Label a saved session total

- sessions/_report.html · current · [sessions/_report.html:17](../app/frontend/templates/sessions/_report.html#L17)
- **Inputs** Formatted value and label
- **Variants** Elapsed, strength or Cardio
- **States** Recorded, including zero
- **Constraints** Use the captured unit.
- **Alternatives** Report totals decides which measures apply.
- **Example** [sessions/_report.html:27](../app/frontend/templates/sessions/_report.html#L27)
- No live example
- **Consumers** [sessions/_report.html:27](../app/frontend/templates/sessions/_report.html#L27), [sessions/_report.html:35](../app/frontend/templates/sessions/_report.html#L35), [sessions/_report.html:36](../app/frontend/templates/sessions/_report.html#L36), [sessions/_report.html:38](../app/frontend/templates/sessions/_report.html#L38), [sessions/_report.html:48](../app/frontend/templates/sessions/_report.html#L48), [sessions/_report.html:50](../app/frontend/templates/sessions/_report.html#L50), [sessions/_report.html:53](../app/frontend/templates/sessions/_report.html#L53)
- **Verify** `e2e/test_application_journeys.py::test_filter_session_history_and_return`

### surfaces

Group content on cards and give panels depth

- Shared foundation · current · [base.css:831](../app/frontend/base.css#L831)
- **Inputs** Panel content, viewport and theme
- **Variants** data-sheet-error and data-start-conflict for recovery in a sheet or centered on the page, data-progress-panel for Progress depth, data-trend-panel for compact plots, data-attempt-panel for a highlighted selection, data-plan-history for wide tables, data-attempts for dense months, data-empty for matches or history, data-results for the Exercise count, data-session-notes and data-records for the report aside. data-plan-settings, data-reminders or data-visit for training panel spacing. data-source-version wraps long names. data-review-panel reserves space for the sticky footer and uses a transparent sheet variant. --card fill, --panel-border edge, --panel-radius corners and --panel-shadow depth. Inherit lower corners on the last nested surface. Use builder density for Program and Workout sections (25/16/12px at desktop, 780 and 375px, with 14px vertical spacing on data-recovery). Use draft density for rounded Exercise panels with a narrower 365px breakpoint and data-comparison to span the final revision section across both columns.
- **States** Default --panel-padding is 26px above 780px, reduced by 8px on smaller screens. Training pages add a subtle gradient.
- **Constraints** Reserve --dock and --dock-shadow for floating controls. Use --line for subtle dividers.
- **Alternatives** Use page-frame to space groups without adding a panel.
- **Example** [components/draft_actions.html:12](../app/frontend/templates/components/draft_actions.html#L12)
- No live example
- **Consumers** [components/draft_actions.html:12](../app/frontend/templates/components/draft_actions.html#L12), [components/exercise_editor.html:20](../app/frontend/templates/components/exercise_editor.html#L20), [components/exercise_editor.html:204](../app/frontend/templates/components/exercise_editor.html#L204), [components/forms.html:140](../app/frontend/templates/components/forms.html#L140), [components/forms.html:175](../app/frontend/templates/components/forms.html#L175), [components/program_editor.html:3](../app/frontend/templates/components/program_editor.html#L3), [home/_dashboard.html:41](../app/frontend/templates/home/_dashboard.html#L41), [home/_dashboard.html:93](../app/frontend/templates/home/_dashboard.html#L93), [home/_recent.html:3](../app/frontend/templates/home/_recent.html#L3), [home/_reminders.html:157](../app/frontend/templates/home/_reminders.html#L157), [home/_reminders.html:186](../app/frontend/templates/home/_reminders.html#L186), [home/_suggestions.html:38](../app/frontend/templates/home/_suggestions.html#L38), [home/_week.html:60](../app/frontend/templates/home/_week.html#L60), [programs/_comparison.html:13](../app/frontend/templates/programs/_comparison.html#L13), [programs/_details.html:219](../app/frontend/templates/programs/_details.html#L219), [programs/_preferences.html:59](../app/frontend/templates/programs/_preferences.html#L59), [programs/_preview.html:39](../app/frontend/templates/programs/_preview.html#L39), [programs/restart_options.html:15](../app/frontend/templates/programs/restart_options.html#L15), [progress/_attempt.html:2](../app/frontend/templates/progress/_attempt.html#L2), [progress/_calendar.html:3](../app/frontend/templates/progress/_calendar.html#L3), [progress/_exercise.html:162](../app/frontend/templates/progress/_exercise.html#L162), [progress/_exercise.html:193](../app/frontend/templates/progress/_exercise.html#L193), [progress/_focused.html:19](../app/frontend/templates/progress/_focused.html#L19), [progress/_highlights.html:35](../app/frontend/templates/progress/_highlights.html#L35), [progress/_history.html:48](../app/frontend/templates/progress/_history.html#L48), [progress/_overview.html:14](../app/frontend/templates/progress/_overview.html#L14), [progress/_programs.html:52](../app/frontend/templates/progress/_programs.html#L52), [progress/_programs.html:73](../app/frontend/templates/progress/_programs.html#L73), [progress/_workouts.html:36](../app/frontend/templates/progress/_workouts.html#L36), [progress/_workouts.html:61](../app/frontend/templates/progress/_workouts.html#L61), [sessions/_exercise.html:99](../app/frontend/templates/sessions/_exercise.html#L99), [sessions/_exercise.html:196](../app/frontend/templates/sessions/_exercise.html#L196), [sessions/_history.html:34](../app/frontend/templates/sessions/_history.html#L34), [sessions/_history.html:43](../app/frontend/templates/sessions/_history.html#L43), [sessions/_history.html:64](../app/frontend/templates/sessions/_history.html#L64), [sessions/_options.html:28](../app/frontend/templates/sessions/_options.html#L28), [sessions/_options.html:39](../app/frontend/templates/sessions/_options.html#L39), [sessions/_options.html:64](../app/frontend/templates/sessions/_options.html#L64), [sessions/_options.html:81](../app/frontend/templates/sessions/_options.html#L81), [sessions/_options.html:100](../app/frontend/templates/sessions/_options.html#L100), [sessions/_report.html:127](../app/frontend/templates/sessions/_report.html#L127), [sessions/_report.html:165](../app/frontend/templates/sessions/_report.html#L165), [sessions/_report.html:194](../app/frontend/templates/sessions/_report.html#L194), [sessions/_report.html:203](../app/frontend/templates/sessions/_report.html#L203), [sessions/_results.html:176](../app/frontend/templates/sessions/_results.html#L176), [sessions/_review.html:99](../app/frontend/templates/sessions/_review.html#L99), [sessions/_visit.html:5](../app/frontend/templates/sessions/_visit.html#L5), [sessions/start_conflict.html:11](../app/frontend/templates/sessions/start_conflict.html#L11), [settings.html:12](../app/frontend/templates/settings.html#L12), [settings.html:23](../app/frontend/templates/settings.html#L23), [settings.html:24](../app/frontend/templates/settings.html#L24), [settings.html:25](../app/frontend/templates/settings.html#L25), [workouts/_details.html:113](../app/frontend/templates/workouts/_details.html#L113), [workouts/_details.html:173](../app/frontend/templates/workouts/_details.html#L173), [workouts/_positions.html:12](../app/frontend/templates/workouts/_positions.html#L12), [workouts/next_targets.html:200](../app/frontend/templates/workouts/next_targets.html#L200), [workouts/review.html:23](../app/frontend/templates/workouts/review.html#L23), [static/session-dialogs.js:159](../app/frontend/static/session-dialogs.js#L159)
- **Verify** `e2e/test_ui_regressions.py::test_shared_panel_padding`

### switch-request

Switch Exercise by prescribed option ID

- static/active-session.js · current · [static/active-session.js:384](../app/frontend/static/active-session.js#L384)
- **Inputs** Form submit and current selection
- **Variants** Initial choice or replacement
- **States** Pending, failed, canceled or replaced
- **Constraints** Warn before dropping unsaved inputs and timer state.
- **Alternatives** Order save retains the chosen Exercise.
- **Example** [static/active-session.js:446](../app/frontend/static/active-session.js#L446)
- No live example
- **Consumers** [static/active-session.js:446](../app/frontend/static/active-session.js#L446), [static/active-session.js:449](../app/frontend/static/active-session.js#L449)
- **Verify** `e2e/test_exercise_alternatives.py::test_exercise_guide_and_picker`

### tab-position

Center the active collection link on narrow screens

- Library and Discover · current · [static/results.js:1](../app/frontend/static/results.js#L1)
- **Inputs** Current destination and scrollable links
- **Variants** Destination or segmented view
- **States** Fits or overflows
- **Constraints** Keep native links when scripts are unavailable.
- **Alternatives** Main navigation does not scroll horizontally.
- **Example** [static/results.js:11](../app/frontend/static/results.js#L11)
- No live example
- **Consumers** [static/results.js:11](../app/frontend/static/results.js#L11)
- **Verify** `e2e/test_library_navigation.py::test_all_library_views_keep_search_and_fit`

### target-actions

Review, cancel, go back or apply targets

- workouts/next_targets.html · current · [workouts/next_targets.html:158](../app/frontend/templates/workouts/next_targets.html#L158)
- **Inputs** Review state and Workout path
- **Variants** Editing or confirmation footer
- **States** Disabled, ready or submitting
- **Constraints** Only Apply changes commits the proposal.
- **Alternatives** Draft actions saves a whole plan.
- **Example** [workouts/next_targets.html:248](../app/frontend/templates/workouts/next_targets.html#L248)
- No live example
- **Consumers** [workouts/next_targets.html:248](../app/frontend/templates/workouts/next_targets.html#L248)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### target-diff

Check an individual proposed change

- workouts/next_targets.html · current · [workouts/next_targets.html:138](../app/frontend/templates/workouts/next_targets.html#L138)
- **Inputs** Original and proposed values with option identity
- **Variants** Visible change or hidden retained values
- **States** Changed or unchanged
- **Constraints** Preserve all submitted values for confirmation.
- **Alternatives** Target entry allows editing.
- **Example** [workouts/next_targets.html:243](../app/frontend/templates/workouts/next_targets.html#L243)
- No live example
- **Consumers** [workouts/next_targets.html:243](../app/frontend/templates/workouts/next_targets.html#L243)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### target-edit

Count changed choices and apply weight steps

- static/session-dialogs.js · current · [static/session-dialogs.js:46](../app/frontend/static/session-dialogs.js#L46)
- **Inputs** Direct or fetched review form
- **Variants** Typing or nudging
- **States** Invalid, unchanged or ready
- **Constraints** Enable review for actual changes only.
- **Alternatives** Target review coordinates sheet transport.
- **Example** [static/session-dialogs.js:118](../app/frontend/static/session-dialogs.js#L118)
- No live example
- **Consumers** [static/session-dialogs.js:118](../app/frontend/static/session-dialogs.js#L118), [static/session-dialogs.js:224](../app/frontend/static/session-dialogs.js#L224)
- **Verify** `e2e/test_progress_workout_journey.py::test_review_next_targets`

### target-entry

Compare a prescription with its last result

- workouts/next_targets.html · current · [workouts/next_targets.html:100](../app/frontend/templates/workouts/next_targets.html#L100)
- **Inputs** Entry, row, name counts and expanded option
- **Variants** Single or alternative position
- **States** Open, closed, missing result or invalid
- **Constraints** Keep per-option errors with the affected controls.
- **Alternatives** Target diff presents confirmation only.
- **Example** [workouts/next_targets.html:245](../app/frontend/templates/workouts/next_targets.html#L245)
- No live example
- **Consumers** [workouts/next_targets.html:245](../app/frontend/templates/workouts/next_targets.html#L245)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### target-fields

Propose next targets and nudge resistance

- workouts/next_targets.html · current · [workouts/next_targets.html:51](../app/frontend/templates/workouts/next_targets.html#L51)
- **Inputs** Entry labels, units, originals, row and weight step
- **Variants** Numeric or duration input
- **States** Unchanged, changed or invalid
- **Constraints** Use account weight increments and preserve zero.
- **Alternatives** Strength fields also edits sets and rest.
- **Example** [workouts/next_targets.html:131](../app/frontend/templates/workouts/next_targets.html#L131)
- No live example
- **Consumers** [workouts/next_targets.html:131](../app/frontend/templates/workouts/next_targets.html#L131)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### target-label

Read a strength target in reps or seconds

- _strength.html · current · [_strength.html:1](../app/frontend/templates/_strength.html#L1)
- **Inputs** Prescription with optional load and side
- **Variants** Compact for previews and choices, full for review and reports
- **States** Single rep, timed hold, separate sides, unloaded
- **Constraints** Keep a separate-side instruction even in compact mode.
- **Alternatives** Routine targets includes sets and rest.
- **Example** [programs/_equipment.html:49](../app/frontend/templates/programs/_equipment.html#L49)
- No live example
- **Consumers** [programs/_equipment.html:49](../app/frontend/templates/programs/_equipment.html#L49), [sessions/_exercise.html:72](../app/frontend/templates/sessions/_exercise.html#L72), [sessions/_results.html:7](../app/frontend/templates/sessions/_results.html#L7), [workouts/_targets.html:6](../app/frontend/templates/workouts/_targets.html#L6), [workouts/review.html:58](../app/frontend/templates/workouts/review.html#L58)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### target-name

Identify an Exercise in next targets

- workouts/next_targets.html · current · [workouts/next_targets.html:7](../app/frontend/templates/workouts/next_targets.html#L7)
- **Inputs** Prescribed name and position flag
- **Variants** Plain or positioned
- **States** Repeated movement or alternative
- **Constraints** Include position for ambiguous names.
- **Alternatives** Exercise label supplies author attribution.
- **Example** [workouts/next_targets.html:110](../app/frontend/templates/workouts/next_targets.html#L110)
- No live example
- **Consumers** [workouts/next_targets.html:110](../app/frontend/templates/workouts/next_targets.html#L110), [workouts/next_targets.html:149](../app/frontend/templates/workouts/next_targets.html#L149)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### target-restore

Initialize a direct review or restored Workout

- static/session-dialogs.js · current · [static/session-dialogs.js:115](../app/frontend/static/session-dialogs.js#L115)
- **Inputs** Page form and history state
- **Variants** Direct review or post-save return
- **States** Loaded or saved
- **Constraints** Consume the saved state once.
- **Alternatives** Target review loads the dialog.
- **Example** [static/session-dialogs.js:126](../app/frontend/static/session-dialogs.js#L126)
- No live example
- **Consumers** [static/session-dialogs.js:126](../app/frontend/static/session-dialogs.js#L126)
- **Verify** `e2e/test_progress_workout_journey.py::test_review_next_targets`

### target-review

Load and navigate next targets as a sheet

- static/session-dialogs.js · current · [static/session-dialogs.js:167](../app/frontend/static/session-dialogs.js#L167)
- **Inputs** Target link, optional Exercise and response form
- **Variants** Workout, report or Progress entry
- **States** Loading, editing, confirmation, failed or saved
- **Constraints** Keep modifier navigation, Back and focus return.
- **Alternatives** Target restore handles native pages.
- **Example** [static/session-dialogs.js:266](../app/frontend/static/session-dialogs.js#L266)
- No live example
- **Consumers** [static/session-dialogs.js:266](../app/frontend/static/session-dialogs.js#L266)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### target-saved

Announce a confirmed target update

- static/session-dialogs.js · current · [static/session-dialogs.js:104](../app/frontend/static/session-dialogs.js#L104)
- **Inputs** Shared preference status region
- **Variants** After reload or on a Session report
- **States** Visible then cleared
- **Constraints** Clear only the current message.
- **Alternatives** Feedback owns form alerts.
- **Example** [static/session-dialogs.js:122](../app/frontend/static/session-dialogs.js#L122)
- No live example
- **Consumers** [static/session-dialogs.js:122](../app/frontend/static/session-dialogs.js#L122), [static/session-dialogs.js:192](../app/frontend/static/session-dialogs.js#L192)
- **Verify** `e2e/test_progress_workout_journey.py::test_review_next_targets`

### target-summary

Preview changed prescription units in place

- static/session-dialogs.js · current · [static/session-dialogs.js:1](../app/frontend/static/session-dialogs.js#L1)
- **Inputs** Expanded target entry
- **Variants** Side, load, reps, time or cardio
- **States** Changed or incomplete
- **Constraints** Keep unknown units explicit.
- **Alternatives** Target label formats saved strength data.
- **Example** [static/session-dialogs.js:72](../app/frontend/static/session-dialogs.js#L72)
- No live example
- **Consumers** [static/session-dialogs.js:72](../app/frontend/static/session-dialogs.js#L72)
- **Verify** `e2e/test_progress_workout_journey.py::test_review_next_targets`

### template-actions

Return to results or replace a draft after review

- Planning · template_actions() in components/picker.html · current · [components/picker.html:90](../app/frontend/templates/components/picker.html#L90)
- **Inputs** Active template preview
- **Variants** Program or Workout
- **States** Ready to replace
- **Constraints** Back uses history. Replace affects the unsaved draft only.
- **Alternatives** Publication actions submit a revision.
- **Example** [programs/_template.html:41](../app/frontend/templates/programs/_template.html#L41)
- No live example
- **Consumers** [programs/_template.html:41](../app/frontend/templates/programs/_template.html#L41), [workouts/_template.html:25](../app/frontend/templates/workouts/_template.html#L25)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### template-picker

Compare templates before replacing a draft

- Planning · template_picker() in components/template_picker.html · current · [components/template_picker.html:11](../app/frontend/templates/components/template_picker.html#L11)
- **Inputs** Plans flag, personal templates and available publications
- **Variants** Program or Workout
- **States** Searching, no matches, preview or applied
- **Constraints** Bind template-selection to the correct revision endpoint.
- **Alternatives** Draft-picker appends choices.
- **Example** [workouts/new.html:13](../app/frontend/templates/workouts/new.html#L13)
- No live example
- **Consumers** [programs/new.html:10](../app/frontend/templates/programs/new.html#L10), [workouts/new.html:13](../app/frontend/templates/workouts/new.html#L13)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### template-return

Reopen a template from browser history

- Planning · restoreTemplate() in static/preview.js · current · [static/preview.js:190](../app/frontend/static/preview.js#L190)
- **Inputs** History identity
- **Variants** Program or Workout
- **States** Initial restore or Forward
- **Constraints** Only reopen a template still present in results.
- **Alternatives** Preview navigation manages nested Exercises.
- **Example** [static/preview.js:110](../app/frontend/static/preview.js#L110)
- No live example
- **Consumers** [static/preview.js:110](../app/frontend/static/preview.js#L110)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### template-selection

Filter templates, load a preview, replace a draft and undo

- Planning · templatePicker() in static/preview.js · current · [static/preview.js:204](../app/frontend/static/preview.js#L204)
- **Inputs** Template endpoint and apply callback returning a restore function
- **Variants** Program or Workout
- **States** Loading, failed, empty, preview, replaced or restored
- **Constraints** Only insert a successful same-origin template response. Back restores search and focus.
- **Alternatives** Picker-row appends without preview.
- **Example** [static/program-draft.js:264](../app/frontend/static/program-draft.js#L264)
- No live example
- **Consumers** [static/program-draft.js:264](../app/frontend/static/program-draft.js#L264), [static/workout-draft.js:512](../app/frontend/static/workout-draft.js#L512)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### template-undo

Offer Undo after replacing an unsaved draft

- Planning · template_undo() in components/template_picker.html · current · [components/template_picker.html:1](../app/frontend/templates/components/template_picker.html#L1)
- **Inputs** Snapshot restore callback from template-selection
- **Variants** Program or Workout
- **States** Hidden or applied
- **Constraints** Restore the prior form and positions together.
- **Alternatives** Row undo restores one deletion.
- **Example** [components/template_picker.html:44](../app/frontend/templates/components/template_picker.html#L44)
- No live example
- **Consumers** [components/template_picker.html:44](../app/frontend/templates/components/template_picker.html#L44)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### theme

Choose a semantic color or cover and restore the saved theme before paint

- Shared foundation · current · [base.css:14](../app/frontend/base.css#L14)
- **Inputs** Saved light preference, explicit --cover-0 through --cover-5 and chart data supplied by the feature
- **Variants** --lime and --on for action fills and labels, --accent for readable emphasis, --focus for outlines, --chart for plotted values and --record-gold for personal records
- **States** Dark by default, light via :root.light, dark fallback when storage is unavailable
- **Constraints** Keep contrast roles independent even when colors match. Preserve [import order](../app/frontend/input_styles.css#L1-L15) and the [viewport and startup script](../app/frontend/templates/base.html#L8-L24).
- **Alternatives** Use surfaces for panel depth and typography for emphasis. The account menu owns theme switching.
- **Example** [base.html:30](../app/frontend/templates/base.html#L30)
- No live example
- **Consumers** [base.html:30](../app/frontend/templates/base.html#L30)
- **Verify** `e2e/test_ui_regressions.py::test_navigation_foundations`

### theme-behavior

Update theme action labels and remember appearance locally

- static/account.js · current · [static/account.js:144](../app/frontend/static/account.js#L144)
- **Inputs** Saved browser choice and theme controls
- **Variants** Header, account and training options
- **States** Light, dark, unavailable storage
- **Constraints** Update action labels even if storage is unavailable.
- **Alternatives** Account preferences are saved on the server.
- **Example** [static/account.js:172](../app/frontend/static/account.js#L172)
- No live example
- **Consumers** [static/account.js:172](../app/frontend/static/account.js#L172)
- **Verify** `e2e/test_access_and_dashboard.py::test_theme_and_account_keyboard_navigation`

### theme-switch

Switch between light and dark appearance

- _account.html · current · [_account.html:58](../app/frontend/templates/_account.html#L58)
- **Inputs** Menu or training flag
- **Variants** Header icon, menu row or training row with theme sample
- **States** Switch to light or dark mode
- **Constraints** Name the next action.
- **Alternatives** theme restores the choice before paint.
- **Example** [components/shell.html:9](../app/frontend/templates/components/shell.html#L9)
- No live example
- **Consumers** [_account.html:49](../app/frontend/templates/_account.html#L49), [components/shell.html:9](../app/frontend/templates/components/shell.html#L9), [sessions/_options.html:57](../app/frontend/templates/sessions/_options.html#L57)
- **Verify** `e2e/test_access_and_dashboard.py::test_theme_and_account_keyboard_navigation`

### timer-bindings

Connect clocks and Finish to the active session

- static/cardio-timers.js · current · [static/cardio-timers.js:300](../app/frontend/static/cardio-timers.js#L300)
- **Inputs** Ready events and initial snapshot
- **Variants** Hold and Cardio
- **States** Initial load or replacement
- **Constraints** Share one active timer snapshot.
- **Alternatives** Hold cues handle device preferences.
- **Example** [static/cardio-timers.js:321](../app/frontend/static/cardio-timers.js#L321)
- No live example
- **Consumers** [static/cardio-timers.js:321](../app/frontend/static/cardio-timers.js#L321)
- **Verify** `e2e/test_hold_timer.py::test_mobile_hold_and_cardio`

### timer-change

Request a timer action and show errors

- static/cardio-timers.js · current · [static/cardio-timers.js:144](../app/frontend/static/cardio-timers.js#L144)
- **Inputs** Revision, selection, preparation and action
- **Variants** Start, pause, resume or stop
- **States** Invalid, busy, stale or failed
- **Constraints** Wait for the server before changing state.
- **Alternatives** Saving a result is separate.
- **Example** [static/cardio-timers.js:210](../app/frontend/static/cardio-timers.js#L210)
- No live example
- **Consumers** [static/cardio-timers.js:210](../app/frontend/static/cardio-timers.js#L210)
- **Verify** `e2e/test_hold_timer.py::test_mobile_hold_and_cardio`

### timer-clock

Update both live clocks through preparation and overtime

- static/cardio-timers.js · current · [static/cardio-timers.js:43](../app/frontend/static/cardio-timers.js#L43)
- **Inputs** Timer snapshot and elapsed time
- **Variants** Hold countdown or Cardio stopwatch
- **States** Ready, paused, running or stopped
- **Constraints** Advance only a running effort and signal each boundary once.
- **Alternatives** Attempt clock tracks the session.
- **Example** [static/cardio-timers.js:141](../app/frontend/static/cardio-timers.js#L141)
- No live example
- **Consumers** [static/cardio-timers.js:141](../app/frontend/static/cardio-timers.js#L141), [static/cardio-timers.js:204](../app/frontend/static/cardio-timers.js#L204)
- **Verify** `e2e/test_hold_timer.py::test_mobile_hold_and_cardio`

### timer-control

Bind timer actions to the correct effort

- static/cardio-timers.js · current · [static/cardio-timers.js:187](../app/frontend/static/cardio-timers.js#L187)
- **Inputs** Ready event and effort form
- **Variants** Selected occurrence or set side
- **States** Ready, edited or completed
- **Constraints** Retire controls upon completion.
- **Alternatives** Timer bindings listen across replacements.
- **Example** [static/cardio-timers.js:301](../app/frontend/static/cardio-timers.js#L301)
- No live example
- **Consumers** [static/cardio-timers.js:301](../app/frontend/static/cardio-timers.js#L301), [static/cardio-timers.js:302](../app/frontend/static/cardio-timers.js#L302)
- **Verify** `e2e/test_effort_timers.py::test_effort_timer_propagation`

### timer-cue

Signal hold start or target

- static/cardio-timers.js · current · [static/cardio-timers.js:27](../app/frontend/static/cardio-timers.js#L27)
- **Inputs** Target reached flag
- **Variants** Start or target
- **States** Boundary crossed
- **Constraints** Let hold cues apply user preferences.
- **Alternatives** Rest end signals recovery.
- **Example** [static/cardio-timers.js:53](../app/frontend/static/cardio-timers.js#L53)
- No live example
- **Consumers** [static/active-session.js:1353](../app/frontend/static/active-session.js#L1353), [static/active-session.js:1354](../app/frontend/static/active-session.js#L1354), [static/cardio-timers.js:53](../app/frontend/static/cardio-timers.js#L53), [static/cardio-timers.js:54](../app/frontend/static/cardio-timers.js#L54)
- **Verify** `e2e/test_hold_timer.py::test_mobile_hold_and_cardio`

### timer-decision

Finish with a running effort or return to training

- sessions/_cardio.html · current · [sessions/_cardio.html:245](../app/frontend/templates/sessions/_cardio.html#L245)
- **Inputs** Current timer snapshot
- **Variants** Record duration, discard or Keep training
- **States** Review, pending or stale
- **Constraints** Only Cardio allows recording directly from Finish.
- **Alternatives** Finish summary reviews the whole session.
- **Example** [sessions/active.html:112](../app/frontend/templates/sessions/active.html#L112)
- No live example
- **Consumers** [sessions/active.html:112](../app/frontend/templates/sessions/active.html#L112)
- **Verify** `e2e/test_hold_timer.py::test_mobile_hold_and_cardio`

### timer-duration

Format effort time

- static/cardio-timers.js · current · [static/cardio-timers.js:11](../app/frontend/static/cardio-timers.js#L11)
- **Inputs** Elapsed milliseconds
- **Variants** With or without hours
- **States** Whole seconds
- **Constraints** Exclude fractional seconds.
- **Alternatives** Session duration formats totals.
- **Example** [static/cardio-timers.js:34](../app/frontend/static/cardio-timers.js#L34)
- No live example
- **Consumers** [static/cardio-timers.js:34](../app/frontend/static/cardio-timers.js#L34), [static/cardio-timers.js:37](../app/frontend/static/cardio-timers.js#L37), [static/cardio-timers.js:39](../app/frontend/static/cardio-timers.js#L39), [static/cardio-timers.js:40](../app/frontend/static/cardio-timers.js#L40), [static/cardio-timers.js:62](../app/frontend/static/cardio-timers.js#L62)
- **Verify** `e2e/test_hold_timer.py::test_mobile_hold_and_cardio`

### timer-finish

Submit a reviewed timer decision safely

- static/cardio-timers.js · current · [static/cardio-timers.js:255](../app/frontend/static/cardio-timers.js#L255)
- **Inputs** Notes and reviewed timer revision
- **Variants** Record, discard or no running effort
- **States** Pending, finished, changed or retry
- **Constraints** Request a new decision when the timer changes.
- **Alternatives** Cardio save records a single effort.
- **Example** [static/cardio-timers.js:308](../app/frontend/static/cardio-timers.js#L308)
- No live example
- **Consumers** [static/cardio-timers.js:308](../app/frontend/static/cardio-timers.js#L308), [static/cardio-timers.js:312](../app/frontend/static/cardio-timers.js#L312)
- **Verify** `e2e/test_cardio_session.py::test_mobile_mixed_session_records_repeated_cardio_and_strength`

### timer-refresh

Offer Refresh session after another tab changes exercise

- static/cardio-timers.js · current · [static/cardio-timers.js:242](../app/frontend/static/cardio-timers.js#L242)
- **Inputs** Stale Finish response
- **Variants** Focused recovery action
- **States** Outdated selection
- **Constraints** Warn that refresh loses unsaved input.
- **Alternatives** Timer review handles visible efforts.
- **Example** [static/cardio-timers.js:287](../app/frontend/static/cardio-timers.js#L287)
- No live example
- **Consumers** [static/cardio-timers.js:287](../app/frontend/static/cardio-timers.js#L287)
- **Verify** `e2e/test_exercise_alternatives.py::test_finish_refresh_after_another_tab_times_a_different_option`

### timer-review

Identify the running effort during Finish

- static/cardio-timers.js · current · [static/cardio-timers.js:225](../app/frontend/static/cardio-timers.js#L225)
- **Inputs** Current timer and conflict message
- **Variants** Hold with set side or Cardio
- **States** Review or renewed decision
- **Constraints** Hide Record for holds.
- **Alternatives** Timer refresh handles a different selection.
- **Example** [static/cardio-timers.js:286](../app/frontend/static/cardio-timers.js#L286)
- No live example
- **Consumers** [static/cardio-timers.js:286](../app/frontend/static/cardio-timers.js#L286), [static/cardio-timers.js:307](../app/frontend/static/cardio-timers.js#L307)
- **Verify** `e2e/test_hold_timer.py::test_mobile_hold_and_cardio`

### timer-snapshot

Restore effort controls and keyboard focus

- static/cardio-timers.js · current · [static/cardio-timers.js:71](../app/frontend/static/cardio-timers.js#L71)
- **Inputs** Server snapshot and requested controls
- **Variants** Hold side or Cardio occurrence
- **States** Running, paused, stopped or stale
- **Constraints** Ignore replaced controls and preserve newer drafts.
- **Alternatives** Timer change requests an update.
- **Example** [static/cardio-timers.js:173](../app/frontend/static/cardio-timers.js#L173)
- No live example
- **Consumers** [static/cardio-timers.js:173](../app/frontend/static/cardio-timers.js#L173), [static/cardio-timers.js:284](../app/frontend/static/cardio-timers.js#L284), [static/cardio-timers.js:317](../app/frontend/static/cardio-timers.js#L317)
- **Verify** `e2e/test_exercise_alternatives.py::test_late_timer_snapshot_preserves_new_selection_duration`

### toggle-targets

Expand or collapse all target disclosures

- Standalone and nested Workout drafts · current · [static/workout-draft.js:291](../app/frontend/static/workout-draft.js#L291)
- **Inputs** Position list and toggle
- **Variants** Expand or collapse
- **States** Hidden, all open or some closed
- **Constraints** Expose the next action by name.
- **Alternatives** A position summary toggles only one row.
- **Example** [static/workout-draft.js:484](../app/frontend/static/workout-draft.js#L484)
- No live example
- **Consumers** [static/workout-draft.js:304](../app/frontend/static/workout-draft.js#L304), [static/workout-draft.js:429](../app/frontend/static/workout-draft.js#L429), [static/workout-draft.js:484](../app/frontend/static/workout-draft.js#L484)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### training-action

Start or resume training in a recommendation

- home/_workout_row.html · current · [home/_workout_row.html:75](../app/frontend/templates/home/_workout_row.html#L75)
- **Inputs** Placement path, role, number and rest window
- **Variants** Compact row or prominent lead
- **States** Ready, early, saving or retry
- **Constraints** Use native POST for starts and Resume links for existing attempts.
- **Alternatives** Workout-start lacks the rotation label and early start state.
- **Example** [components/resume.html:16](../app/frontend/templates/components/resume.html#L16)
- No live example
- **Consumers** [components/resume.html:16](../app/frontend/templates/components/resume.html#L16), [home/_workout_row.html:75](../app/frontend/templates/home/_workout_row.html#L75)
- **Verify** `e2e/test_dashboard_training.py::test_retry_training_start`

### training-calendar

Browse the last year of local training

- Progress · current · [progress/_calendar.html:5](../app/frontend/templates/progress/_calendar.html#L5)
- **Inputs** Activity days, week indices and dates
- **Variants** Year grid and table trigger
- **States** Populated or empty
- **Constraints** Keep the year independent of period selection.
- **Alternatives** Dashboard activity shows recent weeks.
- **Example** [progress/_calendar.html:5](../app/frontend/templates/progress/_calendar.html#L5)
- No live example
- **Consumers** [progress/_calendar.html:5](../app/frontend/templates/progress/_calendar.html#L5)
- **Verify** `e2e/test_progress_visuals.py::test_progress_visuals`

### training-card

Group one Program’s recommended training

- home/_training.html · current · [home/_training.html:34](../app/frontend/templates/home/_training.html#L34)
- **Inputs** Program cover, lead and next identities
- **Variants** Featured or grid article
- **States** Ready, paused, scheduled or completed
- **Constraints** Clamp cover keys to 0–5 and keep a distinct rotation row.
- **Alternatives** Collection-tile opens a plan without starts.
- **Example** [home/_training.html:34](../app/frontend/templates/home/_training.html#L34)
- No live example
- **Consumers** [home/_training.html:34](../app/frontend/templates/home/_training.html#L34)
- **Verify** `e2e/test_training_propagation.py::test_training_propagation`

### training-choices

Review available starts within one Program

- home/_choices.html · current · [home/_choices.html:3](../app/frontend/templates/home/_choices.html#L3)
- **Inputs** Run, completion, regular and optional Workouts
- **Variants** Expanded or inline
- **States** Paused, supplementary only or no starts
- **Constraints** Leave the featured Workout out of the remaining list.
- **Alternatives** Training-card owns the lead and rotation.
- **Example** [home/_training.html:64](../app/frontend/templates/home/_training.html#L64)
- No live example
- **Consumers** [home/_training.html:64](../app/frontend/templates/home/_training.html#L64), [home/_training.html:67](../app/frontend/templates/home/_training.html#L67)
- **Verify** `e2e/test_training_propagation.py::test_training_propagation`

### training-counts

Open personal Programs, Workouts and Exercises by count

- home/_dashboard.html · current · [home/_dashboard.html:13](../app/frontend/templates/home/_dashboard.html#L13)
- **Inputs** Three unarchived counts
- **Variants** Inline or wrapped navigation
- **States** Zero or populated
- **Constraints** Exclude placements and catalog Exercises.
- **Alternatives** Discover-shortcuts counts published choices.
- **Example** [home/_dashboard.html:9](../app/frontend/templates/home/_dashboard.html#L9)
- No live example
- **Consumers** [home/_dashboard.html:9](../app/frontend/templates/home/_dashboard.html#L9)
- **Verify** `e2e/test_access_and_dashboard.py::test_dashboard_shortcuts_and_empty_state`

### training-day

Inspect completed and scheduled training for one date

- home/_week.html · current · [home/_week.html:24](../app/frontend/templates/home/_week.html#L24)
- **Inputs** Local date, finished attempts and scheduled Workouts
- **Variants** History and schedule in a choice sheet
- **States** Empty, single or multiple finishes
- **Constraints** Link to each attempt and personal placement.
- **Alternatives** Recent-sessions spans several days.
- **Example** [home/_week.html:100](../app/frontend/templates/home/_week.html#L100)
- No live example
- **Consumers** [home/_week.html:100](../app/frontend/templates/home/_week.html#L100)
- **Verify** `e2e/test_dashboard_visit.py::test_dashboard_visit`

### training-decision

Keep training or confirm the end of an attempt

- sessions/_review.html · current · [sessions/_review.html:75](../app/frontend/templates/sessions/_review.html#L75)
- **Inputs** Discard flag
- **Variants** Finish workout or Discard workout
- **States** Hidden during notes, ready or submitting
- **Constraints** Dismiss without submitting. Finish targets the separate header form.
- **Alternatives** Choice sheet confirmations cancel via formmethod and have no training draft.
- **Example** [sessions/_review.html:115](../app/frontend/templates/sessions/_review.html#L115)
- No live example
- **Consumers** [sessions/_options.html:92](../app/frontend/templates/sessions/_options.html#L92), [sessions/_review.html:115](../app/frontend/templates/sessions/_review.html#L115)
- **Verify** `e2e/test_training_review.py::test_training_review_propagation`

### training-disclosure

Expand a compact review beside a training summary

- sessions.css · current · [sessions.css:426](../app/frontend/sessions.css#L426)
- **Inputs** Native details and summary
- **Variants** Resistance or skipped efforts
- **States** Closed or open
- **Constraints** Keep the chevron aligned with the label.
- **Alternatives** Effort notes expand editable details.
- **Example** [sessions/_sets.html:3](../app/frontend/templates/sessions/_sets.html#L3)
- No live example
- **Consumers** [sessions/_sets.html:3](../app/frontend/templates/sessions/_sets.html#L3), [sessions/_sets.html:286](../app/frontend/templates/sessions/_sets.html#L286)
- **Verify** `e2e/test_hold_progress.py::test_confirm_resistance_after_three_holds`

### training-frame

Keep the active logger and queue reachable

- sessions/active.html · current · [sessions/active.html:9](../app/frontend/templates/sessions/active.html#L9)
- **Inputs** Attempt and timer availability
- **Variants** Wide sidebar or single column
- **States** Loading or interactive
- **Constraints** Own only layout boundaries and versioned startup.
- **Alternatives** Main navigation is hidden while training.
- **Example** [sessions/active.html:9](../app/frontend/templates/sessions/active.html#L9)
- No live example
- **Consumers** [sessions/active.html:9](../app/frontend/templates/sessions/active.html#L9)
- **Verify** `e2e/test_active_navigation.py::test_active_navigation_propagation`

### training-heading

Name and dismiss an Active Session dialog

- sessions/_training.html · current · [sessions/_training.html:1](../app/frontend/templates/sessions/_training.html#L1)
- **Inputs** ID, title and Exercise mode
- **Variants** Options or scrollable Exercise title
- **States** Closed, open or focused
- **Constraints** Exercise dismisses inside its own card. Never submit the surrounding form.
- **Alternatives** Choice sheet uses browser history.
- **Example** [sessions/_options.html:32](../app/frontend/templates/sessions/_options.html#L32)
- No live example
- **Consumers** [sessions/_exercise.html:105](../app/frontend/templates/sessions/_exercise.html#L105), [sessions/_exercise.html:202](../app/frontend/templates/sessions/_exercise.html#L202), [sessions/_options.html:32](../app/frontend/templates/sessions/_options.html#L32), [sessions/_options.html:44](../app/frontend/templates/sessions/_options.html#L44), [sessions/_options.html:69](../app/frontend/templates/sessions/_options.html#L69), [sessions/_options.html:86](../app/frontend/templates/sessions/_options.html#L86), [sessions/_options.html:105](../app/frontend/templates/sessions/_options.html#L105), [sessions/_review.html:104](../app/frontend/templates/sessions/_review.html#L104)
- **Verify** `e2e/test_active_navigation.py::test_active_navigation_propagation`

### training-links

Open Program details and scheduling from training

- home/_choices.html · current · [home/_choices.html:80](../app/frontend/templates/home/_choices.html#L80)
- **Inputs** Program and training availability
- **Variants** View alone or with Schedule
- **States** Paused, unassigned or scheduled
- **Constraints** Keep a full page destination behind the dialog.
- **Alternatives** Training-week targets one weekday.
- **Example** [home/_choices.html:80](../app/frontend/templates/home/_choices.html#L80)
- No live example
- **Consumers** [home/_choices.html:80](../app/frontend/templates/home/_choices.html#L80)
- **Verify** `e2e/test_access_and_dashboard.py::test_featured_workout_and_current_schedule`

### training-menu

Activate training options and dismiss dialogs

- static/active-session.js · current · [static/active-session.js:883](../app/frontend/static/active-session.js#L883)
- **Inputs** Active options and current notes
- **Variants** Dock, sidebar or header
- **States** Disabled, open or closed
- **Constraints** Return the lineup after dismissing.
- **Alternatives** Account controls are site wide.
- **Example** [static/active-session.js:921](../app/frontend/static/active-session.js#L921)
- No live example
- **Consumers** [static/active-session.js:921](../app/frontend/static/active-session.js#L921)
- **Verify** `e2e/test_active_session_js.py::test_training_options_and_resume`

### training-option

Launch one training action

- sessions/_options.html · current · [sessions/_options.html:3](../app/frontend/templates/sessions/_options.html#L3)
- **Inputs** Icon, label, action and detail
- **Variants** Order, preferences, notes or discard
- **States** Current settings or note summary
- **Constraints** Show current weight step and preparation together.
- **Alternatives** Account links navigate away.
- **Example** [sessions/_options.html:55](../app/frontend/templates/sessions/_options.html#L55)
- No live example
- **Consumers** [sessions/_options.html:54](../app/frontend/templates/sessions/_options.html#L54), [sessions/_options.html:55](../app/frontend/templates/sessions/_options.html#L55), [sessions/_options.html:56](../app/frontend/templates/sessions/_options.html#L56), [sessions/_options.html:58](../app/frontend/templates/sessions/_options.html#L58)
- **Verify** `e2e/test_active_navigation.py::test_active_navigation_propagation`

### training-preferences

Change training preferences without leaving the Exercise

- sessions/_options.html · current · [sessions/_options.html:62](../app/frontend/templates/sessions/_options.html#L62)
- **Inputs** Signed-in user
- **Variants** Weight steps and Hold preparation
- **States** Saved or rejected
- **Constraints** Keep independent form submissions.
- **Alternatives** Account sheet submits settings together.
- **Example** [sessions/_options.html:76](../app/frontend/templates/sessions/_options.html#L76)
- No live example
- **Consumers** [sessions/_options.html:76](../app/frontend/templates/sessions/_options.html#L76)
- **Verify** `e2e/test_active_session_js.py::test_training_options_and_resume`

### training-preview

Preview or pair a featured Workout

- home/_workout_row.html · current · [home/_workout_row.html:85](../app/frontend/templates/home/_workout_row.html#L85)
- **Inputs** Personal placement and visit availability
- **Variants** Link or pairing trigger
- **States** Ready or hidden until enhanced
- **Constraints** Keep preview independent of starting.
- **Alternatives** Training-action starts an attempt.
- **Example** [home/_workout_row.html:85](../app/frontend/templates/home/_workout_row.html#L85)
- No live example
- **Consumers** [components/schedule.html:60](../app/frontend/templates/components/schedule.html#L60), [home/_workout_row.html:85](../app/frontend/templates/home/_workout_row.html#L85)
- **Verify** `e2e/test_dashboard_visit.py::test_dashboard_visit`

### training-progress

Open options and show Workout progress

- sessions/_navigation.html · current · [sessions/_navigation.html:25](../app/frontend/templates/sessions/_navigation.html#L25)
- **Inputs** Effort counts
- **Variants** Sticky header
- **States** Disabled until ready, in progress or complete
- **Constraints** Count efforts separately from Exercises.
- **Alternatives** Queue counts completed Exercises.
- **Example** [sessions/active.html:13](../app/frontend/templates/sessions/active.html#L13)
- No live example
- **Consumers** [sessions/active.html:13](../app/frontend/templates/sessions/active.html#L13)
- **Verify** `e2e/test_active_session_js.py::test_training_options_and_resume`

### training-setup

Connect Active Session controls to accepted result changes

- static/active-session.js · current · [static/active-session.js:734](../app/frontend/static/active-session.js#L734)
- **Inputs** Result editor and saved result formatter
- **Variants** Strength, Cardio or mixed
- **States** Editing or reviewing
- **Constraints** Refresh visible totals and the corresponding entry after correction.
- **Alternatives** Training menu opens individual dialogs.
- **Example** [sessions/active.html:123](../app/frontend/templates/sessions/active.html#L123)
- No live example
- **Consumers** [sessions/active.html:123](../app/frontend/templates/sessions/active.html#L123)
- **Verify** `e2e/test_focused_training.py::test_review_all_logged`

### training-start

Announce pending starts and restore retry focus

- static/account.js · current · [static/account.js:255](../app/frontend/static/account.js#L255)
- **Inputs** Submitted form and pending flag
- **Variants** Regular, Supplementary, visit and handoff start buttons or form busy state
- **States** Saving, conflict or failure
- **Constraints** Use shared setSaving only for participating buttons.
- **Alternatives** Native saves navigate without a fetched sheet.
- **Example** [static/session-dialogs.js:354](../app/frontend/static/session-dialogs.js#L354)
- No live example
- **Consumers** [static/session-dialogs.js:354](../app/frontend/static/session-dialogs.js#L354), [static/session-dialogs.js:397](../app/frontend/static/session-dialogs.js#L397)
- **Verify** `e2e/test_dashboard_training.py::test_retry_training_start`

### training-suggestions

Return to training from Dashboard or Current

- home/_suggestions.html · current · [home/_suggestions.html:1](../app/frontend/templates/home/_suggestions.html#L1)
- **Inputs** Private training context and Current flag
- **Variants** Featured stack or Library grid
- **States** Ready, paused, paired, active or empty
- **Constraints** Preserve the server selection and include each visit once.
- **Alternatives** Library navigation supplies the Current heading.
- **Example** [programs/current.html:8](../app/frontend/templates/programs/current.html#L8)
- No live example
- **Consumers** [home/_dashboard.html:27](../app/frontend/templates/home/_dashboard.html#L27), [programs/current.html:8](../app/frontend/templates/programs/current.html#L8)
- **Verify** `e2e/test_training_propagation.py::test_training_propagation`

### training-symbols

Supply icons to generated training controls

- sessions/_navigation.html · current · [sessions/_navigation.html:40](../app/frontend/templates/sessions/_navigation.html#L40)
- **Inputs** Known icon names
- **Variants** Queue, timer and review
- **States** Ready to clone
- **Constraints** Use the common icon paths.
- **Alternatives** Icon renders a single symbol.
- **Example** [sessions/active.html:17](../app/frontend/templates/sessions/active.html#L17)
- No live example
- **Consumers** [sessions/active.html:17](../app/frontend/templates/sessions/active.html#L17)
- **Verify** `e2e/test_active_session_js.py::test_move_unfinished_by_keyboard`

### training-target

Read the prescribed dose during training

- sessions/_navigation.html · current · [sessions/_navigation.html:57](../app/frontend/templates/sessions/_navigation.html#L57)
- **Inputs** Target sets, reps, seconds, load, side and rest
- **Variants** Timed or counted
- **States** With or without rest
- **Constraints** Leave resistance editing separate.
- **Alternatives** Target label omits rest.
- **Example** [sessions/active.html:46](../app/frontend/templates/sessions/active.html#L46)
- No live example
- **Consumers** [sessions/active.html:46](../app/frontend/templates/sessions/active.html#L46)
- **Verify** `e2e/test_exercise_alternatives.py::test_exercise_guide_and_picker`

### training-title

Highlight training links on hover and keyboard focus

- home/_workout_row.html · current · [home/_workout_row.html:28](../app/frontend/templates/home/_workout_row.html#L28)
- **Inputs** Program or Workout title
- **Variants** Card, suggestion or reminder
- **States** Rest or focus
- **Constraints** Preserve featured cover contrast.
- **Alternatives** Training-preview opens the lead Workout.
- **Example** [home/_workout_row.html:28](../app/frontend/templates/home/_workout_row.html#L28)
- No live example
- **Consumers** [home/_program.html:15](../app/frontend/templates/home/_program.html#L15), [home/_reminders.html:123](../app/frontend/templates/home/_reminders.html#L123), [home/_workout_row.html:28](../app/frontend/templates/home/_workout_row.html#L28)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### training-week

Choose a weekday to edit the Current schedule

- home/_choices.html · current · [home/_choices.html:6](../app/frontend/templates/home/_choices.html#L6)
- **Inputs** Local week, assignments and Run completions
- **Variants** Current grid or wide single card
- **States** Today, completed, assigned or flexible
- **Constraints** Provide the Program schedule URL without scripts.
- **Alternatives** Week-picker opens day history.
- **Example** [home/_choices.html:6](../app/frontend/templates/home/_choices.html#L6)
- No live example
- **Consumers** [home/_choices.html:6](../app/frontend/templates/home/_choices.html#L6)
- **Verify** `e2e/test_access_and_dashboard.py::test_featured_workout_and_current_schedule`

### trend-heading

Show the latest result and choose a chart measure

- Progress · current · [progress/_controls.html:214](../app/frontend/templates/progress/_controls.html#L214)
- **Inputs** Title, latest value and table target
- **Variants** Week or attempt
- **States** Available or missing
- **Constraints** Use the measure menu and switch with the same selection.
- **Alternatives** Overview changes grouping separately.
- **Example** [progress/_exercise.html:170](../app/frontend/templates/progress/_exercise.html#L170)
- No live example
- **Consumers** [progress/_exercise.html:170](../app/frontend/templates/progress/_exercise.html#L170), [progress/_programs.html:59](../app/frontend/templates/progress/_programs.html#L59), [progress/_workouts.html:42](../app/frontend/templates/progress/_workouts.html#L42)
- **Verify** `e2e/test_progress_workout_journey.py::test_workout_progress_switches_metric_and_links_finished_attempts`

### trend-series

Draw contiguous line segments against a labeled scale

- Progress · current · [progress/_controls.html:246](../app/frontend/templates/progress/_controls.html#L246)
- **Inputs** Unit, chart ticks and segment coordinates
- **Variants** Workout or Exercise
- **States** Sparse, connected or missing
- **Constraints** Never connect across missing measurements.
- **Alternatives** Period plot groups results into bars.
- **Example** [progress/_series.html:19](../app/frontend/templates/progress/_series.html#L19)
- No live example
- **Consumers** [progress/_series.html:19](../app/frontend/templates/progress/_series.html#L19), [progress/_series.html:29](../app/frontend/templates/progress/_series.html#L29)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### typography

Set body copy, headings and compact tags

- Shared foundation · current · [base.css:114](../app/frontend/base.css#L114)
- **Inputs** Text, heading level and language
- **Variants** Use data-size conflict for direct start recovery, report for the Workout title and stat for a responsive total. Use data-size week for responsive weekday headings. Barlow for body, tabular figures, .display and .tag. Anton for .headline and h1.display. Use data-size program for a wrapping training summary with optional grid or solo data-layout in Current, or cover, compact-cover or section for responsive summaries. Publication review uses publication for its title, panel for approval headings and releases for the bundled Exercise group. Use empty and effort for missing or past results, match and selected for Exercise search, and editor for the responsive form heading.
- **States** Font loading, fallback and enlarged text
- **Constraints** Let long headings wrap. Leave measured chart dimensions with the chart.
- **Alternatives** Use theme for label colors and page-frame for alignment.
- **Example** [home/_dashboard.html:5](../app/frontend/templates/home/_dashboard.html#L5)
- No live example
- **Consumers** [components/draft_actions.html:17](../app/frontend/templates/components/draft_actions.html#L17), [components/library_cards.html:25](../app/frontend/templates/components/library_cards.html#L25), [components/preview_title.html:4](../app/frontend/templates/components/preview_title.html#L4), [components/private_exercises.html:9](../app/frontend/templates/components/private_exercises.html#L9), [components/private_exercises.html:46](../app/frontend/templates/components/private_exercises.html#L46), [components/publication.html:8](../app/frontend/templates/components/publication.html#L8), [components/publication.html:171](../app/frontend/templates/components/publication.html#L171), [components/workout_editor.html:33](../app/frontend/templates/components/workout_editor.html#L33), [components/workout_editor.html:77](../app/frontend/templates/components/workout_editor.html#L77), [components/workout_editor.html:112](../app/frontend/templates/components/workout_editor.html#L112), [error.html:17](../app/frontend/templates/error.html#L17), [exercises/_release.html:3](../app/frontend/templates/exercises/_release.html#L3), [home/_dashboard.html:5](../app/frontend/templates/home/_dashboard.html#L5), [home/_program.html:18](../app/frontend/templates/home/_program.html#L18), [home/landing.html:13](../app/frontend/templates/home/landing.html#L13), [programs/_comparison.html:4](../app/frontend/templates/programs/_comparison.html#L4), [programs/_details.html:130](../app/frontend/templates/programs/_details.html#L130), [programs/_details.html:221](../app/frontend/templates/programs/_details.html#L221), [programs/_preferences.html:62](../app/frontend/templates/programs/_preferences.html#L62), [programs/_preview.html:41](../app/frontend/templates/programs/_preview.html#L41), [programs/_preview.html:62](../app/frontend/templates/programs/_preview.html#L62), [programs/_publication.html:119](../app/frontend/templates/programs/_publication.html#L119), [programs/_routine_selection.html:2](../app/frontend/templates/programs/_routine_selection.html#L2), [programs/_template.html:14](../app/frontend/templates/programs/_template.html#L14), [programs/_unavailable.html:4](../app/frontend/templates/programs/_unavailable.html#L4), [programs/restart_options.html:4](../app/frontend/templates/programs/restart_options.html#L4), [programs/restart_options.html:18](../app/frontend/templates/programs/restart_options.html#L18), [progress/_exercise.html:57](../app/frontend/templates/progress/_exercise.html#L57), [sessions/_cardio.html:254](../app/frontend/templates/sessions/_cardio.html#L254), [sessions/_report.html:19](../app/frontend/templates/sessions/_report.html#L19), [sessions/_report.html:98](../app/frontend/templates/sessions/_report.html#L98), [sessions/start_conflict.html:13](../app/frontend/templates/sessions/start_conflict.html#L13), [settings.html:14](../app/frontend/templates/settings.html#L14), [workouts/_catalog_actions.html:7](../app/frontend/templates/workouts/_catalog_actions.html#L7), [workouts/_details.html:118](../app/frontend/templates/workouts/_details.html#L118), [workouts/_details.html:175](../app/frontend/templates/workouts/_details.html#L175), [workouts/_positions.html:14](../app/frontend/templates/workouts/_positions.html#L14), [workouts/_positions.html:40](../app/frontend/templates/workouts/_positions.html#L40), [workouts/_positions.html:317](../app/frontend/templates/workouts/_positions.html#L317), [workouts/_prescribe.html:29](../app/frontend/templates/workouts/_prescribe.html#L29), [workouts/_prescribe.html:60](../app/frontend/templates/workouts/_prescribe.html#L60), [workouts/_prescribe.html:189](../app/frontend/templates/workouts/_prescribe.html#L189), [workouts/_summary.html:23](../app/frontend/templates/workouts/_summary.html#L23), [workouts/review.html:9](../app/frontend/templates/workouts/review.html#L9), [workouts/review.html:28](../app/frontend/templates/workouts/review.html#L28)
- **Verify** `e2e/test_ui_regressions.py::test_ui_screenshots_training`

### unavailable-programs

Remove withdrawn Programs from Saved

- Library and Discover · current · [programs/_unavailable.html:1](../app/frontend/templates/programs/_unavailable.html#L1)
- **Inputs** Unavailable listings and Library query
- **Variants** Unavailable removal row
- **States** One or multiple withdrawn Programs
- **Constraints** Keep private copies intact.
- **Alternatives** Saved-grid handles available Programs.
- **Example** [programs/saved.html:19](../app/frontend/templates/programs/saved.html#L19)
- No live example
- **Consumers** [programs/saved.html:19](../app/frontend/templates/programs/saved.html#L19)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### undo-result

Reopen an eligible result after Undo

- static/active-session.js · current · [static/active-session.js:635](../app/frontend/static/active-session.js#L635)
- **Inputs** Returned page, card and effort
- **Variants** Set, side or Cardio
- **States** Restored or stale
- **Constraints** Keep sibling drafts and timers intact.
- **Alternatives** Latest result decides eligibility.
- **Example** [static/active-session.js:720](../app/frontend/static/active-session.js#L720)
- No live example
- **Consumers** [static/active-session.js:720](../app/frontend/static/active-session.js#L720)
- **Verify** `e2e/test_focused_training.py::test_undo_reopens_final_set_and_keeps_sibling_draft`

### upcoming-action

Generate next Exercise and return to timer actions

- static/active-session.js · current · [static/active-session.js:1098](../app/frontend/static/active-session.js#L1098)
- **Inputs** Current cards and running effort
- **Variants** Up next or timer
- **States** Available or hidden
- **Constraints** Skip completed occurrences.
- **Alternatives** Queue lists every occurrence.
- **Example** [static/active-session.js:1093](../app/frontend/static/active-session.js#L1093)
- No live example
- **Consumers** [static/active-session.js:1093](../app/frontend/static/active-session.js#L1093)
- **Verify** `e2e/test_active_session_js.py::test_move_unfinished_by_keyboard`

### use-previous-cardio

Copy applicable Cardio values

- static/active-session.js · current · [static/active-session.js:242](../app/frontend/static/active-session.js#L242)
- **Inputs** Form and measurements
- **Variants** Use last or accepted result
- **States** Previous or saved
- **Constraints** Never copy notes or timer state.
- **Alternatives** Set position copies load and count.
- **Example** [static/active-session.js:306](../app/frontend/static/active-session.js#L306)
- No live example
- **Consumers** [static/active-session.js:306](../app/frontend/static/active-session.js#L306), [static/active-session.js:355](../app/frontend/static/active-session.js#L355)
- **Verify** `e2e/test_cardio_session.py::test_use_last_preserves_cardio_timer_and_validates_metres`

### variation-credit

Credit the original plan and public author

- Community publication and review · current · [components/publication.html:164](../app/frontend/templates/components/publication.html#L164)
- **Inputs** Source name and author
- **Variants** Program or Workout
- **States** Official or Community source
- **Constraints** Use the reviewed public source.
- **Alternatives** Preview credit identifies the current listing.
- **Example** [programs/_publication.html:25](../app/frontend/templates/programs/_publication.html#L25)
- No live example
- **Consumers** [programs/_preview.html:6](../app/frontend/templates/programs/_preview.html#L6), [programs/_publication.html:25](../app/frontend/templates/programs/_publication.html#L25), [workouts/_publication_info.html:5](../app/frontend/templates/workouts/_publication_info.html#L5)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### visit-fallback

Pair a Regular Workout without scripts

- home/_workout_row.html · current · [home/_workout_row.html:92](../app/frontend/templates/home/_workout_row.html#L92)
- **Inputs** Regular start path and due reminders
- **Variants** Inline disclosure with selects
- **States** Closed or open
- **Constraints** Use the same visit-order values and defaults as the sheet.
- **Alternatives** Visit-planner adds a live preview.
- **Example** [home/_workout_row.html:92](../app/frontend/templates/home/_workout_row.html#L92)
- No live example
- **Consumers** [components/schedule.html:62](../app/frontend/templates/components/schedule.html#L62), [home/_workout_row.html:92](../app/frontend/templates/home/_workout_row.html#L92)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### visit-handoff

Continue or end a paired visit

- sessions/_visit.html · current · [sessions/_visit.html:1](../app/frontend/templates/sessions/_visit.html#L1)
- **Inputs** Visit token, ordered queue and optional report
- **Variants** Dashboard, Current or matching report
- **States** Ready or retry
- **Constraints** Start each Workout as a separate Session.
- **Alternatives** Resume reopens an existing attempt.
- **Example** [home/_training.html:7](../app/frontend/templates/home/_training.html#L7)
- No live example
- **Consumers** [home/_training.html:7](../app/frontend/templates/home/_training.html#L7), [sessions/detail.html:20](../app/frontend/templates/sessions/detail.html#L20)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### visit-order

Put a Supplementary Workout before or after regular training

- components/schedule.html · current · [components/schedule.html:17](../app/frontend/templates/components/schedule.html#L17)
- **Inputs** Placement and preferred order
- **Variants** Radios or no-script options
- **States** Before, After or Omit
- **Constraints** Omission only applies to this visit.
- **Alternatives** Reminder fields set a lasting preference.
- **Example** [home/_arrange.html:36](../app/frontend/templates/home/_arrange.html#L36)
- No live example
- **Consumers** [home/_arrange.html:36](../app/frontend/templates/home/_arrange.html#L36), [home/_workout_row.html:99](../app/frontend/templates/home/_workout_row.html#L99)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### visit-picker

Generate Regular Workout options and choose a visit start

- static/schedule.js · current · [static/schedule.js:131](../app/frontend/static/schedule.js#L131)
- **Inputs** Available starts, Program names and estimates
- **Variants** Multiple, single or direct start
- **States** Initial, changed or reopened
- **Constraints** Use the selected destination and disambiguate matching placement names.
- **Alternatives** Visit-preview computes order and duration.
- **Example** [static/schedule.js:175](../app/frontend/static/schedule.js#L175)
- No live example
- **Consumers** [static/schedule.js:175](../app/frontend/static/schedule.js#L175)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### visit-planner

Arrange Workouts for one visit

- home/_arrange.html · current · [home/_arrange.html:5](../app/frontend/templates/home/_arrange.html#L5)
- **Inputs** Due placements and estimates
- **Variants** Regular picker or fixed start
- **States** Before, After, Omit or combined
- **Constraints** Use a separate Session for every start.
- **Alternatives** Visit-order supplies each choice.
- **Example** [home/_training.html:78](../app/frontend/templates/home/_training.html#L78)
- No live example
- **Consumers** [home/_training.html:78](../app/frontend/templates/home/_training.html#L78), [workouts/_details.html:32](../app/frontend/templates/workouts/_details.html#L32)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### visit-preview

Preview ordered Workouts and total duration

- static/schedule.js · current · [static/schedule.js:108](../app/frontend/static/schedule.js#L108)
- **Inputs** Visit form and chosen Regular Workout
- **Variants** Known or unknown duration
- **States** Selected or omitted
- **Constraints** Only sum complete estimates.
- **Alternatives** Visit-handoff opens the next attempt.
- **Example** [static/schedule.js:142](../app/frontend/static/schedule.js#L142)
- No live example
- **Consumers** [static/schedule.js:142](../app/frontend/static/schedule.js#L142)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### visit-start

Start the planned visit once

- components/schedule.html · current · [components/schedule.html:42](../app/frontend/templates/components/schedule.html#L42)
- **Inputs** Native visit form and fallback flag
- **Variants** Sheet or inline disclosure
- **States** Ready or saving
- **Constraints** Submit only the selected placement order.
- **Alternatives** Visit-handoff advances an existing queue.
- **Example** [home/_arrange.html:43](../app/frontend/templates/home/_arrange.html#L43)
- No live example
- **Consumers** [home/_arrange.html:43](../app/frontend/templates/home/_arrange.html#L43), [home/_workout_row.html:103](../app/frontend/templates/home/_workout_row.html#L103)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### visit-trigger

Supply a Regular Workout to the visit planner

- components/schedule.html · current · [components/schedule.html:55](../app/frontend/templates/components/schedule.html#L55)
- **Inputs** Program, Workout, estimate and start path
- **Variants** Direct detail action or picker source
- **States** Hidden until available
- **Constraints** Provide the server destination per Workout.
- **Alternatives** Reminder-start skips pairing.
- **Example** [workouts/_details.html:67](../app/frontend/templates/workouts/_details.html#L67)
- No live example
- **Consumers** [home/_workout_row.html:89](../app/frontend/templates/home/_workout_row.html#L89), [workouts/_details.html:67](../app/frontend/templates/workouts/_details.html#L67)
- **Verify** `e2e/test_schedule_propagation.py::test_schedule_propagation`

### week-picker

Select a day of the current training week

- home/_week.html · current · [home/_week.html:71](../app/frontend/templates/home/_week.html#L71)
- **Inputs** Local days, assignments and finishes
- **Variants** Seven day buttons
- **States** Today, selected, scheduled or completed
- **Constraints** Separate selection from completion and expose counts.
- **Alternatives** Training-week edits a Program.
- **Example** [home/_week.html:71](../app/frontend/templates/home/_week.html#L71)
- No live example
- **Consumers** [home/_week.html:71](../app/frontend/templates/home/_week.html#L71)
- **Verify** `e2e/test_weekly_goal.py::test_weekly_goal_and_day_links`

### week-result

Read a weekly Program total

- Progress · current · [progress/_programs.html:5](../app/frontend/templates/progress/_programs.html#L5)
- **Inputs** Point, selected measure and unit
- **Variants** Time, load, count or Cardio
- **States** Recorded or unknown
- **Constraints** Keep exact measurement units in the table.
- **Alternatives** Exercise value covers individual attempts.
- **Example** [progress/_programs.html:59](../app/frontend/templates/progress/_programs.html#L59)
- No live example
- **Consumers** [progress/_focused.html:60](../app/frontend/templates/progress/_focused.html#L60), [progress/_history.html:15](../app/frontend/templates/progress/_history.html#L15), [progress/_periods.html:41](../app/frontend/templates/progress/_periods.html#L41), [progress/_programs.html:59](../app/frontend/templates/progress/_programs.html#L59), [progress/_programs.html:105](../app/frontend/templates/progress/_programs.html#L105)
- **Verify** `e2e/test_progress_workout_journey.py::test_progress_chart_and_table_keep_the_return_path`

### week-summary

Summarize this training week

- home/_week.html · current · [home/_week.html:61](../app/frontend/templates/home/_week.html#L61)
- **Inputs** Local days, elapsed time and volume
- **Variants** Full or compact panel
- **States** Empty, active week or missing volume
- **Constraints** Use account-local days and aggregate before rounding.
- **Alternatives** Activity-preview compares several weeks.
- **Example** [home/_dashboard.html:31](../app/frontend/templates/home/_dashboard.html#L31)
- No live example
- **Consumers** [home/_dashboard.html:31](../app/frontend/templates/home/_dashboard.html#L31)
- **Verify** `e2e/test_weekly_goal.py::test_weekly_goal_and_day_links`

### week-table

Inspect contributing Program weeks as rows

- Progress · current · [progress/_programs.html:84](../app/frontend/templates/progress/_programs.html#L84)
- **Inputs** Active weeks and filtered session URLs
- **Variants** Weekly measures
- **States** Selected or available
- **Constraints** Skip weeks with no sessions.
- **Alternatives** Frequency table supports more groupings.
- **Example** [progress/_programs.html:84](../app/frontend/templates/progress/_programs.html#L84)
- No live example
- **Consumers** [progress/_programs.html:84](../app/frontend/templates/progress/_programs.html#L84)
- **Verify** `e2e/test_progress_propagation.py::test_metric_propagation`

### weekly-goal

Save the weekly session target

- components/preferences.html · current · [components/preferences.html:35](../app/frontend/templates/components/preferences.html#L35)
- **Inputs** Current user and validation message
- **Variants** Standalone Settings POST
- **States** Selected, invalid, saving
- **Constraints** Choose one to seven sessions.
- **Alternatives** account-sheet saves all preferences together.
- **Example** [settings.html:23](../app/frontend/templates/settings.html#L23)
- No live example
- **Consumers** [settings.html:23](../app/frontend/templates/settings.html#L23)
- **Verify** `e2e/test_weekly_goal.py::test_account_keyboard_and_saved_values`

### weekly-schedule

Assign Regular Workouts to weekdays beside recovery and progression

- Program planning · current · [components/program_editor.html:1](../app/frontend/templates/components/program_editor.html#L1)
- **Inputs** Weekdays, saved values, errors and equipment options
- **Variants** Flexible or assigned days
- **States** Collapsed, expanded or invalid
- **Constraints** Hide assignment controls without Regular placements.
- **Alternatives** Placement fields set a Supplementary interval.
- **Example** [components/program_editor.html:66](../app/frontend/templates/components/program_editor.html#L66)
- No live example
- **Consumers** [components/program_editor.html:66](../app/frontend/templates/components/program_editor.html#L66)
- **Verify** `e2e/test_program_edit.py::test_program_rotation_and_schedule`

### weight-step

Save weight increment

- _weight_step.html · current · [_weight_step.html:1](../app/frontend/templates/_weight_step.html#L1)
- **Inputs** User, validation feedback
- **Variants** Settings or training options
- **States** Saved, edited, saving, invalid
- **Constraints** Keep the live status for in-session saves.
- **Alternatives** account-sheet saves all preferences together.
- **Example** [_weight_step.html:20](../app/frontend/templates/_weight_step.html#L20)
- No live example
- **Consumers** [_weight_step.html:20](../app/frontend/templates/_weight_step.html#L20)
- **Verify** `tests/test_weight_step.py::test_private_weight_step`

### weight-suggestions

Suggest the most recent earlier weight

- static/active-session.js · current · [static/active-session.js:38](../app/frontend/static/active-session.js#L38)
- **Inputs** Exercise card
- **Variants** Same side or together
- **States** Blank, zero or available
- **Constraints** Use accepted values only. Keep typed drafts intact.
- **Alternatives** Use last copies a previous session instead.
- **Example** [static/active-session.js:468](../app/frontend/static/active-session.js#L468)
- No live example
- **Consumers** [static/active-session.js:167](../app/frontend/static/active-session.js#L167), [static/active-session.js:468](../app/frontend/static/active-session.js#L468)
- **Verify** `e2e/test_focused_training.py::test_first_workout_weight_suggestions`

### withdraw-listing

Withdraw only the reviewed revision

- Community publication and review · current · [components/publication.html:67](../app/frontend/templates/components/publication.html#L67)
- **Inputs** POST destination, revision and Exercise flag
- **Variants** Exercise label or plan action
- **States** Live listing or saving
- **Constraints** Submit a revision with every withdrawal.
- **Alternatives** A simple link cannot authorize a revision.
- **Example** [exercises/_publication.html:21](../app/frontend/templates/exercises/_publication.html#L21)
- No live example
- **Consumers** [components/publication.html:126](../app/frontend/templates/components/publication.html#L126), [exercises/_publication.html:21](../app/frontend/templates/exercises/_publication.html#L21)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### workload

Count sets and time without adding alternative prescriptions together

- Standalone and nested Workout drafts · current · [static/workout-draft.js:75](../app/frontend/static/workout-draft.js#L75)
- **Inputs** Ordered groups
- **Variants** Strength, cardio or mixed
- **States** Equal options or varies by choice
- **Constraints** Count each position once.
- **Alternatives** Workout dose summarizes one choice.
- **Example** [static/workout-draft.js:109](../app/frontend/static/workout-draft.js#L109)
- No live example
- **Consumers** [static/workout-draft.js:109](../app/frontend/static/workout-draft.js#L109)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### workout-action

Align catalog Workout decisions

- base.css · current · [base.css:433](../app/frontend/base.css#L433)
- **Inputs** Heading, description and action
- **Variants** Copy, schedule or add to Program
- **States** Single or stacked decisions
- **Constraints** Keep the selected destination with its action.
- **Alternatives** Routine links serves personal plans.
- **Example** [workouts/_catalog_actions.html:37](../app/frontend/templates/workouts/_catalog_actions.html#L37)
- No live example
- **Consumers** [workouts/_catalog_actions.html:37](../app/frontend/templates/workouts/_catalog_actions.html#L37), [workouts/_catalog_actions.html:75](../app/frontend/templates/workouts/_catalog_actions.html#L75), [workouts/_catalog_actions.html:88](../app/frontend/templates/workouts/_catalog_actions.html#L88), [workouts/_catalog_actions.html:107](../app/frontend/templates/workouts/_catalog_actions.html#L107), [workouts/_catalog_actions.html:120](../app/frontend/templates/workouts/_catalog_actions.html#L120)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### workout-advice

Read Workout source credit and recommended use

- Community publication and review · current · [workouts/_publication_info.html:1](../app/frontend/templates/workouts/_publication_info.html#L1)
- **Inputs** Reviewed snapshot
- **Variants** Usage and frequency
- **States** Present or omitted
- **Constraints** Exclude private placement and dates.
- **Alternatives** Workout cover identifies the current author.
- **Example** [workouts/_preview.html:22](../app/frontend/templates/workouts/_preview.html#L22)
- No live example
- **Consumers** [workouts/_preview.html:22](../app/frontend/templates/workouts/_preview.html#L22), [workouts/_publication.html:57](../app/frontend/templates/workouts/_publication.html#L57), [workouts/_template.html:15](../app/frontend/templates/workouts/_template.html#L15)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### workout-advice-form

Choose public Workout usage and frequency advice

- Community publication and review · current · [workouts/_publication.html:7](../app/frontend/templates/workouts/_publication.html#L7)
- **Inputs** Workout, details and return suffix
- **Variants** New or returning author
- **States** Blank or prefilled
- **Constraints** Advice never includes schedules.
- **Alternatives** Program audience records required frequency.
- **Example** [workouts/publish.html:6](../app/frontend/templates/workouts/publish.html#L6)
- No live example
- **Consumers** [workouts/publish.html:6](../app/frontend/templates/workouts/publish.html#L6)
- **Verify** `e2e/test_workout_publication.py::test_publish_workout_variation_on_phone`

### workout-anatomy

Inspect muscles covered by the Workout

- workouts/_muscles.html · current · [workouts/_muscles.html:1](../app/frontend/templates/workouts/_muscles.html#L1)
- **Inputs** Muscle colors, role names and optional focus heading
- **Variants** All template choices or preferred personal choices
- **States** Absent, collapsed or expanded
- **Constraints** Explain which alternatives contribute.
- **Alternatives** Anatomy owns the illustration.
- **Example** [workouts/_positions.html:53](../app/frontend/templates/workouts/_positions.html#L53)
- No live example
- **Consumers** [workouts/_positions.html:53](../app/frontend/templates/workouts/_positions.html#L53), [workouts/_summary.html:45](../app/frontend/templates/workouts/_summary.html#L45)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### workout-badge

Distinguish a Workout template from publication review

- Library and Discover · current · [workouts/_summary.html:49](../app/frontend/templates/workouts/_summary.html#L49)
- **Inputs** Source label
- **Variants** Template or Community
- **States** Visible on the cover
- **Constraints** Keep the source short.
- **Alternatives** Preview-credit includes a full author.
- **Example** [workouts/_summary.html:11](../app/frontend/templates/workouts/_summary.html#L11)
- No live example
- **Consumers** [workouts/_summary.html:11](../app/frontend/templates/workouts/_summary.html#L11)
- **Verify** `e2e/test_workout_creation.py::test_template_return`

### workout-basics

Describe a Workout and its Program role

- Planning editor · current · [components/forms.html:174](../app/frontend/templates/components/forms.html#L174)
- **Inputs** Form values and show_role flag
- **Variants** Standalone or in a Program
- **States** Empty or populated
- **Constraints** Only show roles for Program placements.
- **Alternatives** program-basics for duration
- **Example** [components/workout_editor.html:147](../app/frontend/templates/components/workout_editor.html#L147)
- [Local gallery](http://127.0.0.1:8023/#workout-basics) · [Scenario](gallery/workout-basics.html) · Standalone, Program
- **Consumers** [components/workout_editor.html:147](../app/frontend/templates/components/workout_editor.html#L147)
- **Verify** `e2e/test_ui_regressions.py::test_shared_form_controls`

### workout-button

Open the picker from an Exercise choice

- Standalone and nested Workout drafts · current · [static/workout-draft.js:43](../app/frontend/static/workout-draft.js#L43)
- **Inputs** Label, symbol, handler and compact flag
- **Variants** Replace or add alternative
- **States** Ready or activated
- **Constraints** Never submit the surrounding form.
- **Alternatives** Draft order moves items without a picker.
- **Example** [static/workout-draft.js:445](../app/frontend/static/workout-draft.js#L445)
- No live example
- **Consumers** [static/workout-draft.js:445](../app/frontend/static/workout-draft.js#L445), [static/workout-draft.js:458](../app/frontend/static/workout-draft.js#L458)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### workout-caption

Update the cover, title and Exercise count as values change

- Standalone and nested Workout drafts · current · [static/workout-draft.js:100](../app/frontend/static/workout-draft.js#L100)
- **Inputs** Form controls and positions
- **Variants** Short or long name
- **States** Empty or populated
- **Constraints** Count positions, including repeated Exercises.
- **Alternatives** Draft hero supplies initial content.
- **Example** [static/workout-draft.js:30](../app/frontend/static/workout-draft.js#L30)
- No live example
- **Consumers** [static/workout-draft.js:30](../app/frontend/static/workout-draft.js#L30), [static/workout-draft.js:473](../app/frontend/static/workout-draft.js#L473)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### workout-clock

Read a duration for the live workload and target summary

- Standalone and nested Workout drafts · current · [static/workout-draft.js:57](../app/frontend/static/workout-draft.js#L57)
- **Inputs** Duration text
- **Variants** Seconds or clock
- **States** Empty, partial or comparable
- **Constraints** Leave invalid input for server validation.
- **Alternatives** Duration label renders a known total.
- **Example** [static/workout-draft.js:80](../app/frontend/static/workout-draft.js#L80)
- No live example
- **Consumers** [static/workout-draft.js:80](../app/frontend/static/workout-draft.js#L80), [static/workout-draft.js:85](../app/frontend/static/workout-draft.js#L85), [static/workout-draft.js:318](../app/frontend/static/workout-draft.js#L318)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### workout-cover

Summarize a Workout template or publication review

- Library and Discover · current · [workouts/_summary.html:1](../app/frontend/templates/workouts/_summary.html#L1)
- **Inputs** Workout and template flag with reviewed snapshot
- **Variants** Library template, catalog template or publication
- **States** Notes or no notes, sets or cardio
- **Constraints** Keep authors and revisions with reviewed data.
- **Alternatives** Preview-banner handles live listings.
- **Example** [workouts/_template.html:13](../app/frontend/templates/workouts/_template.html#L13)
- No live example
- **Consumers** [workouts/_publication.html:55](../app/frontend/templates/workouts/_publication.html#L55), [workouts/_template.html:13](../app/frontend/templates/workouts/_template.html#L13)
- **Verify** `e2e/test_workout_creation.py::test_template_return`

### workout-dialogs

Open Workout actions or reveal a linked option

- static/workout-details.js · current · [static/workout-details.js:1](../app/frontend/static/workout-details.js#L1)
- **Inputs** Dialog triggers, assignment form and URL fragment
- **Variants** Assign, remove, archive or deep link
- **States** Guarded, opened or dismissed
- **Constraints** Use native dialogs and preserve availability guards.
- **Alternatives** Move focus handles return from reorder.
- **Example** [static/workout-details.js:25](../app/frontend/static/workout-details.js#L25)
- No live example
- **Consumers** [static/workout-details.js:25](../app/frontend/static/workout-details.js#L25)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### workout-dose

Summarize one choice with its units and side prescription

- Standalone and nested Workout drafts · current · [static/workout-draft.js:308](../app/frontend/static/workout-draft.js#L308)
- **Inputs** Choice fields and measurement labels
- **Variants** Reps, hold, legacy or cardio
- **States** Empty, partial or complete
- **Constraints** Retain unknown distance units.
- **Alternatives** Workload counts the whole plan.
- **Example** [static/workout-draft.js:156](../app/frontend/static/workout-draft.js#L156)
- No live example
- **Consumers** [static/workout-draft.js:156](../app/frontend/static/workout-draft.js#L156), [static/workout-draft.js:422](../app/frontend/static/workout-draft.js#L422)
- **Verify** `e2e/test_workout_creation.py::test_mixed_draft`

### workout-draft

Initialize the live Workout draft and clear corrected errors

- Standalone and nested Workout drafts · current · [static/workout-draft.js:1](../app/frontend/static/workout-draft.js#L1)
- **Inputs** Workout form and measurement labels
- **Variants** Library or Program
- **States** Blank, restored or rejected
- **Constraints** Clear a choice error only when its input changes or its order becomes obsolete.
- **Alternatives** Program draft manages placements.
- **Example** [static/workout-draft.js:35](../app/frontend/static/workout-draft.js#L35)
- No live example
- **Consumers** [static/workout-draft.js:35](../app/frontend/static/workout-draft.js#L35)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### workout-fields

Arrange Workout metadata and reminder inputs

- base.css · current · [base.css:348](../app/frontend/base.css#L348)
- **Inputs** Labels, fieldsets and full rows
- **Variants** Wrapping columns or stacked with data-reminder
- **States** Conditional or enabled
- **Constraints** Keep disabled reminder rows out of layout.
- **Alternatives** Draft fields edit the full plan.
- **Example** [workouts/_reminder.html:53](../app/frontend/templates/workouts/_reminder.html#L53)
- No live example
- **Consumers** [workouts/_reminder.html:53](../app/frontend/templates/workouts/_reminder.html#L53), [workouts/_reminder.html:122](../app/frontend/templates/workouts/_reminder.html#L122), [workouts/_settings.html:34](../app/frontend/templates/workouts/_settings.html#L34)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### workout-form

Submit one Workout prescription with its draft identity

- Planning editors · current · [components/workout_editor.html:125](../app/frontend/templates/components/workout_editor.html#L125)
- **Inputs** Parent path, form data, draft ID, revision and choices
- **Variants** Library, Program or embedded
- **States** New, restored, saving or rejected
- **Constraints** Include a role only for a placement.
- **Alternatives** Workout basics supplies name, notes and optional role.
- **Example** [components/workout_editor.html:160](../app/frontend/templates/components/workout_editor.html#L160)
- No live example
- **Consumers** [components/workout_editor.html:160](../app/frontend/templates/components/workout_editor.html#L160)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### workout-icon

Clone the named symbol for a dynamic draft action

- Standalone and nested Workout drafts · current · [static/workout-draft.js:37](../app/frontend/static/workout-draft.js#L37)
- **Inputs** Symbol key
- **Variants** Toggle, disclosure or edit
- **States** Ready to insert
- **Constraints** Clone the icon for each instance.
- **Alternatives** Draft symbols supplies the original artwork.
- **Example** [static/workout-draft.js:47](../app/frontend/static/workout-draft.js#L47)
- No live example
- **Consumers** [static/workout-draft.js:47](../app/frontend/static/workout-draft.js#L47), [static/workout-draft.js:298](../app/frontend/static/workout-draft.js#L298), [static/workout-draft.js:411](../app/frontend/static/workout-draft.js#L411), [static/workout-draft.js:413](../app/frontend/static/workout-draft.js#L413)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### workout-label

Identify Workout focus

- Library and Discover · current · [components/catalog_card.html:73](../app/frontend/templates/components/catalog_card.html#L73)
- **Inputs** Listing and Workout
- **Variants** Tendon, Supplementary, primary muscles or cardio
- **States** Known or generic
- **Constraints** Show up to three muscle names then the remaining count.
- **Alternatives** Workout summary describes workload.
- **Example** [components/catalog_card.html:168](../app/frontend/templates/components/catalog_card.html#L168)
- No live example
- **Consumers** [components/catalog_card.html:168](../app/frontend/templates/components/catalog_card.html#L168)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### workout-layout

Place Workout creation before other ways to add a placement

- Planning editors · current · [components/workout_editor.html:154](../app/frontend/templates/components/workout_editor.html#L154)
- **Inputs** Return URL, title and editor context
- **Variants** Standalone or nested
- **States** New, editing or rejected
- **Constraints** Keep the sticky actions outside the copy form.
- **Alternatives** Page frame supplies the site width only.
- **Example** [workouts/new.html:10](../app/frontend/templates/workouts/new.html#L10)
- No live example
- **Consumers** [workouts/new.html:10](../app/frontend/templates/workouts/new.html#L10)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### workout-links

Jump to Program selection or Workout Progress

- Library and Discover · current · [workouts/_preview.html:34](../app/frontend/templates/workouts/_preview.html#L34)
- **Inputs** Eligible Programs, independent ID, existing copies
- **Variants** Destination, creation, progress or copy choice
- **States** Zero, one or multiple copies
- **Constraints** Focus local destinations without adding history.
- **Alternatives** Catalog-actions submits choices.
- **Example** [workouts/_preview.html:18](../app/frontend/templates/workouts/_preview.html#L18)
- No live example
- **Consumers** [workouts/_preview.html:18](../app/frontend/templates/workouts/_preview.html#L18)
- **Verify** `e2e/test_workout_publication.py::test_catalog_workout_actions`

### workout-list

Rebuild positions and restore keyboard focus after a change

- Standalone and nested Workout drafts · current · [static/workout-draft.js:467](../app/frontend/static/workout-draft.js#L467)
- **Inputs** Draft and active group or choice
- **Variants** Position or choice focus
- **States** Empty, populated, removed or restored
- **Constraints** Use occurrence identity even with repeated Exercises.
- **Alternatives** Draft items owns the prompt and toolbar.
- **Example** [static/workout-draft.js:278](../app/frontend/static/workout-draft.js#L278)
- No live example
- **Consumers** [static/workout-draft.js:278](../app/frontend/static/workout-draft.js#L278), [static/workout-draft.js:371](../app/frontend/static/workout-draft.js#L371), [static/workout-draft.js:380](../app/frontend/static/workout-draft.js#L380), [static/workout-draft.js:382](../app/frontend/static/workout-draft.js#L382), [static/workout-draft.js:501](../app/frontend/static/workout-draft.js#L501), [static/workout-draft.js:505](../app/frontend/static/workout-draft.js#L505)
- **Verify** `e2e/test_workout_creation.py::test_mixed_draft`

### workout-management

Archive or remove a Workout

- workouts/_details.html · current · [workouts/_details.html:255](../app/frontend/templates/workouts/_details.html#L255)
- **Inputs** Workout identity, availability, parent and publication
- **Variants** Library archive or placement removal
- **States** Available, guarded or archived
- **Constraints** Retain history and distinguish removal from archival.
- **Alternatives** Confirmation owns the final decision.
- **Example** [workouts/detail.html:36](../app/frontend/templates/workouts/detail.html#L36)
- No live example
- **Consumers** [workouts/detail.html:36](../app/frontend/templates/workouts/detail.html#L36)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### workout-metadata

Edit cover, name, notes and Program role

- workouts/_settings.html · current · [workouts/_settings.html:16](../app/frontend/templates/workouts/_settings.html#L16)
- **Inputs** Workout, collection and Program context
- **Variants** Library text or placement with role
- **States** Current, required name or submitting
- **Constraints** Explain schedule consequences before changing role.
- **Alternatives** Workout basics creates a draft.
- **Example** [workouts/_settings.html:11](../app/frontend/templates/workouts/_settings.html#L11)
- No live example
- **Consumers** [workouts/_settings.html:11](../app/frontend/templates/workouts/_settings.html#L11)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### workout-metrics

Compare the workload of a Workout before choosing it

- Planning · workout_metrics() in components/picker.html · current · [components/picker.html:1](../app/frontend/templates/components/picker.html#L1)
- **Inputs** Position count and optional set count
- **Variants** Placement or template
- **States** Known or ambiguous total
- **Constraints** Count alternatives once. Omit an ambiguous set total.
- **Alternatives** Program results show weeks or frequency.
- **Example** [components/draft_picker.html:44](../app/frontend/templates/components/draft_picker.html#L44)
- No live example
- **Consumers** [components/draft_picker.html:44](../app/frontend/templates/components/draft_picker.html#L44), [components/draft_picker.html:59](../app/frontend/templates/components/draft_picker.html#L59), [components/picker.html:42](../app/frontend/templates/components/picker.html#L42)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### workout-options

Inspect the current Workout and training options

- sessions/_options.html · current · [sessions/_options.html:35](../app/frontend/templates/sessions/_options.html#L35)
- **Inputs** Attempt and Program
- **Variants** Independent or with progression
- **States** Open or dismissed
- **Constraints** Use theme-switch for local appearance.
- **Alternatives** Account menu leaves out attempt actions.
- **Example** [sessions/_options.html:75](../app/frontend/templates/sessions/_options.html#L75)
- No live example
- **Consumers** [sessions/_options.html:75](../app/frontend/templates/sessions/_options.html#L75)
- **Verify** `e2e/test_active_session_js.py::test_training_options_and_resume`

### workout-overview

Read published Workout facts, alternatives and fit

- Library and Discover · current · [workouts/_preview.html:1](../app/frontend/templates/workouts/_preview.html#L1)
- **Inputs** Snapshot, filters, fit and positions
- **Variants** With or without muscle map
- **States** Official, Community, retired
- **Constraints** Use published order.
- **Alternatives** Workout-summary only describes workload.
- **Example** [components/preview_sheet.html:49](../app/frontend/templates/components/preview_sheet.html#L49)
- No live example
- **Consumers** [components/preview_sheet.html:49](../app/frontend/templates/components/preview_sheet.html#L49)
- **Verify** `e2e/test_workout_publication.py::test_workout_preview_alternatives`

### workout-picker

Append Workout copies to a Program draft

- Planning · bindWorkoutPicker() in static/program-draft.js · current · [static/program-draft.js:220](../app/frontend/static/program-draft.js#L220)
- **Inputs** Library IDs or Discover listing IDs, revision, cover, role and workload
- **Variants** Library or Discover
- **States** Filtered or appended in order
- **Constraints** Keep the source in each key.
- **Alternatives** Template-selection replaces the Program.
- **Example** [static/program-draft.js:16](../app/frontend/static/program-draft.js#L16)
- No live example
- **Consumers** [static/program-draft.js:16](../app/frontend/static/program-draft.js#L16)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### workout-points

Link Workout points to prescription history

- Progress · current · [progress/_workout_points.html:2](../app/frontend/templates/progress/_workout_points.html#L2)
- **Inputs** Attempt, value and coordinates
- **Variants** Dot or change diamond
- **States** Missing, unchanged or changed
- **Constraints** Include date and selected value in the accessible name.
- **Alternatives** Exercise markers flag personal records.
- **Example** [progress/_series.html:30](../app/frontend/templates/progress/_series.html#L30)
- No live example
- **Consumers** [progress/_series.html:30](../app/frontend/templates/progress/_series.html#L30)
- **Verify** `e2e/test_progress_workout_journey.py::test_workout_progress_switches_metric_and_links_finished_attempts`

### workout-position

Disclose the ordered alternatives and targets for one position

- Standalone and nested Workout drafts · current · [static/workout-draft.js:400](../app/frontend/static/workout-draft.js#L400)
- **Inputs** Group of choices and ordinal
- **Variants** Single Exercise or alternative group
- **States** Collapsed, expanded or edited
- **Constraints** Keep order actions outside the disclosure.
- **Alternatives** Preview position presents read-only targets.
- **Example** [static/workout-draft.js:476](../app/frontend/static/workout-draft.js#L476)
- No live example
- **Consumers** [static/workout-draft.js:476](../app/frontend/static/workout-draft.js#L476)
- **Verify** `e2e/test_workout_editor.py::test_workout_editor_propagates_shared_designs`

### workout-queue

Inspect the Workout queue and switch reorder mode

- sessions/_navigation.html · current · [sessions/_navigation.html:100](../app/frontend/templates/sessions/_navigation.html#L100)
- **Inputs** Program and generated rows
- **Variants** Sidebar or dialog
- **States** Empty, jumping or rearranging
- **Constraints** Move the same list into the dialog.
- **Alternatives** Order link only launches it.
- **Example** [sessions/active.html:107](../app/frontend/templates/sessions/active.html#L107)
- No live example
- **Consumers** [sessions/active.html:107](../app/frontend/templates/sessions/active.html#L107)
- **Verify** `e2e/test_active_session_js.py::test_move_unfinished_by_keyboard`

### workout-recovery

Restore a Workout or undo template replacement

- Standalone and nested Workout drafts · current · [static/workout-draft.js:488](../app/frontend/static/workout-draft.js#L488)
- **Inputs** Saved choices, nested draft or template revision
- **Variants** Existing, nested or template
- **States** Loaded, replaced or restored
- **Constraints** Preserve the originating draft identity.
- **Alternatives** Template picker previews before replacement.
- **Example** [static/workout-draft.js:32](../app/frontend/static/workout-draft.js#L32)
- No live example
- **Consumers** [static/workout-draft.js:32](../app/frontend/static/workout-draft.js#L32)
- **Verify** `e2e/test_workout_creation.py::test_personal_template_undo`

### workout-save

Validate or save one Workout and recover from rejection

- Standalone and nested Workout drafts · current · [static/workout-draft.js:532](../app/frontend/static/workout-draft.js#L532)
- **Inputs** Form, positions, template origin and cancellation control
- **Variants** Nested validation or direct save
- **States** Pending, rejected, retry or accepted
- **Constraints** Ignore stale choice errors and prevent concurrent submissions.
- **Alternatives** Draft actions owns status and submit controls.
- **Example** [static/workout-draft.js:33](../app/frontend/static/workout-draft.js#L33)
- No live example
- **Consumers** [static/workout-draft.js:33](../app/frontend/static/workout-draft.js#L33)
- **Verify** `e2e/test_workout_editor.py::test_workout_save_retry`

### workout-settings

Expand metadata and reminder options

- workouts/_settings.html · current · [workouts/_settings.html:1](../app/frontend/templates/workouts/_settings.html#L1)
- **Inputs** Available Workout and role
- **Variants** Supplementary includes reminder settings
- **States** Closed, expanded or unavailable
- **Constraints** Keep settings out of archived plans.
- **Alternatives** Settings list owns disclosure styling.
- **Example** [workouts/detail.html:31](../app/frontend/templates/workouts/detail.html#L31)
- No live example
- **Consumers** [workouts/detail.html:31](../app/frontend/templates/workouts/detail.html#L31), [workouts/detail.html:33](../app/frontend/templates/workouts/detail.html#L33)
- **Verify** `e2e/test_workout_details.py::test_workout_propagation`

### workout-snapshot

Check Workout positions and public recommendations

- Community publication and review · current · [workouts/_publication.html:42](../app/frontend/templates/workouts/_publication.html#L42)
- **Inputs** Workout, snapshot and preview
- **Variants** With or without releases
- **States** Review before submission
- **Constraints** Expand reviewed choices without edit links.
- **Alternatives** Workout overview includes public actions.
- **Example** [workouts/publish_preview.html:6](../app/frontend/templates/workouts/publish_preview.html#L6)
- No live example
- **Consumers** [workouts/publish_preview.html:6](../app/frontend/templates/workouts/publish_preview.html#L6)
- **Verify** `e2e/test_workout_publication.py::test_publish_workout_variation_on_phone`

### workout-start

Start independently or create a personal Workout copy

- Library and Discover · current · [workouts/_preview.html:63](../app/frontend/templates/workouts/_preview.html#L63)
- **Inputs** Published positions, listing revision, owner and matches
- **Variants** Start or train independently
- **States** Available, empty, own or retired
- **Constraints** Keep independent starts separate from scheduled matches.
- **Alternatives** Catalog-actions handles scheduling.
- **Example** [components/preview_sheet.html:58](../app/frontend/templates/components/preview_sheet.html#L58)
- No live example
- **Consumers** [components/preview_sheet.html:58](../app/frontend/templates/components/preview_sheet.html#L58)
- **Verify** `e2e/test_workout_publication.py::test_tendon_discovery`

### workout-suggestion

Recommend a Workout or resume the active attempt

- home/_workout_row.html · current · [home/_workout_row.html:7](../app/frontend/templates/home/_workout_row.html#L7)
- **Inputs** Placement, order, active sessions, schedule and rest advice
- **Variants** Lead with targets, scheduled, next or other
- **States** Ready, early, active or eligible for pairing
- **Constraints** Prefer a matching attempt then a single active attempt for recommendations.
- **Alternatives** Workout-start handles direct previews.
- **Example** [home/_training.html:41](../app/frontend/templates/home/_training.html#L41)
- No live example
- **Consumers** [home/_choices.html:43](../app/frontend/templates/home/_choices.html#L43), [home/_choices.html:61](../app/frontend/templates/home/_choices.html#L61), [home/_training.html:41](../app/frontend/templates/home/_training.html#L41), [home/_training.html:53](../app/frontend/templates/home/_training.html#L53)
- **Verify** `e2e/test_training_propagation.py::test_training_propagation`

### workout-summary

Summarize Exercise count and workload

- Library and Discover · current · [components/catalog_card.html:90](../app/frontend/templates/components/catalog_card.html#L90)
- **Inputs** Workout or published positions
- **Variants** Private or public
- **States** Empty or populated
- **Constraints** Count each alternative group once.
- **Alternatives** Workout label describes training focus.
- **Example** [components/catalog_card.html:169](../app/frontend/templates/components/catalog_card.html#L169)
- No live example
- **Consumers** [components/catalog_card.html:169](../app/frontend/templates/components/catalog_card.html#L169), [components/library_cards.html:42](../app/frontend/templates/components/library_cards.html#L42), [components/publication.html:94](../app/frontend/templates/components/publication.html#L94), [workouts/_preview.html:8](../app/frontend/templates/workouts/_preview.html#L8)
- **Verify** `e2e/test_collection_cards.py::test_collection_card_propagation`

### workout-template

Preview a Workout template before applying it

- Planning · workout_template() in workouts/_template.html · current · [workouts/_template.html:1](../app/frontend/templates/workouts/_template.html#L1)
- **Inputs** Workout with choices, notes and positions and revision
- **Variants** Library or Discover
- **States** Fetched preview
- **Constraints** Submit the selected revision with the draft.
- **Alternatives** A public preview offers bookmark actions.
- **Example** [workouts/_template.html:27](../app/frontend/templates/workouts/_template.html#L27)
- No live example
- **Consumers** [workouts/_template.html:27](../app/frontend/templates/workouts/_template.html#L27)
- **Verify** `e2e/test_draft_pickers.py::test_picker_propagation`

### workout-trail

Return from Workout publication to the right collection

- Community publication and review · current · [workouts/_publication.html:1](../app/frontend/templates/workouts/_publication.html#L1)
- **Inputs** Preview flag and Library query
- **Variants** Personal or Published
- **States** Prepare or review
- **Constraints** Keep the Published query.
- **Alternatives** Breadcrumbs render the supplied path.
- **Example** [workouts/publish.html:5](../app/frontend/templates/workouts/publish.html#L5)
- No live example
- **Consumers** [workouts/publish.html:5](../app/frontend/templates/workouts/publish.html#L5), [workouts/publish_preview.html:5](../app/frontend/templates/workouts/publish_preview.html#L5)
- **Verify** `e2e/test_publication_controls.py::test_publication_propagation`

### workout-trend

Compare one Workout over time

- Progress · current · [progress/_workouts.html:46](../app/frontend/templates/progress/_workouts.html#L46)
- **Inputs** Attempts, latest result and selected metric
- **Variants** Selectable measures
- **States** Available or incomplete
- **Constraints** Retain the table action when values are missing.
- **Alternatives** Program trend groups by week.
- **Example** [progress/_workouts.html:46](../app/frontend/templates/progress/_workouts.html#L46)
- No live example
- **Consumers** [progress/_workouts.html:46](../app/frontend/templates/progress/_workouts.html#L46)
- **Verify** `e2e/test_progress_workout_journey.py::test_workout_progress_switches_metric_and_links_finished_attempts`

### workouts-response

Compose the Workouts results fragment

- Progress · current · [progress/_workouts.html:5](../app/frontend/templates/progress/_workouts.html#L5)
- **Inputs** Server-selected filters and Workout and qualifying attempts
- **Variants** Direct address or HTMX replacement
- **States** Empty or populated
- **Constraints** Keep a single progress-view target and use progress-filters when choices exist.
- **Alternatives** Progress header stays outside replacement content.
- **Example** [progress/workouts.html:6](../app/frontend/templates/progress/workouts.html#L6)
- No live example
- **Consumers** [progress/workouts.html:6](../app/frontend/templates/progress/workouts.html#L6)
- **Verify** `e2e/test_progress_propagation.py::test_progress_propagation`

## Choosing between related components

- **Picker** Draft and template search, Progress selection, and the inline Workout Exercise finder each render alternatives. Use picker-result for draft rows and use exercise-match for immediate selection. Progress selection applies an immediate history filter through progress-picker.
- **Confirmation** Use confirmation for Finished Session deletion and Run decisions. Active Session discard uses training-decision with live counts and a return to training.
- **Navigation** Library, Discover and Progress use collection-tabs. Keep segmented Library views distinct.

## Production inventory

669 registrations · 1679 owned ranges.

178 templates · 14 stylesheets · 21 scripts. Inline script and SVG stay in template ranges. Tailwind builds static/styles.css from input_styles.css and frontend utilities. Vendor HTMX and Sortable are covered at their Progress and Exercise order integrations. Fonts, covers, gym and recovery photos, favicon and anatomy assets belong to their consuming rules or templates.

## Source ledger


### `base.css`

Referenced by [input_styles.css:2](../app/frontend/input_styles.css#L2)

- [1-4](../app/frontend/base.css#L1-L4) [keyboard-focus](#keyboard-focus)
- [5-86](../app/frontend/base.css#L5-L86) [theme](#theme)
- [87-88](../app/frontend/base.css#L87-L88) [keyboard-focus](#keyboard-focus)
- [89-102](../app/frontend/base.css#L89-L102) [typography](#typography)
- [103-113](../app/frontend/base.css#L103-L113) [theme](#theme)
- [114-123](../app/frontend/base.css#L114-L123) [typography](#typography)
- [124-141](../app/frontend/base.css#L124-L141) [input-field](#input-field)
- [142-144](../app/frontend/base.css#L142-L144) [feedback](#feedback)
- [145-148](../app/frontend/base.css#L145-L148) [secondary-action](#secondary-action)
- [149-162](../app/frontend/base.css#L149-L162) [primary-action](#primary-action)
- [163-174](../app/frontend/base.css#L163-L174) [motion](#motion)
- [175-207](../app/frontend/base.css#L175-L207) [secondary-action](#secondary-action)
- [208-209](../app/frontend/base.css#L208-L209) [page-frame](#page-frame)
- [210-223](../app/frontend/base.css#L210-L223) [breadcrumbs](#breadcrumbs)
- [224-252](../app/frontend/base.css#L224-L252) [anatomy](#anatomy)
- [253-265](../app/frontend/base.css#L253-L265) [routine-position](#routine-position)
- [266-275](../app/frontend/base.css#L266-L275) [exercise-search](#exercise-search)
- [276-281](../app/frontend/base.css#L276-L281) [comparison-tag](#comparison-tag)
- [282-282](../app/frontend/base.css#L282-L282) [field-label](#field-label)
- [283-285](../app/frontend/base.css#L283-L285) [progress-table](#progress-table)
- [286-287](../app/frontend/base.css#L286-L287) [progress-link](#progress-link)
- [288-288](../app/frontend/base.css#L288-L288) [plot-guides](#plot-guides)
- [289-295](../app/frontend/base.css#L289-L295) [collection-tabs](#collection-tabs)
- [296-297](../app/frontend/base.css#L296-L297) [hold-metrics](#hold-metrics)
- [298-322](../app/frontend/base.css#L298-L322) [settings-list](#settings-list)
- [323-328](../app/frontend/base.css#L323-L328) [workout-badge](#workout-badge)
- [329-347](../app/frontend/base.css#L329-L347) [settings-list](#settings-list)
- [348-353](../app/frontend/base.css#L348-L353) [workout-fields](#workout-fields)
- [354-357](../app/frontend/base.css#L354-L357) [input-field](#input-field)
- [358-362](../app/frontend/base.css#L358-L362) [workout-fields](#workout-fields)
- [363-376](../app/frontend/base.css#L363-L376) [reminder-weekdays](#reminder-weekdays)
- [377-377](../app/frontend/base.css#L377-L377) [attempt-plot](#attempt-plot)
- [378-379](../app/frontend/base.css#L378-L379) [period-bar](#period-bar)
- [380-381](../app/frontend/base.css#L380-L381) [input-field](#input-field)
- [382-385](../app/frontend/base.css#L382-L385) [field-label](#field-label)
- [386-387](../app/frontend/base.css#L386-L387) [input-field](#input-field)
- [388-388](../app/frontend/base.css#L388-L388) [progress-link](#progress-link)
- [389-391](../app/frontend/base.css#L389-L391) [typography](#typography)
- [392-401](../app/frontend/base.css#L392-L401) [primary-action](#primary-action)
- [402-404](../app/frontend/base.css#L402-L404) [surfaces](#surfaces)
- [405-405](../app/frontend/base.css#L405-L405) [page-frame](#page-frame)
- [406-412](../app/frontend/base.css#L406-L412) [publication-panel](#publication-panel)
- [413-413](../app/frontend/base.css#L413-L413) [publication-field](#publication-field)
- [414-420](../app/frontend/base.css#L414-L420) [revision-changes](#revision-changes)
- [421-428](../app/frontend/base.css#L421-L428) [publication-action-row](#publication-action-row)
- [429-432](../app/frontend/base.css#L429-L432) [publication-review](#publication-review)
- [433-437](../app/frontend/base.css#L433-L437) [workout-action](#workout-action)
- [438-444](../app/frontend/base.css#L438-L444) [followed-programs](#followed-programs)
- [445-445](../app/frontend/base.css#L445-L445) [run-status](#run-status)
- [446-454](../app/frontend/base.css#L446-L454) [program-header](#program-header)
- [455-471](../app/frontend/base.css#L455-L471) [run-status](#run-status)
- [472-472](../app/frontend/base.css#L472-L472) [program-header](#program-header)
- [473-473](../app/frontend/base.css#L473-L473) [surfaces](#surfaces)
- [474-481](../app/frontend/base.css#L474-L481) [benefits](#benefits)
- [482-483](../app/frontend/base.css#L482-L483) [benefit](#benefit)
- [484-489](../app/frontend/base.css#L484-L489) [primary-action](#primary-action)
- [490-506](../app/frontend/base.css#L490-L506) [typography](#typography)
- [507-561](../app/frontend/base.css#L507-L561) [landing-hero](#landing-hero)
- [562-569](../app/frontend/base.css#L562-L569) [primary-action](#primary-action)
- [570-570](../app/frontend/base.css#L570-L570) [secondary-action](#secondary-action)
- [571-572](../app/frontend/base.css#L571-L572) [error-notice](#error-notice)
- [573-578](../app/frontend/base.css#L573-L578) [page-frame](#page-frame)
- [579-613](../app/frontend/base.css#L579-L613) [site-header](#site-header)
- [614-672](../app/frontend/base.css#L614-L672) [main-navigation](#main-navigation)
- [673-741](../app/frontend/base.css#L673-L741) [account-menu](#account-menu)
- [742-757](../app/frontend/base.css#L742-L757) [menu-panel](#menu-panel)
- [758-781](../app/frontend/base.css#L758-L781) [account-links](#account-links)
- [782-786](../app/frontend/base.css#L782-L786) [menu-panel](#menu-panel)
- [787-806](../app/frontend/base.css#L787-L806) [checkbox](#checkbox)
- [807-818](../app/frontend/base.css#L807-L818) [theme-switch](#theme-switch)
- [819-830](../app/frontend/base.css#L819-L830) [account-menu](#account-menu)
- [831-837](../app/frontend/base.css#L831-L837) [surfaces](#surfaces)
- [838-844](../app/frontend/base.css#L838-L844) [typography](#typography)
- [845-847](../app/frontend/base.css#L845-L847) [surfaces](#surfaces)
- [848-855](../app/frontend/base.css#L848-L855) [motion](#motion)
- [856-898](../app/frontend/base.css#L856-L898) [account-links](#account-links)
- [899-903](../app/frontend/base.css#L899-L903) [account-sheet](#account-sheet)
- [904-911](../app/frontend/base.css#L904-L911) [input-field](#input-field)
- [912-924](../app/frontend/base.css#L912-L924) [preference-toast](#preference-toast)
- [925-926](../app/frontend/base.css#L925-L926) [icon](#icon)
- [927-928](../app/frontend/base.css#L927-L928) [surfaces](#surfaces)
- [929-930](../app/frontend/base.css#L929-L930) [primary-action](#primary-action)
- [931-935](../app/frontend/base.css#L931-L935) [workout-basics](#workout-basics)
- [936-939](../app/frontend/base.css#L936-L939) [typography](#typography)
- [940-943](../app/frontend/base.css#L940-L943) [secondary-action](#secondary-action)
- [944-946](../app/frontend/base.css#L944-L946) [typography](#typography)
- [947-947](../app/frontend/base.css#L947-L947) [surfaces](#surfaces)
- [948-948](../app/frontend/base.css#L948-L948) [publication-panel](#publication-panel)
- [949-949](../app/frontend/base.css#L949-L949) [secondary-action](#secondary-action)
- [950-988](../app/frontend/base.css#L950-L988) [input-field](#input-field)
- [989-1000](../app/frontend/base.css#L989-L1000) [checkbox](#checkbox)
- [1001-1009](../app/frontend/base.css#L1001-L1009) [surfaces](#surfaces)
- [1010-1011](../app/frontend/base.css#L1010-L1011) [primary-action](#primary-action)
- [1012-1013](../app/frontend/base.css#L1012-L1013) [secondary-action](#secondary-action)
- [1014-1022](../app/frontend/base.css#L1014-L1022) [input-field](#input-field)
- [1023-1025](../app/frontend/base.css#L1023-L1025) [surfaces](#surfaces)
- [1026-1030](../app/frontend/base.css#L1026-L1030) [typography](#typography)
- [1031-1037](../app/frontend/base.css#L1031-L1037) [secondary-action](#secondary-action)
- [1038-1063](../app/frontend/base.css#L1038-L1063) [primary-action](#primary-action)
- [1064-1074](../app/frontend/base.css#L1064-L1074) [typography](#typography)
- [1075-1085](../app/frontend/base.css#L1075-L1085) [secondary-action](#secondary-action)
- [1086-1103](../app/frontend/base.css#L1086-L1103) [input-field](#input-field)
- [1104-1119](../app/frontend/base.css#L1104-L1119) [primary-action](#primary-action)
- [1120-1131](../app/frontend/base.css#L1120-L1131) [secondary-action](#secondary-action)
- [1132-1147](../app/frontend/base.css#L1132-L1147) [primary-action](#primary-action)
- [1148-1148](../app/frontend/base.css#L1148-L1148) [checkbox](#checkbox)
- [1149-1151](../app/frontend/base.css#L1149-L1151) [reminder-weekdays](#reminder-weekdays)
- [1152-1153](../app/frontend/base.css#L1152-L1153) [workout-fields](#workout-fields)
- [1154-1160](../app/frontend/base.css#L1154-L1160) [surfaces](#surfaces)
- [1161-1164](../app/frontend/base.css#L1161-L1164) [typography](#typography)
- [1165-1172](../app/frontend/base.css#L1165-L1172) [surfaces](#surfaces)
- [1173-1179](../app/frontend/base.css#L1173-L1179) [secondary-action](#secondary-action)
- [1180-1180](../app/frontend/base.css#L1180-L1180) [primary-action](#primary-action)
- [1181-1185](../app/frontend/base.css#L1181-L1185) [typography](#typography)
- [1186-1187](../app/frontend/base.css#L1186-L1187) [progress-link](#progress-link)
- [1188-1188](../app/frontend/base.css#L1188-L1188) [progress-link](#progress-link)
- [1189-1197](../app/frontend/base.css#L1189-L1197) [surfaces](#surfaces)
- [1198-1199](../app/frontend/base.css#L1198-L1199) [primary-action](#primary-action)
- [1200-1200](../app/frontend/base.css#L1200-L1200) [surfaces](#surfaces)
- [1201-1201](../app/frontend/base.css#L1201-L1201) [progress-link](#progress-link)
- [1202-1207](../app/frontend/base.css#L1202-L1207) [secondary-action](#secondary-action)
- [1208-1208](../app/frontend/base.css#L1208-L1208) [typography](#typography)
- [1209-1213](../app/frontend/base.css#L1209-L1213) [secondary-action](#secondary-action)
- [1214-1218](../app/frontend/base.css#L1214-L1218) [surfaces](#surfaces)
- [1219-1222](../app/frontend/base.css#L1219-L1222) [theme-switch](#theme-switch)
- [1223-1236](../app/frontend/base.css#L1223-L1236) [input-field](#input-field)
- [1237-1249](../app/frontend/base.css#L1237-L1249) [primary-action](#primary-action)
- [1250-1255](../app/frontend/base.css#L1250-L1255) [input-field](#input-field)
- [1256-1256](../app/frontend/base.css#L1256-L1256) [primary-action](#primary-action)
- [1257-1258](../app/frontend/base.css#L1257-L1258) [secondary-action](#secondary-action)
- [1259-1266](../app/frontend/base.css#L1259-L1266) [surfaces](#surfaces)

### `catalog.css`

Referenced by [input_styles.css:10](../app/frontend/input_styles.css#L10)

- [1-11](../app/frontend/catalog.css#L1-L11) [preview-sheet](#preview-sheet)
- [12-23](../app/frontend/catalog.css#L12-L23) [preview-sheet](#preview-sheet)
- [24-25](../app/frontend/catalog.css#L24-L25) [preview-sheet](#preview-sheet)
- [26-29](../app/frontend/catalog.css#L26-L29) [library-empty](#library-empty)
- [30-67](../app/frontend/catalog.css#L30-L67) [collection-heading](#collection-heading)
- [68-87](../app/frontend/catalog.css#L68-L87) [collection-tabs](#collection-tabs)
- [88-119](../app/frontend/catalog.css#L88-L119) [collection-tabs](#collection-tabs)
- [120-145](../app/frontend/catalog.css#L120-L145) [catalog-filters](#catalog-filters)
- [146-176](../app/frontend/catalog.css#L146-L176) [collection-search](#collection-search)
- [177-189](../app/frontend/catalog.css#L177-L189) [catalog-filters](#catalog-filters)
- [190-210](../app/frontend/catalog.css#L190-L210) [result-count](#result-count)
- [211-214](../app/frontend/catalog.css#L211-L214) [library-search](#library-search)
- [215-218](../app/frontend/catalog.css#L215-L218) [catalog-filters](#catalog-filters)
- [219-225](../app/frontend/catalog.css#L219-L225) [catalog-grid](#catalog-grid)
- [226-262](../app/frontend/catalog.css#L226-L262) [collection-tile](#collection-tile)
- [263-287](../app/frontend/catalog.css#L263-L287) [exercise-art](#exercise-art)
- [288-304](../app/frontend/catalog.css#L288-L304) [collection-tile](#collection-tile)
- [305-322](../app/frontend/catalog.css#L305-L322) [preview-credit](#preview-credit)
- [323-334](../app/frontend/catalog.css#L323-L334) [collection-tile](#collection-tile)
- [335-352](../app/frontend/catalog.css#L335-L352) [bookmark-button](#bookmark-button)
- [353-355](../app/frontend/catalog.css#L353-L355) [library-actions](#library-actions)
- [356-357](../app/frontend/catalog.css#L356-L357) [library-actions](#library-actions)
- [358-360](../app/frontend/catalog.css#L358-L360) [library-empty](#library-empty)
- [361-371](../app/frontend/catalog.css#L361-L371) [library-empty](#library-empty)
- [372-372](../app/frontend/catalog.css#L372-L372) [collection-paging](#collection-paging)
- [373-376](../app/frontend/catalog.css#L373-L376) [catalog-grid](#catalog-grid)
- [377-381](../app/frontend/catalog.css#L377-L381) [collection-heading](#collection-heading)
- [382-385](../app/frontend/catalog.css#L382-L385) [collection-tabs](#collection-tabs)
- [386-387](../app/frontend/catalog.css#L386-L387) [collection-search](#collection-search)
- [388-392](../app/frontend/catalog.css#L388-L392) [catalog-filters](#catalog-filters)
- [393-393](../app/frontend/catalog.css#L393-L393) [result-count](#result-count)
- [394-394](../app/frontend/catalog.css#L394-L394) [catalog-grid](#catalog-grid)
- [395-400](../app/frontend/catalog.css#L395-L400) [collection-tile](#collection-tile)
- [401-403](../app/frontend/catalog.css#L401-L403) [collection-heading](#collection-heading)
- [404-404](../app/frontend/catalog.css#L404-L404) [collection-heading](#collection-heading)
- [405-408](../app/frontend/catalog.css#L405-L408) [collection-tabs](#collection-tabs)
- [409-409](../app/frontend/catalog.css#L409-L409) [catalog-grid](#catalog-grid)
- [410-413](../app/frontend/catalog.css#L410-L413) [collection-tile](#collection-tile)
- [414-414](../app/frontend/catalog.css#L414-L414) [collection-heading](#collection-heading)
- [415-415](../app/frontend/catalog.css#L415-L415) [collection-tabs](#collection-tabs)
- [416-416](../app/frontend/catalog.css#L416-L416) [collection-heading](#collection-heading)
- [417-417](../app/frontend/catalog.css#L417-L417) [collection-tabs](#collection-tabs)
- [418-420](../app/frontend/catalog.css#L418-L420) [catalog-filters](#catalog-filters)
- [421-451](../app/frontend/catalog.css#L421-L451) [collection-tile](#collection-tile)
- [452-487](../app/frontend/catalog.css#L452-L487) [preview-sheet](#preview-sheet)
- [488-488](../app/frontend/catalog.css#L488-L488) [preview-banner](#preview-banner)
- [489-507](../app/frontend/catalog.css#L489-L507) [preview-sheet](#preview-sheet)
- [508-517](../app/frontend/catalog.css#L508-L517) [catalog-filters](#catalog-filters)
- [518-547](../app/frontend/catalog.css#L518-L547) [preview-sheet](#preview-sheet)
- [548-550](../app/frontend/catalog.css#L548-L550) [workout-start](#workout-start)
- [551-557](../app/frontend/catalog.css#L551-L557) [preview-sheet](#preview-sheet)
- [558-614](../app/frontend/catalog.css#L558-L614) [catalog-filters](#catalog-filters)
- [615-632](../app/frontend/catalog.css#L615-L632) [preview-banner](#preview-banner)
- [633-634](../app/frontend/catalog.css#L633-L634) [preview-credit](#preview-credit)
- [635-640](../app/frontend/catalog.css#L635-L640) [preview-sheet](#preview-sheet)
- [641-642](../app/frontend/catalog.css#L641-L642) [program-summary](#program-summary)
- [643-644](../app/frontend/catalog.css#L643-L644) [workout-overview](#workout-overview)
- [645-653](../app/frontend/catalog.css#L645-L653) [preview-credit](#preview-credit)
- [654-654](../app/frontend/catalog.css#L654-L654) [preview-banner](#preview-banner)
- [655-655](../app/frontend/catalog.css#L655-L655) [workout-overview](#workout-overview)
- [656-658](../app/frontend/catalog.css#L656-L658) [workout-links](#workout-links)
- [659-660](../app/frontend/catalog.css#L659-L660) [program-overview](#program-overview)
- [661-678](../app/frontend/catalog.css#L661-L678) [preview-sequence](#preview-sequence)
- [679-723](../app/frontend/catalog.css#L679-L723) [preview-muscles](#preview-muscles)
- [724-753](../app/frontend/catalog.css#L724-L753) [preview-position](#preview-position)
- [754-755](../app/frontend/catalog.css#L754-L755) [workout-overview](#workout-overview)
- [756-758](../app/frontend/catalog.css#L756-L758) [preview-banner](#preview-banner)
- [759-761](../app/frontend/catalog.css#L759-L761) [preview-sheet](#preview-sheet)
- [762-762](../app/frontend/catalog.css#L762-L762) [catalog-filters](#catalog-filters)
- [763-763](../app/frontend/catalog.css#L763-L763) [workout-links](#workout-links)
- [764-765](../app/frontend/catalog.css#L764-L765) [preview-sheet](#preview-sheet)
- [766-767](../app/frontend/catalog.css#L766-L767) [workout-start](#workout-start)
- [768-768](../app/frontend/catalog.css#L768-L768) [workout-overview](#workout-overview)
- [769-769](../app/frontend/catalog.css#L769-L769) [preview-banner](#preview-banner)
- [770-770](../app/frontend/catalog.css#L770-L770) [workout-links](#workout-links)
- [771-778](../app/frontend/catalog.css#L771-L778) [preview-muscles](#preview-muscles)
- [779-781](../app/frontend/catalog.css#L779-L781) [preview-position](#preview-position)
- [782-792](../app/frontend/catalog.css#L782-L792) [preview-sheet](#preview-sheet)
- [793-794](../app/frontend/catalog.css#L793-L794) [preview-position](#preview-position)
- [795-800](../app/frontend/catalog.css#L795-L800) [preview-sheet](#preview-sheet)
- [801-802](../app/frontend/catalog.css#L801-L802) [catalog-filters](#catalog-filters)
- [803-814](../app/frontend/catalog.css#L803-L814) [exercise-art](#exercise-art)

### `create.css`

Referenced by [input_styles.css:11](../app/frontend/input_styles.css#L11)

- [1-27](../app/frontend/create.css#L1-L27) [sheet-heading](#sheet-heading)
- [28-62](../app/frontend/create.css#L28-L62) [sheet-heading](#sheet-heading)
- [63-81](../app/frontend/create.css#L63-L81) [sheet-heading](#sheet-heading)
- [82-85](../app/frontend/create.css#L82-L85) [input-dialog](#input-dialog)
- [86-92](../app/frontend/create.css#L86-L92) [sheet-heading](#sheet-heading)

### `dashboard.css`

Referenced by [input_styles.css:3](../app/frontend/input_styles.css#L3)

- [1-8](../app/frontend/dashboard.css#L1-L8) [dashboard-columns](#dashboard-columns)
- [9-9](../app/frontend/dashboard.css#L9-L9) [dashboard-heading](#dashboard-heading)
- [10-10](../app/frontend/dashboard.css#L10-L10) [dashboard-heading](#dashboard-heading)
- [11-15](../app/frontend/dashboard.css#L11-L15) [training-counts](#training-counts)
- [16-16](../app/frontend/dashboard.css#L16-L16) [discover-shortcuts](#discover-shortcuts)
- [17-23](../app/frontend/dashboard.css#L17-L23) [dashboard-columns](#dashboard-columns)
- [24-30](../app/frontend/dashboard.css#L24-L30) [activity-bars](#activity-bars)
- [31-34](../app/frontend/dashboard.css#L31-L34) [goal-ring](#goal-ring)
- [35-47](../app/frontend/dashboard.css#L35-L47) [goal-ring](#goal-ring)
- [48-68](../app/frontend/dashboard.css#L48-L68) [week-picker](#week-picker)
- [69-80](../app/frontend/dashboard.css#L69-L80) [week-summary](#week-summary)
- [81-87](../app/frontend/dashboard.css#L81-L87) [active-training](#active-training)
- [88-89](../app/frontend/dashboard.css#L88-L89) [active-training](#active-training)
- [90-101](../app/frontend/dashboard.css#L90-L101) [training-card](#training-card)
- [102-110](../app/frontend/dashboard.css#L102-L110) [training-card](#training-card)
- [111-124](../app/frontend/dashboard.css#L111-L124) [program-header](#program-header)
- [125-125](../app/frontend/dashboard.css#L125-L125) [workout-suggestion](#workout-suggestion)
- [126-126](../app/frontend/dashboard.css#L126-L126) [followed-programs](#followed-programs)
- [127-131](../app/frontend/dashboard.css#L127-L131) [dashboard-columns](#dashboard-columns)
- [132-132](../app/frontend/dashboard.css#L132-L132) [week-summary](#week-summary)
- [133-136](../app/frontend/dashboard.css#L133-L136) [dashboard-columns](#dashboard-columns)
- [137-137](../app/frontend/dashboard.css#L137-L137) [discover-shortcuts](#discover-shortcuts)
- [138-147](../app/frontend/dashboard.css#L138-L147) [training-counts](#training-counts)
- [148-149](../app/frontend/dashboard.css#L148-L149) [active-training](#active-training)
- [150-157](../app/frontend/dashboard.css#L150-L157) [workout-suggestion](#workout-suggestion)
- [158-168](../app/frontend/dashboard.css#L158-L168) [training-preview](#training-preview)
- [169-186](../app/frontend/dashboard.css#L169-L186) [active-training](#active-training)
- [187-188](../app/frontend/dashboard.css#L187-L188) [workout-suggestion](#workout-suggestion)
- [189-189](../app/frontend/dashboard.css#L189-L189) [training-counts](#training-counts)
- [190-192](../app/frontend/dashboard.css#L190-L192) [program-header](#program-header)
- [193-194](../app/frontend/dashboard.css#L193-L194) [workout-suggestion](#workout-suggestion)
- [195-197](../app/frontend/dashboard.css#L195-L197) [followed-programs](#followed-programs)
- [198-201](../app/frontend/dashboard.css#L198-L201) [dashboard-columns](#dashboard-columns)
- [202-202](../app/frontend/dashboard.css#L202-L202) [training-week](#training-week)
- [203-205](../app/frontend/dashboard.css#L203-L205) [training-week](#training-week)
- [206-225](../app/frontend/dashboard.css#L206-L225) [reminder-row](#reminder-row)
- [226-232](../app/frontend/dashboard.css#L226-L232) [visit-handoff](#visit-handoff)
- [233-236](../app/frontend/dashboard.css#L233-L236) [reminder-row](#reminder-row)
- [237-237](../app/frontend/dashboard.css#L237-L237) [workout-suggestion](#workout-suggestion)
- [238-239](../app/frontend/dashboard.css#L238-L239) [training-links](#training-links)
- [240-246](../app/frontend/dashboard.css#L240-L246) [active-training](#active-training)
- [247-249](../app/frontend/dashboard.css#L247-L249) [active-training](#active-training)
- [250-255](../app/frontend/dashboard.css#L250-L255) [program-header](#program-header)
- [256-256](../app/frontend/dashboard.css#L256-L256) [program-header](#program-header)
- [257-258](../app/frontend/dashboard.css#L257-L258) [training-links](#training-links)
- [259-260](../app/frontend/dashboard.css#L259-L260) [workout-suggestion](#workout-suggestion)
- [261-263](../app/frontend/dashboard.css#L261-L263) [training-week](#training-week)
- [264-264](../app/frontend/dashboard.css#L264-L264) [training-links](#training-links)
- [265-265](../app/frontend/dashboard.css#L265-L265) [dashboard-columns](#dashboard-columns)
- [266-270](../app/frontend/dashboard.css#L266-L270) [discover-shortcuts](#discover-shortcuts)
- [271-271](../app/frontend/dashboard.css#L271-L271) [activity-bars](#activity-bars)
- [272-275](../app/frontend/dashboard.css#L272-L275) [activity-preview](#activity-preview)
- [276-276](../app/frontend/dashboard.css#L276-L276) [week-summary](#week-summary)
- [277-280](../app/frontend/dashboard.css#L277-L280) [dashboard-columns](#dashboard-columns)
- [281-281](../app/frontend/dashboard.css#L281-L281) [training-preview](#training-preview)
- [282-284](../app/frontend/dashboard.css#L282-L284) [dashboard-columns](#dashboard-columns)
- [285-286](../app/frontend/dashboard.css#L285-L286) [reminder-list](#reminder-list)
- [287-293](../app/frontend/dashboard.css#L287-L293) [program-header](#program-header)
- [294-302](../app/frontend/dashboard.css#L294-L302) [activity-bars](#activity-bars)
- [303-305](../app/frontend/dashboard.css#L303-L305) [training-card](#training-card)
- [306-317](../app/frontend/dashboard.css#L306-L317) [program-options](#program-options)
- [318-322](../app/frontend/dashboard.css#L318-L322) [other-training](#other-training)
- [323-324](../app/frontend/dashboard.css#L323-L324) [training-card](#training-card)
- [325-325](../app/frontend/dashboard.css#L325-L325) [training-links](#training-links)
- [326-326](../app/frontend/dashboard.css#L326-L326) [training-action](#training-action)
- [327-327](../app/frontend/dashboard.css#L327-L327) [program-header](#program-header)
- [328-331](../app/frontend/dashboard.css#L328-L331) [training-week](#training-week)
- [332-332](../app/frontend/dashboard.css#L332-L332) [active-training](#active-training)
- [333-333](../app/frontend/dashboard.css#L333-L333) [training-preview](#training-preview)
- [334-335](../app/frontend/dashboard.css#L334-L335) [workout-suggestion](#workout-suggestion)
- [336-341](../app/frontend/dashboard.css#L336-L341) [training-preview](#training-preview)
- [342-344](../app/frontend/dashboard.css#L342-L344) [workout-suggestion](#workout-suggestion)
- [345-346](../app/frontend/dashboard.css#L345-L346) [training-preview](#training-preview)
- [347-347](../app/frontend/dashboard.css#L347-L347) [active-training](#active-training)
- [348-351](../app/frontend/dashboard.css#L348-L351) [rest-advice](#rest-advice)
- [352-354](../app/frontend/dashboard.css#L352-L354) [program-header](#program-header)
- [355-361](../app/frontend/dashboard.css#L355-L361) [program-header](#program-header)
- [362-363](../app/frontend/dashboard.css#L362-L363) [reminder-list](#reminder-list)
- [364-368](../app/frontend/dashboard.css#L364-L368) [program-header](#program-header)
- [369-374](../app/frontend/dashboard.css#L369-L374) [followed-programs](#followed-programs)
- [375-376](../app/frontend/dashboard.css#L375-L376) [training-links](#training-links)
- [377-377](../app/frontend/dashboard.css#L377-L377) [training-action](#training-action)
- [378-380](../app/frontend/dashboard.css#L378-L380) [rest-advice](#rest-advice)
- [381-392](../app/frontend/dashboard.css#L381-L392) [reminder-toggle](#reminder-toggle)
- [393-393](../app/frontend/dashboard.css#L393-L393) [training-title](#training-title)
- [394-398](../app/frontend/dashboard.css#L394-L398) [reminder-row](#reminder-row)

### `editors.css`

Referenced by [input_styles.css:6](../app/frontend/input_styles.css#L6)

- [1-20](../app/frontend/editors.css#L1-L20) [exercise-builder](#exercise-builder)
- [21-35](../app/frontend/editors.css#L21-L35) [exercise-header](#exercise-header)
- [36-75](../app/frontend/editors.css#L36-L75) [exercise-identity](#exercise-identity)
- [76-88](../app/frontend/editors.css#L76-L88) [choice-group](#choice-group)
- [89-99](../app/frontend/editors.css#L89-L99) [exercise-classification](#exercise-classification)
- [100-112](../app/frontend/editors.css#L100-L112) [equipment-disclosure](#equipment-disclosure)
- [113-116](../app/frontend/editors.css#L113-L116) [private-editor](#private-editor)
- [117-127](../app/frontend/editors.css#L117-L127) [exercise-role-guide](#exercise-role-guide)
- [128-176](../app/frontend/editors.css#L128-L176) [muscle-assignment](#muscle-assignment)
- [177-192](../app/frontend/editors.css#L177-L192) [draft-picker](#draft-picker)
- [193-209](../app/frontend/editors.css#L193-L209) [picker-result](#picker-result)
- [210-217](../app/frontend/editors.css#L210-L217) [draft-picker](#draft-picker)
- [218-221](../app/frontend/editors.css#L218-L221) [picker-result](#picker-result)
- [222-222](../app/frontend/editors.css#L222-L222) [workout-layout](#workout-layout)
- [223-223](../app/frontend/editors.css#L223-L223) [draft-heading](#draft-heading)
- [224-224](../app/frontend/editors.css#L224-L224) [workout-layout](#workout-layout)
- [225-225](../app/frontend/editors.css#L225-L225) [workout-layout](#workout-layout)
- [226-228](../app/frontend/editors.css#L226-L228) [draft-hero](#draft-hero)
- [229-230](../app/frontend/editors.css#L229-L230) [workout-layout](#workout-layout)
- [231-237](../app/frontend/editors.css#L231-L237) [draft-hero](#draft-hero)
- [238-243](../app/frontend/editors.css#L238-L243) [draft-covers](#draft-covers)
- [244-245](../app/frontend/editors.css#L244-L245) [workout-layout](#workout-layout)
- [246-256](../app/frontend/editors.css#L246-L256) [draft-empty](#draft-empty)
- [257-257](../app/frontend/editors.css#L257-L257) [draft-row](#draft-row)
- [258-259](../app/frontend/editors.css#L258-L259) [draft-tools](#draft-tools)
- [260-261](../app/frontend/editors.css#L260-L261) [draft-row](#draft-row)
- [262-285](../app/frontend/editors.css#L262-L285) [draft-actions](#draft-actions)
- [286-287](../app/frontend/editors.css#L286-L287) [draft-tools](#draft-tools)
- [288-290](../app/frontend/editors.css#L288-L290) [workout-layout](#workout-layout)
- [291-292](../app/frontend/editors.css#L291-L292) [draft-hero](#draft-hero)
- [293-293](../app/frontend/editors.css#L293-L293) [draft-covers](#draft-covers)
- [294-295](../app/frontend/editors.css#L294-L295) [workout-layout](#workout-layout)
- [296-297](../app/frontend/editors.css#L296-L297) [draft-heading](#draft-heading)
- [298-298](../app/frontend/editors.css#L298-L298) [draft-hero](#draft-hero)
- [299-299](../app/frontend/editors.css#L299-L299) [draft-covers](#draft-covers)
- [300-300](../app/frontend/editors.css#L300-L300) [draft-hero](#draft-hero)
- [301-318](../app/frontend/editors.css#L301-L318) [draft-actions](#draft-actions)
- [319-319](../app/frontend/editors.css#L319-L319) [workout-layout](#workout-layout)
- [320-322](../app/frontend/editors.css#L320-L322) [draft-tools](#draft-tools)
- [323-324](../app/frontend/editors.css#L323-L324) [workout-form](#workout-form)
- [325-325](../app/frontend/editors.css#L325-L325) [draft-heading](#draft-heading)
- [326-327](../app/frontend/editors.css#L326-L327) [draft-tools](#draft-tools)
- [328-329](../app/frontend/editors.css#L328-L329) [workout-form](#workout-form)
- [330-334](../app/frontend/editors.css#L330-L334) [workout-form](#workout-form)
- [335-341](../app/frontend/editors.css#L335-L341) [workout-position](#workout-position)
- [342-342](../app/frontend/editors.css#L342-L342) [workout-position](#workout-position)
- [343-344](../app/frontend/editors.css#L343-L344) [draft-tools](#draft-tools)
- [345-345](../app/frontend/editors.css#L345-L345) [draft-order](#draft-order)
- [346-361](../app/frontend/editors.css#L346-L361) [workout-position](#workout-position)
- [362-366](../app/frontend/editors.css#L362-L366) [choice-label](#choice-label)
- [367-367](../app/frontend/editors.css#L367-L367) [workout-position](#workout-position)
- [368-368](../app/frontend/editors.css#L368-L368) [draft-order](#draft-order)
- [369-369](../app/frontend/editors.css#L369-L369) [workout-position](#workout-position)
- [370-372](../app/frontend/editors.css#L370-L372) [draft-targets](#draft-targets)
- [373-373](../app/frontend/editors.css#L373-L373) [workout-button](#workout-button)
- [374-378](../app/frontend/editors.css#L374-L378) [workout-form](#workout-form)
- [379-379](../app/frontend/editors.css#L379-L379) [choice-label](#choice-label)
- [380-384](../app/frontend/editors.css#L380-L384) [draft-targets](#draft-targets)
- [385-386](../app/frontend/editors.css#L385-L386) [workout-form](#workout-form)
- [387-388](../app/frontend/editors.css#L387-L388) [draft-heading](#draft-heading)
- [389-389](../app/frontend/editors.css#L389-L389) [draft-tools](#draft-tools)
- [390-390](../app/frontend/editors.css#L390-L390) [workout-form](#workout-form)
- [391-391](../app/frontend/editors.css#L391-L391) [workout-position](#workout-position)
- [392-392](../app/frontend/editors.css#L392-L392) [draft-tools](#draft-tools)
- [393-394](../app/frontend/editors.css#L393-L394) [draft-order](#draft-order)
- [395-397](../app/frontend/editors.css#L395-L397) [draft-hero](#draft-hero)
- [398-400](../app/frontend/editors.css#L398-L400) [workout-form](#workout-form)
- [401-401](../app/frontend/editors.css#L401-L401) [choice-label](#choice-label)
- [402-404](../app/frontend/editors.css#L402-L404) [workout-position](#workout-position)
- [405-408](../app/frontend/editors.css#L405-L408) [nested-workout](#nested-workout)
- [409-410](../app/frontend/editors.css#L409-L410) [draft-tools](#draft-tools)
- [411-417](../app/frontend/editors.css#L411-L417) [template-picker](#template-picker)
- [418-419](../app/frontend/editors.css#L418-L419) [template-undo](#template-undo)
- [420-422](../app/frontend/editors.css#L420-L422) [exercise-builder](#exercise-builder)
- [423-424](../app/frontend/editors.css#L423-L424) [workout-layout](#workout-layout)
- [425-427](../app/frontend/editors.css#L425-L427) [draft-covers](#draft-covers)
- [428-430](../app/frontend/editors.css#L428-L430) [assignment-sources](#assignment-sources)
- [431-436](../app/frontend/editors.css#L431-L436) [draft-heading](#draft-heading)

### `input_styles.css`

- [1-15](../app/frontend/input_styles.css#L1-L15) [theme](#theme)

### `live-cardio.css`

Referenced by [input_styles.css:5](../app/frontend/input_styles.css#L5)

- [1-12](../app/frontend/live-cardio.css#L1-L12) [cardio-target](#cardio-target)
- [13-34](../app/frontend/live-cardio.css#L13-L34) [cardio-entry](#cardio-entry)
- [35-55](../app/frontend/live-cardio.css#L35-L55) [cardio-fields](#cardio-fields)
- [56-62](../app/frontend/live-cardio.css#L56-L62) [cardio-field](#cardio-field)

### `plans.css`

Referenced by [input_styles.css:9](../app/frontend/input_styles.css#L9)

- [1-16](../app/frontend/plans.css#L1-L16) [workout-cover](#workout-cover)
- [17-22](../app/frontend/plans.css#L17-L22) [workout-anatomy](#workout-anatomy)
- [23-26](../app/frontend/plans.css#L23-L26) [workout-cover](#workout-cover)
- [27-29](../app/frontend/plans.css#L27-L29) [plan-link](#plan-link)
- [30-35](../app/frontend/plans.css#L30-L35) [workout-anatomy](#workout-anatomy)
- [36-46](../app/frontend/plans.css#L36-L46) [program-cover](#program-cover)
- [47-58](../app/frontend/plans.css#L47-L58) [plan-link](#plan-link)
- [59-64](../app/frontend/plans.css#L59-L64) [plan-link](#plan-link)
- [65-91](../app/frontend/plans.css#L65-L91) [program-cover](#program-cover)
- [92-113](../app/frontend/plans.css#L92-L113) [program-cover](#program-cover)
- [114-122](../app/frontend/plans.css#L114-L122) [program-totals](#program-totals)
- [123-138](../app/frontend/plans.css#L123-L138) [program-cover](#program-cover)
- [139-139](../app/frontend/plans.css#L139-L139) [run-history](#run-history)
- [140-148](../app/frontend/plans.css#L140-L148) [run-decisions](#run-decisions)
- [149-150](../app/frontend/plans.css#L149-L150) [run-history](#run-history)
- [151-151](../app/frontend/plans.css#L151-L151) [program-cover](#program-cover)
- [152-165](../app/frontend/plans.css#L152-L165) [program-guidance](#program-guidance)
- [166-168](../app/frontend/plans.css#L166-L168) [program-management](#program-management)
- [169-172](../app/frontend/plans.css#L169-L172) [program-settings](#program-settings)
- [173-208](../app/frontend/plans.css#L173-L208) [program-week](#program-week)
- [209-226](../app/frontend/plans.css#L209-L226) [preference-list](#preference-list)
- [227-228](../app/frontend/plans.css#L227-L228) [plan-close](#plan-close)
- [229-234](../app/frontend/plans.css#L229-L234) [primary-action](#primary-action)
- [235-235](../app/frontend/plans.css#L235-L235) [preference-sheet](#preference-sheet)
- [236-243](../app/frontend/plans.css#L236-L243) [rest-preview](#rest-preview)
- [244-266](../app/frontend/plans.css#L244-L266) [program-placement](#program-placement)
- [267-279](../app/frontend/plans.css#L267-L279) [plan-flag](#plan-flag)
- [280-290](../app/frontend/plans.css#L280-L290) [program-placement](#program-placement)
- [291-292](../app/frontend/plans.css#L291-L292) [program-placement](#program-placement)
- [293-294](../app/frontend/plans.css#L293-L294) [program-rotation](#program-rotation)
- [295-307](../app/frontend/plans.css#L295-L307) [routine-layout](#routine-layout)
- [308-312](../app/frontend/plans.css#L308-L312) [routine-latest](#routine-latest)
- [313-316](../app/frontend/plans.css#L313-L316) [routine-position](#routine-position)
- [317-344](../app/frontend/plans.css#L317-L344) [routine-option](#routine-option)
- [345-357](../app/frontend/plans.css#L345-L357) [routine-option](#routine-option)
- [358-361](../app/frontend/plans.css#L358-L361) [routine-targets](#routine-targets)
- [362-368](../app/frontend/plans.css#L362-L368) [routine-option](#routine-option)
- [369-369](../app/frontend/plans.css#L369-L369) [routine-layout](#routine-layout)
- [370-371](../app/frontend/plans.css#L370-L371) [assign-workout](#assign-workout)
- [372-373](../app/frontend/plans.css#L372-L373) [reminder-summary](#reminder-summary)
- [374-375](../app/frontend/plans.css#L374-L375) [program-week](#program-week)
- [376-376](../app/frontend/plans.css#L376-L376) [program-cover](#program-cover)
- [377-378](../app/frontend/plans.css#L377-L378) [routine-layout](#routine-layout)
- [379-382](../app/frontend/plans.css#L379-L382) [program-cover](#program-cover)
- [383-383](../app/frontend/plans.css#L383-L383) [program-totals](#program-totals)
- [384-384](../app/frontend/plans.css#L384-L384) [program-cover](#program-cover)
- [385-386](../app/frontend/plans.css#L385-L386) [program-guidance](#program-guidance)
- [387-390](../app/frontend/plans.css#L387-L390) [program-week](#program-week)
- [391-395](../app/frontend/plans.css#L391-L395) [preference-list](#preference-list)
- [396-399](../app/frontend/plans.css#L396-L399) [program-placement](#program-placement)
- [400-401](../app/frontend/plans.css#L400-L401) [routine-layout](#routine-layout)
- [402-403](../app/frontend/plans.css#L402-L403) [routine-latest](#routine-latest)
- [404-407](../app/frontend/plans.css#L404-L407) [program-cover](#program-cover)
- [408-409](../app/frontend/plans.css#L408-L409) [run-decisions](#run-decisions)
- [410-411](../app/frontend/plans.css#L410-L411) [program-settings](#program-settings)
- [412-412](../app/frontend/plans.css#L412-L412) [plan-link](#plan-link)
- [413-415](../app/frontend/plans.css#L413-L415) [program-totals](#program-totals)
- [416-416](../app/frontend/plans.css#L416-L416) [program-placement](#program-placement)
- [417-417](../app/frontend/plans.css#L417-L417) [plan-link](#plan-link)
- [418-418](../app/frontend/plans.css#L418-L418) [routine-option](#routine-option)
- [419-420](../app/frontend/plans.css#L419-L420) [routine-layout](#routine-layout)
- [421-423](../app/frontend/plans.css#L421-L423) [program-totals](#program-totals)
- [424-424](../app/frontend/plans.css#L424-L424) [run-history](#run-history)
- [425-426](../app/frontend/plans.css#L425-L426) [run-decisions](#run-decisions)
- [427-429](../app/frontend/plans.css#L427-L429) [routine-option](#routine-option)
- [430-431](../app/frontend/plans.css#L430-L431) [plan-link](#plan-link)
- [432-435](../app/frontend/plans.css#L432-L435) [program-placement](#program-placement)
- [436-444](../app/frontend/plans.css#L436-L444) [draft-hero](#draft-hero)
- [445-451](../app/frontend/plans.css#L445-L451) [draft-items](#draft-items)
- [452-454](../app/frontend/plans.css#L452-L454) [draft-tools](#draft-tools)
- [455-464](../app/frontend/plans.css#L455-L464) [draft-disclosure](#draft-disclosure)
- [465-466](../app/frontend/plans.css#L465-L466) [draft-row](#draft-row)
- [467-467](../app/frontend/plans.css#L467-L467) [draft-order](#draft-order)
- [468-478](../app/frontend/plans.css#L468-L478) [draft-order](#draft-order)
- [479-479](../app/frontend/plans.css#L479-L479) [draft-row](#draft-row)
- [480-482](../app/frontend/plans.css#L480-L482) [draft-tools](#draft-tools)
- [483-485](../app/frontend/plans.css#L483-L485) [draft-order](#draft-order)
- [486-486](../app/frontend/plans.css#L486-L486) [draft-tools](#draft-tools)
- [487-490](../app/frontend/plans.css#L487-L490) [draft-row](#draft-row)
- [491-495](../app/frontend/plans.css#L491-L495) [draft-hero](#draft-hero)
- [496-498](../app/frontend/plans.css#L496-L498) [draft-hero](#draft-hero)
- [499-499](../app/frontend/plans.css#L499-L499) [draft-hero](#draft-hero)
- [500-500](../app/frontend/plans.css#L500-L500) [draft-hero](#draft-hero)
- [501-503](../app/frontend/plans.css#L501-L503) [draft-tools](#draft-tools)
- [504-504](../app/frontend/plans.css#L504-L504) [draft-order](#draft-order)
- [505-508](../app/frontend/plans.css#L505-L508) [draft-row](#draft-row)
- [509-537](../app/frontend/plans.css#L509-L537) [exercise-anatomy](#exercise-anatomy)
- [538-543](../app/frontend/plans.css#L538-L543) [exercise-factsheet](#exercise-factsheet)
- [544-544](../app/frontend/plans.css#L544-L544) [exercise-factsheet](#exercise-factsheet)
- [545-546](../app/frontend/plans.css#L545-L546) [exercise-author](#exercise-author)
- [547-555](../app/frontend/plans.css#L547-L555) [exercise-anatomy](#exercise-anatomy)
- [556-558](../app/frontend/plans.css#L556-L558) [workout-anatomy](#workout-anatomy)
- [559-564](../app/frontend/plans.css#L559-L564) [exercise-anatomy](#exercise-anatomy)
- [565-567](../app/frontend/plans.css#L565-L567) [target-review](#target-review)
- [568-575](../app/frontend/plans.css#L568-L575) [target-review](#target-review)
- [576-576](../app/frontend/plans.css#L576-L576) [next-targets](#next-targets)
- [577-582](../app/frontend/plans.css#L577-L582) [next-targets](#next-targets)
- [583-583](../app/frontend/plans.css#L583-L583) [next-targets](#next-targets)
- [584-593](../app/frontend/plans.css#L584-L593) [next-targets](#next-targets)
- [594-596](../app/frontend/plans.css#L594-L596) [next-targets](#next-targets)
- [597-608](../app/frontend/plans.css#L597-L608) [next-targets](#next-targets)
- [609-618](../app/frontend/plans.css#L609-L618) [target-entry](#target-entry)
- [619-624](../app/frontend/plans.css#L619-L624) [last-result](#last-result)
- [625-626](../app/frontend/plans.css#L625-L626) [target-entry](#target-entry)
- [627-644](../app/frontend/plans.css#L627-L644) [target-fields](#target-fields)
- [645-648](../app/frontend/plans.css#L645-L648) [resistance-steps](#resistance-steps)
- [649-661](../app/frontend/plans.css#L649-L661) [target-actions](#target-actions)
- [662-663](../app/frontend/plans.css#L662-L663) [target-diff](#target-diff)
- [664-672](../app/frontend/plans.css#L664-L672) [next-targets](#next-targets)
- [673-677](../app/frontend/plans.css#L673-L677) [target-actions](#target-actions)
- [678-681](../app/frontend/plans.css#L678-L681) [next-targets](#next-targets)
- [682-687](../app/frontend/plans.css#L682-L687) [publication-kind](#publication-kind)
- [688-690](../app/frontend/plans.css#L688-L690) [template-actions](#template-actions)
- [691-710](../app/frontend/plans.css#L691-L710) [draft-items](#draft-items)
- [711-715](../app/frontend/plans.css#L711-L715) [recovery-fields](#recovery-fields)
- [716-723](../app/frontend/plans.css#L716-L723) [plan-link](#plan-link)

### `program-editor.css`

Referenced by [input_styles.css:7](../app/frontend/input_styles.css#L7)

- [1-2](../app/frontend/program-editor.css#L1-L2) [program-form](#program-form)
- [3-6](../app/frontend/program-editor.css#L3-L6) [program-form](#program-form)
- [7-7](../app/frontend/program-editor.css#L7-L7) [program-basics](#program-basics)
- [8-9](../app/frontend/program-editor.css#L8-L9) [program-fields](#program-fields)
- [10-37](../app/frontend/program-editor.css#L10-L37) [placement-template](#placement-template)
- [38-40](../app/frontend/program-editor.css#L38-L40) [placement-fields](#placement-fields)
- [41-43](../app/frontend/program-editor.css#L41-L43) [weekly-schedule](#weekly-schedule)
- [44-50](../app/frontend/program-editor.css#L44-L50) [program-form](#program-form)
- [51-56](../app/frontend/program-editor.css#L51-L56) [draft-hero](#draft-hero)
- [57-57](../app/frontend/program-editor.css#L57-L57) [program-form](#program-form)
- [58-66](../app/frontend/program-editor.css#L58-L66) [placement-template](#placement-template)
- [67-69](../app/frontend/program-editor.css#L67-L69) [weekly-schedule](#weekly-schedule)
- [70-71](../app/frontend/program-editor.css#L70-L71) [program-basics](#program-basics)
- [72-72](../app/frontend/program-editor.css#L72-L72) [program-fields](#program-fields)
- [73-73](../app/frontend/program-editor.css#L73-L73) [program-form](#program-form)
- [74-77](../app/frontend/program-editor.css#L74-L77) [program-fields](#program-fields)

### `progress.css`

Referenced by [input_styles.css:8](../app/frontend/input_styles.css#L8)

- [1-13](../app/frontend/progress.css#L1-L13) [progress-header](#progress-header)
- [14-46](../app/frontend/progress.css#L14-L46) [progress-switch](#progress-switch)
- [47-60](../app/frontend/progress.css#L47-L60) [overview-response](#overview-response)
- [61-64](../app/frontend/progress.css#L61-L64) [progress-filters](#progress-filters)
- [65-67](../app/frontend/progress.css#L65-L67) [overview-response](#overview-response)
- [68-75](../app/frontend/progress.css#L68-L75) [progress-picker](#progress-picker)
- [76-76](../app/frontend/progress.css#L76-L76) [subject-picture](#subject-picture)
- [77-79](../app/frontend/progress.css#L77-L79) [subject-options](#subject-options)
- [80-80](../app/frontend/progress.css#L80-L80) [scope-toggle](#scope-toggle)
- [81-81](../app/frontend/progress.css#L81-L81) [overview-response](#overview-response)
- [82-82](../app/frontend/progress.css#L82-L82) [award-label](#award-label)
- [83-84](../app/frontend/progress.css#L83-L84) [progress-picker](#progress-picker)
- [85-87](../app/frontend/progress.css#L85-L87) [history-dialog](#history-dialog)
- [88-100](../app/frontend/progress.css#L88-L100) [focused-sessions](#focused-sessions)
- [101-117](../app/frontend/progress.css#L101-L117) [period-stepper](#period-stepper)
- [118-119](../app/frontend/progress.css#L118-L119) [subject-search](#subject-search)
- [120-120](../app/frontend/progress.css#L120-L120) [subject-options](#subject-options)
- [121-131](../app/frontend/progress.css#L121-L131) [measure-menu](#measure-menu)
- [132-136](../app/frontend/progress.css#L132-L136) [overview-response](#overview-response)
- [137-138](../app/frontend/progress.css#L137-L138) [custom-dates](#custom-dates)
- [139-140](../app/frontend/progress.css#L139-L140) [progress-switch](#progress-switch)
- [141-143](../app/frontend/progress.css#L141-L143) [overview-response](#overview-response)
- [144-148](../app/frontend/progress.css#L144-L148) [metric-grid](#metric-grid)
- [149-187](../app/frontend/progress.css#L149-L187) [metric-card](#metric-card)
- [188-188](../app/frontend/progress.css#L188-L188) [metric-sparkline](#metric-sparkline)
- [189-198](../app/frontend/progress.css#L189-L198) [metric-card](#metric-card)
- [199-208](../app/frontend/progress.css#L199-L208) [metric-comparison](#metric-comparison)
- [209-212](../app/frontend/progress.css#L209-L212) [metric-sparkline](#metric-sparkline)
- [213-219](../app/frontend/progress.css#L213-L219) [analysis-layout](#analysis-layout)
- [220-224](../app/frontend/progress.css#L220-L224) [overview-response](#overview-response)
- [225-225](../app/frontend/progress.css#L225-L225) [analysis-layout](#analysis-layout)
- [226-241](../app/frontend/progress.css#L226-L241) [trend-heading](#trend-heading)
- [242-243](../app/frontend/progress.css#L242-L243) [measure-menu](#measure-menu)
- [244-254](../app/frontend/progress.css#L244-L254) [chart-action](#chart-action)
- [255-256](../app/frontend/progress.css#L255-L256) [progress-switch](#progress-switch)
- [257-260](../app/frontend/progress.css#L257-L260) [analysis-layout](#analysis-layout)
- [261-263](../app/frontend/progress.css#L261-L263) [plot-guides](#plot-guides)
- [264-267](../app/frontend/progress.css#L264-L267) [period-bar](#period-bar)
- [268-281](../app/frontend/progress.css#L268-L281) [plot-target](#plot-target)
- [282-284](../app/frontend/progress.css#L282-L284) [plot-hint](#plot-hint)
- [285-299](../app/frontend/progress.css#L285-L299) [progress-enhancement](#progress-enhancement)
- [300-304](../app/frontend/progress.css#L300-L304) [frequency-table](#frequency-table)
- [305-317](../app/frontend/progress.css#L305-L317) [progress-empty](#progress-empty)
- [318-320](../app/frontend/progress.css#L318-L320) [record-highlights](#record-highlights)
- [321-325](../app/frontend/progress.css#L321-L325) [record-award](#record-award)
- [326-328](../app/frontend/progress.css#L326-L328) [record-dialog](#record-dialog)
- [329-330](../app/frontend/progress.css#L329-L330) [record-amount](#record-amount)
- [331-340](../app/frontend/progress.css#L331-L340) [record-award](#record-award)
- [341-344](../app/frontend/progress.css#L341-L344) [activity-day](#activity-day)
- [345-348](../app/frontend/progress.css#L345-L348) [activity-legend](#activity-legend)
- [349-359](../app/frontend/progress.css#L349-L359) [training-calendar](#training-calendar)
- [360-360](../app/frontend/progress.css#L360-L360) [calendar-grid](#calendar-grid)
- [361-361](../app/frontend/progress.css#L361-L361) [activity-day](#activity-day)
- [362-363](../app/frontend/progress.css#L362-L363) [activity-date](#activity-date)
- [364-364](../app/frontend/progress.css#L364-L364) [calendar-grid](#calendar-grid)
- [365-374](../app/frontend/progress.css#L365-L374) [activity-scale](#activity-scale)
- [375-375](../app/frontend/progress.css#L375-L375) [activity-legend](#activity-legend)
- [376-387](../app/frontend/progress.css#L376-L387) [streak-summaries](#streak-summaries)
- [388-389](../app/frontend/progress.css#L388-L389) [progress-cardio](#progress-cardio)
- [390-393](../app/frontend/progress.css#L390-L393) [metric-card](#metric-card)
- [394-394](../app/frontend/progress.css#L394-L394) [analysis-layout](#analysis-layout)
- [395-396](../app/frontend/progress.css#L395-L396) [record-award](#record-award)
- [397-398](../app/frontend/progress.css#L397-L398) [activity-scale](#activity-scale)
- [399-400](../app/frontend/progress.css#L399-L400) [overview-response](#overview-response)
- [401-403](../app/frontend/progress.css#L401-L403) [progress-switch](#progress-switch)
- [404-404](../app/frontend/progress.css#L404-L404) [progress-picker](#progress-picker)
- [405-405](../app/frontend/progress.css#L405-L405) [progress-filters](#progress-filters)
- [406-418](../app/frontend/progress.css#L406-L418) [scope-toggle](#scope-toggle)
- [419-419](../app/frontend/progress.css#L419-L419) [progress-filters](#progress-filters)
- [420-421](../app/frontend/progress.css#L420-L421) [scope-toggle](#scope-toggle)
- [422-423](../app/frontend/progress.css#L422-L423) [overview-response](#overview-response)
- [424-424](../app/frontend/progress.css#L424-L424) [progress-picker](#progress-picker)
- [425-425](../app/frontend/progress.css#L425-L425) [subject-picture](#subject-picture)
- [426-426](../app/frontend/progress.css#L426-L426) [overview-response](#overview-response)
- [427-427](../app/frontend/progress.css#L427-L427) [progress-switch](#progress-switch)
- [428-428](../app/frontend/progress.css#L428-L428) [scope-toggle](#scope-toggle)
- [429-429](../app/frontend/progress.css#L429-L429) [analysis-layout](#analysis-layout)
- [430-430](../app/frontend/progress.css#L430-L430) [overview-response](#overview-response)
- [431-433](../app/frontend/progress.css#L431-L433) [progress-switch](#progress-switch)
- [434-435](../app/frontend/progress.css#L434-L435) [trend-heading](#trend-heading)
- [436-437](../app/frontend/progress.css#L436-L437) [progress-switch](#progress-switch)
- [438-438](../app/frontend/progress.css#L438-L438) [analysis-layout](#analysis-layout)
- [439-439](../app/frontend/progress.css#L439-L439) [exercise-table](#exercise-table)
- [440-440](../app/frontend/progress.css#L440-L440) [analysis-layout](#analysis-layout)
- [441-441](../app/frontend/progress.css#L441-L441) [plot-hint](#plot-hint)
- [442-442](../app/frontend/progress.css#L442-L442) [metric-grid](#metric-grid)
- [443-443](../app/frontend/progress.css#L443-L443) [record-highlights](#record-highlights)
- [444-444](../app/frontend/progress.css#L444-L444) [training-calendar](#training-calendar)
- [445-445](../app/frontend/progress.css#L445-L445) [progress-cardio](#progress-cardio)
- [446-446](../app/frontend/progress.css#L446-L446) [overview-response](#overview-response)
- [447-448](../app/frontend/progress.css#L447-L448) [metric-comparison](#metric-comparison)
- [449-450](../app/frontend/progress.css#L449-L450) [record-award](#record-award)
- [451-452](../app/frontend/progress.css#L451-L452) [record-dialog](#record-dialog)
- [453-453](../app/frontend/progress.css#L453-L453) [record-award](#record-award)
- [454-454](../app/frontend/progress.css#L454-L454) [training-calendar](#training-calendar)
- [455-455](../app/frontend/progress.css#L455-L455) [activity-scale](#activity-scale)
- [456-461](../app/frontend/progress.css#L456-L461) [streak-summaries](#streak-summaries)
- [462-464](../app/frontend/progress.css#L462-L464) [record-dialog](#record-dialog)
- [465-467](../app/frontend/progress.css#L465-L467) [metric-grid](#metric-grid)
- [468-473](../app/frontend/progress.css#L468-L473) [metric-card](#metric-card)
- [474-476](../app/frontend/progress.css#L474-L476) [progress-picker](#progress-picker)
- [477-478](../app/frontend/progress.css#L477-L478) [scope-toggle](#scope-toggle)
- [479-480](../app/frontend/progress.css#L479-L480) [subject-picture](#subject-picture)
- [481-483](../app/frontend/progress.css#L481-L483) [progress-switch](#progress-switch)
- [484-484](../app/frontend/progress.css#L484-L484) [record-award](#record-award)
- [485-488](../app/frontend/progress.css#L485-L488) [metric-card](#metric-card)
- [489-491](../app/frontend/progress.css#L489-L491) [record-award](#record-award)
- [492-493](../app/frontend/progress.css#L492-L493) [metric-card](#metric-card)
- [494-499](../app/frontend/progress.css#L494-L499) [attempt-plot](#attempt-plot)
- [500-504](../app/frontend/progress.css#L500-L504) [workout-points](#workout-points)
- [505-517](../app/frontend/progress.css#L505-L517) [attempt-plot](#attempt-plot)
- [518-521](../app/frontend/progress.css#L518-L521) [analysis-layout](#analysis-layout)
- [522-523](../app/frontend/progress.css#L522-L523) [hold-metrics](#hold-metrics)
- [524-527](../app/frontend/progress.css#L524-L527) [hold-review](#hold-review)
- [528-535](../app/frontend/progress.css#L528-L535) [exercise-table](#exercise-table)
- [536-541](../app/frontend/progress.css#L536-L541) [attempt-table](#attempt-table)
- [542-545](../app/frontend/progress.css#L542-L545) [plan-history](#plan-history)
- [546-548](../app/frontend/progress.css#L546-L548) [plot-hint](#plot-hint)
- [549-552](../app/frontend/progress.css#L549-L552) [plan-totals](#plan-totals)
- [553-556](../app/frontend/progress.css#L553-L556) [more-totals](#more-totals)
- [557-559](../app/frontend/progress.css#L557-L559) [hold-metrics](#hold-metrics)
- [560-562](../app/frontend/progress.css#L560-L562) [calendar-grid](#calendar-grid)
- [563-565](../app/frontend/progress.css#L563-L565) [frequency-trend](#frequency-trend)
- [566-566](../app/frontend/progress.css#L566-L566) [progress-switch](#progress-switch)
- [567-572](../app/frontend/progress.css#L567-L572) [plan-history](#plan-history)
- [573-578](../app/frontend/progress.css#L573-L578) [result-history](#result-history)
- [579-592](../app/frontend/progress.css#L579-L592) [history-entry](#history-entry)
- [593-595](../app/frontend/progress.css#L593-L595) [result-history](#result-history)
- [596-602](../app/frontend/progress.css#L596-L602) [history-entry](#history-entry)
- [603-606](../app/frontend/progress.css#L603-L606) [attempt-details](#attempt-details)
- [607-609](../app/frontend/progress.css#L607-L609) [attempt-details](#attempt-details)
- [610-617](../app/frontend/progress.css#L610-L617) [prescription-change](#prescription-change)
- [618-629](../app/frontend/progress.css#L618-L629) [effort-layout](#effort-layout)
- [630-630](../app/frontend/progress.css#L630-L630) [attempt-steps](#attempt-steps)
- [631-632](../app/frontend/progress.css#L631-L632) [strength-lines](#strength-lines)
- [633-633](../app/frontend/progress.css#L633-L633) [effort-notes](#effort-notes)
- [634-634](../app/frontend/progress.css#L634-L634) [effort-layout](#effort-layout)

### `resume.css`

Referenced by [input_styles.css:13](../app/frontend/input_styles.css#L13)

- [1-7](../app/frontend/resume.css#L1-L7) [resume-links](#resume-links)
- [8-35](../app/frontend/resume.css#L8-L35) [resume-action](#resume-action)

### `schedule.css`

Referenced by [input_styles.css:12](../app/frontend/input_styles.css#L12)

- [1-7](../app/frontend/schedule.css#L1-L7) [schedule-description](#schedule-description)
- [8-17](../app/frontend/schedule.css#L8-L17) [personal-schedule](#personal-schedule)
- [18-25](../app/frontend/schedule.css#L18-L25) [schedule-actions](#schedule-actions)
- [26-27](../app/frontend/schedule.css#L26-L27) [schedule-link](#schedule-link)
- [28-31](../app/frontend/schedule.css#L28-L31) [schedule-actions](#schedule-actions)
- [32-35](../app/frontend/schedule.css#L32-L35) [schedule-link](#schedule-link)
- [36-37](../app/frontend/schedule.css#L36-L37) [training-day](#training-day)
- [38-50](../app/frontend/schedule.css#L38-L50) [reminder-option](#reminder-option)
- [51-58](../app/frontend/schedule.css#L51-L58) [reminder-options](#reminder-options)
- [59-65](../app/frontend/schedule.css#L59-L65) [reminder-date](#reminder-date)
- [66-69](../app/frontend/schedule.css#L66-L69) [reminder-fields](#reminder-fields)
- [70-89](../app/frontend/schedule.css#L70-L89) [visit-planner](#visit-planner)
- [90-92](../app/frontend/schedule.css#L90-L92) [visit-preview](#visit-preview)
- [93-95](../app/frontend/schedule.css#L93-L95) [equipment-form](#equipment-form)
- [96-100](../app/frontend/schedule.css#L96-L100) [setup-coverage](#setup-coverage)
- [101-104](../app/frontend/schedule.css#L101-L104) [equipment-form](#equipment-form)
- [105-118](../app/frontend/schedule.css#L105-L118) [equipment-alternatives](#equipment-alternatives)
- [119-120](../app/frontend/schedule.css#L119-L120) [setup-contents](#setup-contents)

### `session-guide.css`

Referenced by [input_styles.css:14](../app/frontend/input_styles.css#L14)

- [1-19](../app/frontend/session-guide.css#L1-L19) [current-exercise](#current-exercise)
- [20-29](../app/frontend/session-guide.css#L20-L29) [exercise-artwork](#exercise-artwork)
- [30-30](../app/frontend/session-guide.css#L30-L30) [current-exercise](#current-exercise)
- [31-64](../app/frontend/session-guide.css#L31-L64) [exercise-choices](#exercise-choices)
- [65-70](../app/frontend/session-guide.css#L65-L70) [exercise-switch](#exercise-switch)
- [71-71](../app/frontend/session-guide.css#L71-L71) [exercise-instructions](#exercise-instructions)
- [72-74](../app/frontend/session-guide.css#L72-L74) [training-heading](#training-heading)
- [75-88](../app/frontend/session-guide.css#L75-L88) [exercise-instructions](#exercise-instructions)
- [89-94](../app/frontend/session-guide.css#L89-L94) [guide-source](#guide-source)
- [95-97](../app/frontend/session-guide.css#L95-L97) [exercise-instructions](#exercise-instructions)
- [98-101](../app/frontend/session-guide.css#L98-L101) [current-exercise](#current-exercise)
- [102-103](../app/frontend/session-guide.css#L102-L103) [exercise-choices](#exercise-choices)
- [104-105](../app/frontend/session-guide.css#L104-L105) [exercise-instructions](#exercise-instructions)
- [106-108](../app/frontend/session-guide.css#L106-L108) [current-exercise](#current-exercise)
- [109-110](../app/frontend/session-guide.css#L109-L110) [exercise-artwork](#exercise-artwork)

### `sessions.css`

Referenced by [input_styles.css:4](../app/frontend/input_styles.css#L4)

- [1-11](../app/frontend/sessions.css#L1-L11) [training-frame](#training-frame)
- [12-21](../app/frontend/sessions.css#L12-L21) [attempt-title](#attempt-title)
- [22-28](../app/frontend/sessions.css#L22-L28) [training-progress](#training-progress)
- [29-37](../app/frontend/sessions.css#L29-L37) [training-frame](#training-frame)
- [38-41](../app/frontend/sessions.css#L38-L41) [exercise-card](#exercise-card)
- [42-46](../app/frontend/sessions.css#L42-L46) [exercise-card](#exercise-card)
- [47-47](../app/frontend/sessions.css#L47-L47) [training-target](#training-target)
- [48-48](../app/frontend/sessions.css#L48-L48) [movement-note](#movement-note)
- [49-50](../app/frontend/sessions.css#L49-L50) [training-target](#training-target)
- [51-56](../app/frontend/sessions.css#L51-L56) [set-strip](#set-strip)
- [57-58](../app/frontend/sessions.css#L57-L58) [set-row](#set-row)
- [59-62](../app/frontend/sessions.css#L59-L62) [set-position](#set-position)
- [63-64](../app/frontend/sessions.css#L63-L64) [set-history](#set-history)
- [65-72](../app/frontend/sessions.css#L65-L72) [set-comparison](#set-comparison)
- [73-74](../app/frontend/sessions.css#L73-L74) [set-fields](#set-fields)
- [75-79](../app/frontend/sessions.css#L75-L79) [effort-stepper](#effort-stepper)
- [80-84](../app/frontend/sessions.css#L80-L84) [set-notes](#set-notes)
- [85-86](../app/frontend/sessions.css#L85-L86) [discomfort](#discomfort)
- [87-92](../app/frontend/sessions.css#L87-L92) [logging-dock](#logging-dock)
- [93-93](../app/frontend/sessions.css#L93-L93) [order-link](#order-link)
- [94-104](../app/frontend/sessions.css#L94-L104) [rest-actions](#rest-actions)
- [105-105](../app/frontend/sessions.css#L105-L105) [workout-queue](#workout-queue)
- [106-110](../app/frontend/sessions.css#L106-L110) [order-dialog](#order-dialog)
- [111-116](../app/frontend/sessions.css#L111-L116) [queue-row](#queue-row)
- [117-121](../app/frontend/sessions.css#L117-L121) [workout-queue](#workout-queue)
- [122-141](../app/frontend/sessions.css#L122-L141) [queue-row](#queue-row)
- [142-142](../app/frontend/sessions.css#L142-L142) [progression-guide](#progression-guide)
- [143-143](../app/frontend/sessions.css#L143-L143) [next-exercise](#next-exercise)
- [144-145](../app/frontend/sessions.css#L144-L145) [training-frame](#training-frame)
- [146-146](../app/frontend/sessions.css#L146-L146) [workout-queue](#workout-queue)
- [147-152](../app/frontend/sessions.css#L147-L152) [attempt-title](#attempt-title)
- [153-154](../app/frontend/sessions.css#L153-L154) [training-frame](#training-frame)
- [155-156](../app/frontend/sessions.css#L155-L156) [logging-dock](#logging-dock)
- [157-157](../app/frontend/sessions.css#L157-L157) [order-link](#order-link)
- [158-158](../app/frontend/sessions.css#L158-L158) [rest-actions](#rest-actions)
- [159-164](../app/frontend/sessions.css#L159-L164) [next-exercise](#next-exercise)
- [165-165](../app/frontend/sessions.css#L165-L165) [workout-queue](#workout-queue)
- [166-168](../app/frontend/sessions.css#L166-L168) [queue-row](#queue-row)
- [169-169](../app/frontend/sessions.css#L169-L169) [exercise-card](#exercise-card)
- [170-172](../app/frontend/sessions.css#L170-L172) [exercise-card](#exercise-card)
- [173-173](../app/frontend/sessions.css#L173-L173) [training-target](#training-target)
- [174-175](../app/frontend/sessions.css#L174-L175) [set-strip](#set-strip)
- [176-176](../app/frontend/sessions.css#L176-L176) [set-row](#set-row)
- [177-178](../app/frontend/sessions.css#L177-L178) [set-position](#set-position)
- [179-179](../app/frontend/sessions.css#L179-L179) [set-history](#set-history)
- [180-181](../app/frontend/sessions.css#L180-L181) [set-fields](#set-fields)
- [182-184](../app/frontend/sessions.css#L182-L184) [effort-stepper](#effort-stepper)
- [185-189](../app/frontend/sessions.css#L185-L189) [training-heading](#training-heading)
- [190-197](../app/frontend/sessions.css#L190-L197) [history-filters](#history-filters)
- [198-224](../app/frontend/sessions.css#L198-L224) [history-status](#history-status)
- [225-225](../app/frontend/sessions.css#L225-L225) [history-month](#history-month)
- [226-259](../app/frontend/sessions.css#L226-L259) [history-link](#history-link)
- [260-272](../app/frontend/sessions.css#L260-L272) [history-photo](#history-photo)
- [273-283](../app/frontend/sessions.css#L273-L283) [history-star](#history-star)
- [284-286](../app/frontend/sessions.css#L284-L286) [report-frame](#report-frame)
- [287-288](../app/frontend/sessions.css#L287-L288) [finish-navigation](#finish-navigation)
- [289-305](../app/frontend/sessions.css#L289-L305) [report-cover](#report-cover)
- [306-309](../app/frontend/sessions.css#L306-L309) [report-totals](#report-totals)
- [310-310](../app/frontend/sessions.css#L310-L310) [report-actions](#report-actions)
- [311-317](../app/frontend/sessions.css#L311-L317) [report-grid](#report-grid)
- [318-323](../app/frontend/sessions.css#L318-L323) [report-records](#report-records)
- [324-341](../app/frontend/sessions.css#L324-L341) [report-exercise](#report-exercise)
- [342-348](../app/frontend/sessions.css#L342-L348) [report-awards](#report-awards)
- [349-351](../app/frontend/sessions.css#L349-L351) [report-dose](#report-dose)
- [352-353](../app/frontend/sessions.css#L352-L353) [delete-link](#delete-link)
- [354-418](../app/frontend/sessions.css#L354-L418) [effort-timer](#effort-timer)
- [419-425](../app/frontend/sessions.css#L419-L425) [resistance-review](#resistance-review)
- [426-431](../app/frontend/sessions.css#L426-L431) [training-disclosure](#training-disclosure)
- [432-434](../app/frontend/sessions.css#L432-L434) [discomfort](#discomfort)
- [435-467](../app/frontend/sessions.css#L435-L467) [session-sheet](#session-sheet)
- [468-471](../app/frontend/sessions.css#L468-L471) [start-conflict](#start-conflict)
- [472-474](../app/frontend/sessions.css#L472-L474) [session-sheet](#session-sheet)
- [475-476](../app/frontend/sessions.css#L475-L476) [training-frame](#training-frame)
- [477-482](../app/frontend/sessions.css#L477-L482) [logged-review](#logged-review)
- [483-485](../app/frontend/sessions.css#L483-L485) [review-totals](#review-totals)
- [486-492](../app/frontend/sessions.css#L486-L492) [logged-entries](#logged-entries)
- [493-500](../app/frontend/sessions.css#L493-L500) [saved-bar](#saved-bar)
- [501-502](../app/frontend/sessions.css#L501-L502) [training-heading](#training-heading)
- [503-503](../app/frontend/sessions.css#L503-L503) [finish-review](#finish-review)
- [504-505](../app/frontend/sessions.css#L504-L505) [training-heading](#training-heading)
- [506-507](../app/frontend/sessions.css#L506-L507) [saved-bar](#saved-bar)
- [508-510](../app/frontend/sessions.css#L508-L510) [logging-dock](#logging-dock)
- [511-513](../app/frontend/sessions.css#L511-L513) [saved-bar](#saved-bar)
- [514-516](../app/frontend/sessions.css#L514-L516) [training-heading](#training-heading)
- [517-518](../app/frontend/sessions.css#L517-L518) [training-preferences](#training-preferences)
- [519-530](../app/frontend/sessions.css#L519-L530) [training-option](#training-option)
- [531-539](../app/frontend/sessions.css#L531-L539) [result-line](#result-line)
- [540-547](../app/frontend/sessions.css#L540-L547) [result-editor](#result-editor)
- [548-548](../app/frontend/sessions.css#L548-L548) [review-return](#review-return)
- [549-549](../app/frontend/sessions.css#L549-L549) [training-decision](#training-decision)
- [550-554](../app/frontend/sessions.css#L550-L554) [session-notes](#session-notes)
- [555-559](../app/frontend/sessions.css#L555-L559) [training-decision](#training-decision)
- [560-560](../app/frontend/sessions.css#L560-L560) [order-link](#order-link)
- [561-562](../app/frontend/sessions.css#L561-L562) [history-status](#history-status)
- [563-564](../app/frontend/sessions.css#L563-L564) [logged-review](#logged-review)
- [565-565](../app/frontend/sessions.css#L565-L565) [finish-launcher](#finish-launcher)
- [566-569](../app/frontend/sessions.css#L566-L569) [exercise-card](#exercise-card)
- [570-583](../app/frontend/sessions.css#L570-L583) [set-position](#set-position)
- [584-589](../app/frontend/sessions.css#L584-L589) [set-history](#set-history)
- [590-596](../app/frontend/sessions.css#L590-L596) [set-notes](#set-notes)

### `static/account.js`

Referenced by [base.html:36](../app/frontend/templates/base.html#L36)

- [1-143](../app/frontend/static/account.js#L1-L143) [account-behavior](#account-behavior)
- [144-173](../app/frontend/static/account.js#L144-L173) [theme-behavior](#theme-behavior)
- [174-180](../app/frontend/static/account.js#L174-L180) [saving](#saving)
- [181-205](../app/frontend/static/account.js#L181-L205) [native-save](#native-save)
- [206-216](../app/frontend/static/account.js#L206-L216) [draft-clearance](#draft-clearance)
- [217-223](../app/frontend/static/account.js#L217-L223) [input-dialog-reset](#input-dialog-reset)
- [224-253](../app/frontend/static/account.js#L224-L253) [collection-links](#collection-links)
- [254-266](../app/frontend/static/account.js#L254-L266) [training-start](#training-start)

### `static/active-session.js`

Referenced by [sessions/active.html:121](../app/frontend/templates/sessions/active.html#L121)

- [1-6](../app/frontend/static/active-session.js#L1-L6) [session-duration](#session-duration)
- [7-10](../app/frontend/static/active-session.js#L7-L10) [session-icon](#session-icon)
- [11-18](../app/frontend/static/active-session.js#L11-L18) [attempt-clock](#attempt-clock)
- [19-24](../app/frontend/static/active-session.js#L19-L24) [clock-start](#clock-start)
- [25-30](../app/frontend/static/active-session.js#L25-L30) [card-bindings](#card-bindings)
- [31-36](../app/frontend/static/active-session.js#L31-L36) [saved-event](#saved-event)
- [37-54](../app/frontend/static/active-session.js#L37-L54) [weight-suggestions](#weight-suggestions)
- [55-195](../app/frontend/static/active-session.js#L55-L195) [set-save](#set-save)
- [196-199](../app/frontend/static/active-session.js#L196-L199) [completion-order](#completion-order)
- [200-216](../app/frontend/static/active-session.js#L200-L216) [completed-exercise](#completed-exercise)
- [217-231](../app/frontend/static/active-session.js#L217-L231) [live-measurements](#live-measurements)
- [232-233](../app/frontend/static/active-session.js#L232-L233) [duration-entry](#duration-entry)
- [234-241](../app/frontend/static/active-session.js#L234-L241) [duration-entry](#duration-entry)
- [242-248](../app/frontend/static/active-session.js#L242-L248) [use-previous-cardio](#use-previous-cardio)
- [249-256](../app/frontend/static/active-session.js#L249-L256) [cardio-rate](#cardio-rate)
- [257-273](../app/frontend/static/active-session.js#L257-L273) [cardio-rate](#cardio-rate)
- [274-289](../app/frontend/static/active-session.js#L274-L289) [measurement-events](#measurement-events)
- [290-383](../app/frontend/static/active-session.js#L290-L383) [cardio-save](#cardio-save)
- [384-442](../app/frontend/static/active-session.js#L384-L442) [switch-request](#switch-request)
- [443-476](../app/frontend/static/active-session.js#L443-L476) [card-bindings](#card-bindings)
- [477-480](../app/frontend/static/active-session.js#L477-L480) [exercise-cards](#exercise-cards)
- [481-484](../app/frontend/static/active-session.js#L481-L484) [card-bindings](#card-bindings)
- [485-583](../app/frontend/static/active-session.js#L485-L583) [order-save](#order-save)
- [584-632](../app/frontend/static/active-session.js#L584-L632) [rating-save](#rating-save)
- [633-669](../app/frontend/static/active-session.js#L633-L669) [undo-result](#undo-result)
- [670-733](../app/frontend/static/active-session.js#L670-L733) [latest-result](#latest-result)
- [734-760](../app/frontend/static/active-session.js#L734-L760) [training-setup](#training-setup)
- [761-826](../app/frontend/static/active-session.js#L761-L826) [review-values](#review-values)
- [827-827](../app/frontend/static/active-session.js#L827-L827) [training-setup](#training-setup)
- [828-835](../app/frontend/static/active-session.js#L828-L835) [logged-entry](#logged-entry)
- [836-851](../app/frontend/static/active-session.js#L836-L851) [review-list](#review-list)
- [852-858](../app/frontend/static/active-session.js#L852-L858) [return-review](#return-review)
- [859-864](../app/frontend/static/active-session.js#L859-L864) [training-setup](#training-setup)
- [865-875](../app/frontend/static/active-session.js#L865-L875) [review-dialog](#review-dialog)
- [876-876](../app/frontend/static/active-session.js#L876-L876) [training-setup](#training-setup)
- [877-882](../app/frontend/static/active-session.js#L877-L882) [review-events](#review-events)
- [883-921](../app/frontend/static/active-session.js#L883-L921) [training-menu](#training-menu)
- [922-922](../app/frontend/static/active-session.js#L922-L922) [training-setup](#training-setup)
- [923-929](../app/frontend/static/active-session.js#L923-L929) [order-mode](#order-mode)
- [930-938](../app/frontend/static/active-session.js#L930-L938) [reorder-toggle](#reorder-toggle)
- [939-943](../app/frontend/static/active-session.js#L939-L943) [queue-row](#queue-row)
- [944-948](../app/frontend/static/active-session.js#L944-L948) [exercise-scroll](#exercise-scroll)
- [949-959](../app/frontend/static/active-session.js#L949-L959) [exercise-jump](#exercise-jump)
- [960-968](../app/frontend/static/active-session.js#L960-L968) [set-completion](#set-completion)
- [969-1027](../app/frontend/static/active-session.js#L969-L1027) [queue-row](#queue-row)
- [1028-1042](../app/frontend/static/active-session.js#L1028-L1042) [queue-refresh](#queue-refresh)
- [1043-1097](../app/frontend/static/active-session.js#L1043-L1097) [current-effort](#current-effort)
- [1098-1122](../app/frontend/static/active-session.js#L1098-L1122) [upcoming-action](#upcoming-action)
- [1123-1147](../app/frontend/static/active-session.js#L1123-L1147) [log-label](#log-label)
- [1148-1192](../app/frontend/static/active-session.js#L1148-L1192) [dock-events](#dock-events)
- [1193-1220](../app/frontend/static/active-session.js#L1193-L1220) [focus-follow](#focus-follow)
- [1221-1223](../app/frontend/static/active-session.js#L1221-L1223) [training-setup](#training-setup)
- [1224-1262](../app/frontend/static/active-session.js#L1224-L1262) [adjust-effort](#adjust-effort)
- [1263-1320](../app/frontend/static/active-session.js#L1263-L1320) [rest-clock](#rest-clock)
- [1321-1384](../app/frontend/static/active-session.js#L1321-L1384) [hold-cues](#hold-cues)

### `static/cardio-timers.js`

Referenced by [sessions/active.html:115](../app/frontend/templates/sessions/active.html#L115)

- [1-10](../app/frontend/static/cardio-timers.js#L1-L10) [timer-bindings](#timer-bindings)
- [11-20](../app/frontend/static/cardio-timers.js#L11-L20) [timer-duration](#timer-duration)
- [21-26](../app/frontend/static/cardio-timers.js#L21-L26) [running-effort](#running-effort)
- [27-30](../app/frontend/static/cardio-timers.js#L27-L30) [timer-cue](#timer-cue)
- [31-42](../app/frontend/static/cardio-timers.js#L31-L42) [hold-clock](#hold-clock)
- [43-70](../app/frontend/static/cardio-timers.js#L43-L70) [timer-clock](#timer-clock)
- [71-143](../app/frontend/static/cardio-timers.js#L71-L143) [timer-snapshot](#timer-snapshot)
- [144-186](../app/frontend/static/cardio-timers.js#L144-L186) [timer-change](#timer-change)
- [187-224](../app/frontend/static/cardio-timers.js#L187-L224) [timer-control](#timer-control)
- [225-241](../app/frontend/static/cardio-timers.js#L225-L241) [timer-review](#timer-review)
- [242-254](../app/frontend/static/cardio-timers.js#L242-L254) [timer-refresh](#timer-refresh)
- [255-299](../app/frontend/static/cardio-timers.js#L255-L299) [timer-finish](#timer-finish)
- [300-321](../app/frontend/static/cardio-timers.js#L300-L321) [timer-bindings](#timer-bindings)

### `static/discovery.js`

Referenced by [components/discovery.html:91](../app/frontend/templates/components/discovery.html#L91)

- [1-39](../app/frontend/static/discovery.js#L1-L39) [filter-chips](#filter-chips)
- [40-141](../app/frontend/static/discovery.js#L40-L141) [filter-behavior](#filter-behavior)

### `static/draft-picker.js`

Referenced by [components/draft_picker.html:71](../app/frontend/templates/components/draft_picker.html#L71)

- [1-31](../app/frontend/static/draft-picker.js#L1-L31) [picker-search-controls](#picker-search-controls)
- [32-132](../app/frontend/static/draft-picker.js#L32-L132) [picker-row](#picker-row)

### `static/exercise-editor.js`

Referenced by [components/exercise_editor.html:219](../app/frontend/templates/components/exercise_editor.html#L219)

- [1-117](../app/frontend/static/exercise-editor.js#L1-L117) [exercise-controls](#exercise-controls)

### `static/exercise-equipment.js`

Referenced by [exercises/_requirements.html:30](../app/frontend/templates/exercises/_requirements.html#L30)

- [1-59](../app/frontend/static/exercise-equipment.js#L1-L59) [equipment-suggestions](#equipment-suggestions)

### `static/exercise-guide.js`

Referenced by [sessions/active.html:120](../app/frontend/templates/sessions/active.html#L120)

- [1-19](../app/frontend/static/exercise-guide.js#L1-L19) [guide-launch](#guide-launch)
- [20-54](../app/frontend/static/exercise-guide.js#L20-L54) [guide-bookmark](#guide-bookmark)

### `static/history.js`

Referenced by [sessions/_history.html:5](../app/frontend/templates/sessions/_history.html#L5)

- [1-94](../app/frontend/static/history.js#L1-L94) [history-behavior](#history-behavior)

### `static/preview.js`

Referenced by [components/preview.html:2](../app/frontend/templates/components/preview.html#L2)

- [1-127](../app/frontend/static/preview.js#L1-L127) [preview-navigation](#preview-navigation)
- [128-189](../app/frontend/static/preview.js#L128-L189) [bookmark-sync](#bookmark-sync)
- [190-203](../app/frontend/static/preview.js#L190-L203) [template-return](#template-return)
- [204-329](../app/frontend/static/preview.js#L204-L329) [template-selection](#template-selection)

### `static/private-editor.js`

Referenced by [exercises/_picker.html:5](../app/frontend/templates/exercises/_picker.html#L5)

- [1-63](../app/frontend/static/private-editor.js#L1-L63) [embedded-creation](#embedded-creation)

### `static/program-detail.js`

Referenced by [programs/_details.html:122](../app/frontend/templates/programs/_details.html#L122)

- [1-14](../app/frontend/static/program-detail.js#L1-L14) [run-dialogs](#run-dialogs)
- [15-59](../app/frontend/static/program-detail.js#L15-L59) [rest-preview](#rest-preview)
- [60-68](../app/frontend/static/program-detail.js#L60-L68) [equipment-preview](#equipment-preview)
- [69-82](../app/frontend/static/program-detail.js#L69-L82) [program-preferences](#program-preferences)
- [83-107](../app/frontend/static/program-detail.js#L83-L107) [archive-expansion](#archive-expansion)

### `static/program-draft.js`

Referenced by [components/program_editor.html:101](../app/frontend/templates/components/program_editor.html#L101)

- [1-22](../app/frontend/static/program-draft.js#L1-L22) [program-draft](#program-draft)
- [23-51](../app/frontend/static/program-draft.js#L23-L51) [draft-summary](#draft-summary)
- [52-91](../app/frontend/static/program-draft.js#L52-L91) [draft-rotation](#draft-rotation)
- [92-121](../app/frontend/static/program-draft.js#L92-L121) [placement-list](#placement-list)
- [122-153](../app/frontend/static/program-draft.js#L122-L153) [placement-order](#placement-order)
- [154-175](../app/frontend/static/program-draft.js#L154-L175) [placement-role](#placement-role)
- [176-219](../app/frontend/static/program-draft.js#L176-L219) [nested-return](#nested-return)
- [220-260](../app/frontend/static/program-draft.js#L220-L260) [workout-picker](#workout-picker)
- [261-303](../app/frontend/static/program-draft.js#L261-L303) [program-replacement](#program-replacement)
- [304-365](../app/frontend/static/program-draft.js#L304-L365) [program-save](#program-save)

### `static/progress.js`

Referenced by [progress/_header.html:7](../app/frontend/templates/progress/_header.html#L7)

- [1-48](../app/frontend/static/progress.js#L1-L48) [progress-navigation](#progress-navigation)
- [49-119](../app/frontend/static/progress.js#L49-L119) [progress-behavior](#progress-behavior)
- [120-283](../app/frontend/static/progress.js#L120-L283) [filter-updates](#filter-updates)
- [284-427](../app/frontend/static/progress.js#L284-L427) [progress-plots](#progress-plots)
- [428-518](../app/frontend/static/progress.js#L428-L518) [attempt-selection](#attempt-selection)

### `static/results.js`

Referenced by [components/collections.html:25](../app/frontend/templates/components/collections.html#L25)

- [1-12](../app/frontend/static/results.js#L1-L12) [tab-position](#tab-position)
- [13-40](../app/frontend/static/results.js#L13-L40) [collection-layout](#collection-layout)
- [41-165](../app/frontend/static/results.js#L41-L165) [collection-paging](#collection-paging)

### `static/schedule.js`

Referenced by [components/schedule.html:13](../app/frontend/templates/components/schedule.html#L13)

- [1-23](../app/frontend/static/schedule.js#L1-L23) [personal-schedule-controls](#personal-schedule-controls)
- [24-56](../app/frontend/static/schedule.js#L24-L56) [reminder-enhancement](#reminder-enhancement)
- [57-69](../app/frontend/static/schedule.js#L57-L69) [reminder-reset](#reminder-reset)
- [70-100](../app/frontend/static/schedule.js#L70-L100) [reminder-cadence](#reminder-cadence)
- [101-107](../app/frontend/static/schedule.js#L101-L107) [on-demand](#on-demand)
- [108-130](../app/frontend/static/schedule.js#L108-L130) [visit-preview](#visit-preview)
- [131-175](../app/frontend/static/schedule.js#L131-L175) [visit-picker](#visit-picker)

### `static/session-dialogs.js`

Referenced by [base.html:49](../app/frontend/templates/base.html#L49)

- [1-45](../app/frontend/static/session-dialogs.js#L1-L45) [target-summary](#target-summary)
- [46-103](../app/frontend/static/session-dialogs.js#L46-L103) [target-edit](#target-edit)
- [104-114](../app/frontend/static/session-dialogs.js#L104-L114) [target-saved](#target-saved)
- [115-127](../app/frontend/static/session-dialogs.js#L115-L127) [target-restore](#target-restore)
- [128-146](../app/frontend/static/session-dialogs.js#L128-L146) [sheet-open](#sheet-open)
- [147-156](../app/frontend/static/session-dialogs.js#L147-L156) [sheet-display](#sheet-display)
- [157-166](../app/frontend/static/session-dialogs.js#L157-L166) [sheet-error](#sheet-error)
- [167-267](../app/frontend/static/session-dialogs.js#L167-L267) [target-review](#target-review)
- [268-297](../app/frontend/static/session-dialogs.js#L268-L297) [availability-guard](#availability-guard)
- [298-335](../app/frontend/static/session-dialogs.js#L298-L335) [elapsed-clock](#elapsed-clock)
- [336-401](../app/frontend/static/session-dialogs.js#L336-L401) [start-request](#start-request)
- [402-416](../app/frontend/static/session-dialogs.js#L402-L416) [report-controls](#report-controls)

### `static/session-review.js`

Referenced by [sessions/active.html:122](../app/frontend/templates/sessions/active.html#L122)

- [1-6](../app/frontend/static/session-review.js#L1-L6) [effort-name](#effort-name)
- [7-18](../app/frontend/static/session-review.js#L7-L18) [saved-values](#saved-values)
- [19-25](../app/frontend/static/session-review.js#L19-L25) [saved-message](#saved-message)
- [26-50](../app/frontend/static/session-review.js#L26-L50) [correction-fields](#correction-fields)
- [51-233](../app/frontend/static/session-review.js#L51-L233) [correction-dialog](#correction-dialog)

### `static/training.js`

Referenced by [home/_suggestions.html:6](../app/frontend/templates/home/_suggestions.html#L6)

- [1-34](../app/frontend/static/training.js#L1-L34) [create-sheet](#create-sheet)
- [35-75](../app/frontend/static/training.js#L35-L75) [day-selection](#day-selection)

### `static/workout-details.js`

Referenced by [workouts/_positions.html:57](../app/frontend/templates/workouts/_positions.html#L57)

- [1-26](../app/frontend/static/workout-details.js#L1-L26) [workout-dialogs](#workout-dialogs)
- [27-59](../app/frontend/static/workout-details.js#L27-L59) [move-focus](#move-focus)
- [60-81](../app/frontend/static/workout-details.js#L60-L81) [exercise-match](#exercise-match)
- [82-199](../app/frontend/static/workout-details.js#L82-L199) [inline-selection](#inline-selection)

### `static/workout-draft.js`

Referenced by [components/workout_editor.html:178](../app/frontend/templates/components/workout_editor.html#L178)

- [1-36](../app/frontend/static/workout-draft.js#L1-L36) [workout-draft](#workout-draft)
- [37-42](../app/frontend/static/workout-draft.js#L37-L42) [workout-icon](#workout-icon)
- [43-56](../app/frontend/static/workout-draft.js#L43-L56) [workout-button](#workout-button)
- [57-64](../app/frontend/static/workout-draft.js#L57-L64) [workout-clock](#workout-clock)
- [65-74](../app/frontend/static/workout-draft.js#L65-L74) [duration-label](#duration-label)
- [75-99](../app/frontend/static/workout-draft.js#L75-L99) [workload](#workload)
- [100-114](../app/frontend/static/workout-draft.js#L100-L114) [workout-caption](#workout-caption)
- [115-191](../app/frontend/static/workout-draft.js#L115-L191) [draft-targets](#draft-targets)
- [192-206](../app/frontend/static/workout-draft.js#L192-L206) [exercise-choice-facts](#exercise-choice-facts)
- [207-218](../app/frontend/static/workout-draft.js#L207-L218) [exercise-thumbnail](#exercise-thumbnail)
- [219-285](../app/frontend/static/workout-draft.js#L219-L285) [exercise-picker](#exercise-picker)
- [286-290](../app/frontend/static/workout-draft.js#L286-L290) [add-exercises](#add-exercises)
- [291-307](../app/frontend/static/workout-draft.js#L291-L307) [toggle-targets](#toggle-targets)
- [308-348](../app/frontend/static/workout-draft.js#L308-L348) [workout-dose](#workout-dose)
- [349-387](../app/frontend/static/workout-draft.js#L349-L387) [choice-order](#choice-order)
- [388-399](../app/frontend/static/workout-draft.js#L388-L399) [choice-label](#choice-label)
- [400-466](../app/frontend/static/workout-draft.js#L400-L466) [workout-position](#workout-position)
- [467-487](../app/frontend/static/workout-draft.js#L467-L487) [workout-list](#workout-list)
- [488-531](../app/frontend/static/workout-draft.js#L488-L531) [workout-recovery](#workout-recovery)
- [532-611](../app/frontend/static/workout-draft.js#L532-L611) [workout-save](#workout-save)

### `templates/_account.html`

Referenced by [components/shell.html:3](../app/frontend/templates/components/shell.html#L3), [sessions/_options.html:36](../app/frontend/templates/sessions/_options.html#L36)

- [1-21](../app/frontend/templates/_account.html#L1-L21) [account-menu](#account-menu)
- [22-57](../app/frontend/templates/_account.html#L22-L57) [account-links](#account-links)
- [58-86](../app/frontend/templates/_account.html#L58-L86) [theme-switch](#theme-switch)
- [87-111](../app/frontend/templates/_account.html#L87-L111) [account-sheet](#account-sheet)

### `templates/_hold_preferences.html`

Referenced by [sessions/_options.html:71](../app/frontend/templates/sessions/_options.html#L71), [settings.html:25](../app/frontend/templates/settings.html#L25)

- [1-19](../app/frontend/templates/_hold_preferences.html#L1-L19) [hold-preferences](#hold-preferences)
- [20-20](../app/frontend/templates/_hold_preferences.html#L20-L20) [hold-preferences](#hold-preferences)

### `templates/_strength.html`

Referenced by [programs/_equipment.html:22](../app/frontend/templates/programs/_equipment.html#L22), [sessions/_exercise.html:4](../app/frontend/templates/sessions/_exercise.html#L4), [sessions/_results.html:7](../app/frontend/templates/sessions/_results.html#L7), [workouts/_targets.html:1](../app/frontend/templates/workouts/_targets.html#L1), [workouts/review.html:58](../app/frontend/templates/workouts/review.html#L58)

- [1-7](../app/frontend/templates/_strength.html#L1-L7) [target-label](#target-label)

### `templates/_weight_step.html`

Referenced by [sessions/_options.html:70](../app/frontend/templates/sessions/_options.html#L70), [settings.html:24](../app/frontend/templates/settings.html#L24)

- [1-19](../app/frontend/templates/_weight_step.html#L1-L19) [weight-step](#weight-step)
- [20-20](../app/frontend/templates/_weight_step.html#L20-L20) [weight-step](#weight-step)

### `templates/base.html`

Referenced by [error.html:1](../app/frontend/templates/error.html#L1), [exercises/collection.html:1](../app/frontend/templates/exercises/collection.html#L1), [exercises/detail.html:1](../app/frontend/templates/exercises/detail.html#L1), [exercises/discover.html:1](../app/frontend/templates/exercises/discover.html#L1), [exercises/list.html:1](../app/frontend/templates/exercises/list.html#L1), [exercises/new.html:1](../app/frontend/templates/exercises/new.html#L1), [exercises/publish.html:1](../app/frontend/templates/exercises/publish.html#L1), [home/dashboard.html:1](../app/frontend/templates/home/dashboard.html#L1), [home/landing.html:1](../app/frontend/templates/home/landing.html#L1), [programs/current.html:1](../app/frontend/templates/programs/current.html#L1), [programs/detail.html:1](../app/frontend/templates/programs/detail.html#L1), [programs/discover.html:1](../app/frontend/templates/programs/discover.html#L1), [programs/list.html:1](../app/frontend/templates/programs/list.html#L1), [programs/new.html:1](../app/frontend/templates/programs/new.html#L1), [programs/preview.html:1](../app/frontend/templates/programs/preview.html#L1), [programs/private_exercises.html:1](../app/frontend/templates/programs/private_exercises.html#L1), [programs/publish.html:1](../app/frontend/templates/programs/publish.html#L1), [programs/published.html:1](../app/frontend/templates/programs/published.html#L1), [programs/restart.html:1](../app/frontend/templates/programs/restart.html#L1), [programs/saved.html:1](../app/frontend/templates/programs/saved.html#L1), [progress/exercises.html:1](../app/frontend/templates/progress/exercises.html#L1), [progress/overview.html:1](../app/frontend/templates/progress/overview.html#L1), [progress/workouts.html:1](../app/frontend/templates/progress/workouts.html#L1), [sessions/active.html:1](../app/frontend/templates/sessions/active.html#L1), [sessions/detail.html:1](../app/frontend/templates/sessions/detail.html#L1), [sessions/list.html:1](../app/frontend/templates/sessions/list.html#L1), [sessions/start_conflict.html:1](../app/frontend/templates/sessions/start_conflict.html#L1), [settings.html:1](../app/frontend/templates/settings.html#L1), [workouts/detail.html:1](../app/frontend/templates/workouts/detail.html#L1), [workouts/discover.html:1](../app/frontend/templates/workouts/discover.html#L1), [workouts/list.html:1](../app/frontend/templates/workouts/list.html#L1), [workouts/new.html:1](../app/frontend/templates/workouts/new.html#L1), [workouts/next_targets.html:1](../app/frontend/templates/workouts/next_targets.html#L1), [workouts/publication.html:1](../app/frontend/templates/workouts/publication.html#L1), [workouts/publish.html:1](../app/frontend/templates/workouts/publish.html#L1), [workouts/publish_preview.html:1](../app/frontend/templates/workouts/publish_preview.html#L1), [workouts/published.html:1](../app/frontend/templates/workouts/published.html#L1), [workouts/review.html:1](../app/frontend/templates/workouts/review.html#L1), [workouts/saved.html:1](../app/frontend/templates/workouts/saved.html#L1)

- [1-31](../app/frontend/templates/base.html#L1-L31) [theme](#theme)
- [32-32](../app/frontend/templates/base.html#L32-L32) [keyboard-focus](#keyboard-focus)
- [33-34](../app/frontend/templates/base.html#L33-L34) [site-header](#site-header)
- [35-37](../app/frontend/templates/base.html#L35-L37) [account-behavior](#account-behavior)
- [38-43](../app/frontend/templates/base.html#L38-L43) [library-return](#library-return)
- [44-45](../app/frontend/templates/base.html#L44-L45) [resume-links](#resume-links)
- [46-48](../app/frontend/templates/base.html#L46-L48) [session-sheet](#session-sheet)
- [49-50](../app/frontend/templates/base.html#L49-L50) [start-request](#start-request)
- [51-53](../app/frontend/templates/base.html#L51-L53) [page-frame](#page-frame)
- [54-56](../app/frontend/templates/base.html#L54-L56) [availability](#availability)
- [57-58](../app/frontend/templates/base.html#L57-L58) [theme](#theme)

### `templates/components/anatomy_card.html`

Referenced by [exercises/_preview.html:90](../app/frontend/templates/exercises/_preview.html#L90), [sessions/_exercise.html:206](../app/frontend/templates/sessions/_exercise.html#L206), [workouts/_muscles.html:5](../app/frontend/templates/workouts/_muscles.html#L5), [workouts/_preview_muscles.html:21](../app/frontend/templates/workouts/_preview_muscles.html#L21)

- [1-8](../app/frontend/templates/components/anatomy_card.html#L1-L8) [anatomy](#anatomy)

### `templates/components/anatomy_map.html`

Referenced by [components/anatomy_card.html:6](../app/frontend/templates/components/anatomy_card.html#L6), [components/catalog_card.html:17](../app/frontend/templates/components/catalog_card.html#L17), [components/draft_picker.html:66](../app/frontend/templates/components/draft_picker.html#L66), [components/exercise_editor.html:34](../app/frontend/templates/components/exercise_editor.html#L34), [components/exercise_editor.html:147](../app/frontend/templates/components/exercise_editor.html#L147), [sessions/_exercise.html:10](../app/frontend/templates/sessions/_exercise.html#L10), [workouts/_positions.html:97](../app/frontend/templates/workouts/_positions.html#L97)

- [1-23](../app/frontend/templates/components/anatomy_map.html#L1-L23) [anatomy](#anatomy)
- [24-162](../app/frontend/templates/components/anatomy_map.html#L24-L162) [anatomy](#anatomy)

### `templates/components/bookmark.html`

Referenced by [components/catalog_card.html:196](../app/frontend/templates/components/catalog_card.html#L196), [components/catalog_card.html:202](../app/frontend/templates/components/catalog_card.html#L202), [components/preview_banner.html:11](../app/frontend/templates/components/preview_banner.html#L11), [exercises/_preview.html:98](../app/frontend/templates/exercises/_preview.html#L98), [programs/_preview_summary.html:3](../app/frontend/templates/programs/_preview_summary.html#L3)

- [1-11](../app/frontend/templates/components/bookmark.html#L1-L11) [preview-bookmark](#preview-bookmark)
- [12-23](../app/frontend/templates/components/bookmark.html#L12-L23) [bookmark-button](#bookmark-button)

### `templates/components/catalog_card.html`

Referenced by [components/discovery.html:116](../app/frontend/templates/components/discovery.html#L116), [components/library_cards.html:2](../app/frontend/templates/components/library_cards.html#L2), [components/library_cards.html:22](../app/frontend/templates/components/library_cards.html#L22), [components/library_cards.html:53](../app/frontend/templates/components/library_cards.html#L53), [components/library_cards.html:92](../app/frontend/templates/components/library_cards.html#L92), [components/preview_banner.html:2](../app/frontend/templates/components/preview_banner.html#L2), [components/publication.html:81](../app/frontend/templates/components/publication.html#L81), [programs/_preview_summary.html:1](../app/frontend/templates/programs/_preview_summary.html#L1), [progress/_controls.html:4](../app/frontend/templates/progress/_controls.html#L4), [workouts/_preview.html:4](../app/frontend/templates/workouts/_preview.html#L4)

- [1-4](../app/frontend/templates/components/catalog_card.html#L1-L4) [catalog-cover](#catalog-cover)
- [5-21](../app/frontend/templates/components/catalog_card.html#L5-L21) [exercise-art](#exercise-art)
- [22-33](../app/frontend/templates/components/catalog_card.html#L22-L33) [exercise-focus](#exercise-focus)
- [34-40](../app/frontend/templates/components/catalog_card.html#L34-L40) [exercise-facts](#exercise-facts)
- [41-44](../app/frontend/templates/components/catalog_card.html#L41-L44) [program-goals](#program-goals)
- [45-72](../app/frontend/templates/components/catalog_card.html#L45-L72) [program-facts](#program-facts)
- [73-89](../app/frontend/templates/components/catalog_card.html#L73-L89) [workout-label](#workout-label)
- [90-96](../app/frontend/templates/components/catalog_card.html#L90-L96) [workout-summary](#workout-summary)
- [97-134](../app/frontend/templates/components/catalog_card.html#L97-L134) [collection-tile](#collection-tile)
- [135-151](../app/frontend/templates/components/catalog_card.html#L135-L151) [published-tile](#published-tile)
- [152-200](../app/frontend/templates/components/catalog_card.html#L152-L200) [listing-card](#listing-card)
- [201-210](../app/frontend/templates/components/catalog_card.html#L201-L210) [remove-bookmark](#remove-bookmark)

### `templates/components/catalog_filters.html`

Referenced by [components/discovery.html:4](../app/frontend/templates/components/discovery.html#L4), [exercises/_filters.html:2](../app/frontend/templates/exercises/_filters.html#L2)

- [1-34](../app/frontend/templates/components/catalog_filters.html#L1-L34) [catalog-choice](#catalog-choice)
- [35-52](../app/frontend/templates/components/catalog_filters.html#L35-L52) [multi-filter](#multi-filter)

### `templates/components/choice_sheet.html`

Referenced by [_account.html:88](../app/frontend/templates/_account.html#L88), [components/create.html:4](../app/frontend/templates/components/create.html#L4), [components/input_dialog.html:2](../app/frontend/templates/components/input_dialog.html#L2), [components/resume.html:50](../app/frontend/templates/components/resume.html#L50), [exercises/_preview.html:124](../app/frontend/templates/exercises/_preview.html#L124), [home/_arrange.html:2](../app/frontend/templates/home/_arrange.html#L2), [home/_reminders.html:8](../app/frontend/templates/home/_reminders.html#L8), [home/_schedule.html:3](../app/frontend/templates/home/_schedule.html#L3), [home/_week.html:26](../app/frontend/templates/home/_week.html#L26), [programs/_preferences.html:10](../app/frontend/templates/programs/_preferences.html#L10), [programs/_runs.html:4](../app/frontend/templates/programs/_runs.html#L4), [programs/_runs.html:69](../app/frontend/templates/programs/_runs.html#L69), [progress/_controls.html:136](../app/frontend/templates/progress/_controls.html#L136), [sessions/detail.html:24](../app/frontend/templates/sessions/detail.html#L24), [workouts/_details.html:257](../app/frontend/templates/workouts/_details.html#L257), [workouts/_reminder.html:25](../app/frontend/templates/workouts/_reminder.html#L25)

- [1-28](../app/frontend/templates/components/choice_sheet.html#L1-L28) [sheet-heading](#sheet-heading)
- [29-80](../app/frontend/templates/components/choice_sheet.html#L29-L80) [confirmation](#confirmation)
- [81-89](../app/frontend/templates/components/choice_sheet.html#L81-L89) [reminder-dialog](#reminder-dialog)
- [90-100](../app/frontend/templates/components/choice_sheet.html#L90-L100) [action-label](#action-label)

### `templates/components/collections.html`

Referenced by [components/discovery.html:2](../app/frontend/templates/components/discovery.html#L2), [components/discovery.html:117](../app/frontend/templates/components/discovery.html#L117), [components/workout_editor.html:3](../app/frontend/templates/components/workout_editor.html#L3), [exercises/collection.html:5](../app/frontend/templates/exercises/collection.html#L5), [exercises/detail.html:7](../app/frontend/templates/exercises/detail.html#L7), [exercises/discover.html:4](../app/frontend/templates/exercises/discover.html#L4), [exercises/list.html:6](../app/frontend/templates/exercises/list.html#L6), [programs/_navigation.html:2](../app/frontend/templates/programs/_navigation.html#L2), [programs/detail.html:6](../app/frontend/templates/programs/detail.html#L6), [programs/discover.html:4](../app/frontend/templates/programs/discover.html#L4), [programs/list.html:6](../app/frontend/templates/programs/list.html#L6), [programs/preview.html:6](../app/frontend/templates/programs/preview.html#L6), [programs/published.html:5](../app/frontend/templates/programs/published.html#L5), [programs/saved.html:6](../app/frontend/templates/programs/saved.html#L6), [progress/_header.html:18](../app/frontend/templates/progress/_header.html#L18), [progress/_header.html:21](../app/frontend/templates/progress/_header.html#L21), [sessions/detail.html:15](../app/frontend/templates/sessions/detail.html#L15), [sessions/list.html:4](../app/frontend/templates/sessions/list.html#L4), [workouts/detail.html:13](../app/frontend/templates/workouts/detail.html#L13), [workouts/discover.html:4](../app/frontend/templates/workouts/discover.html#L4), [workouts/list.html:5](../app/frontend/templates/workouts/list.html#L5), [workouts/publication.html:8](../app/frontend/templates/workouts/publication.html#L8), [workouts/published.html:5](../app/frontend/templates/workouts/published.html#L5), [workouts/saved.html:5](../app/frontend/templates/workouts/saved.html#L5)

- [1-29](../app/frontend/templates/components/collections.html#L1-L29) [collection-tabs](#collection-tabs)
- [30-78](../app/frontend/templates/components/collections.html#L30-L78) [collection-heading](#collection-heading)
- [79-91](../app/frontend/templates/components/collections.html#L79-L91) [plan-breadcrumb](#plan-breadcrumb)
- [92-98](../app/frontend/templates/components/collections.html#L92-L98) [discover-navigation](#discover-navigation)
- [99-152](../app/frontend/templates/components/collections.html#L99-L152) [library-empty](#library-empty)
- [153-177](../app/frontend/templates/components/collections.html#L153-L177) [result-count](#result-count)
- [178-196](../app/frontend/templates/components/collections.html#L178-L196) [collection-search](#collection-search)
- [197-206](../app/frontend/templates/components/collections.html#L197-L206) [library-search](#library-search)

### `templates/components/create.html`

Referenced by [components/collections.html:46](../app/frontend/templates/components/collections.html#L46), [home/_dashboard.html:15](../app/frontend/templates/home/_dashboard.html#L15)

- [1-26](../app/frontend/templates/components/create.html#L1-L26) [create-menu](#create-menu)

### `templates/components/discovery.html`

Referenced by [exercises/discover.html:5](../app/frontend/templates/exercises/discover.html#L5), [programs/discover.html:5](../app/frontend/templates/programs/discover.html#L5), [workouts/discover.html:5](../app/frontend/templates/workouts/discover.html#L5)

- [1-94](../app/frontend/templates/components/discovery.html#L1-L94) [catalog-filters](#catalog-filters)
- [95-114](../app/frontend/templates/components/discovery.html#L95-L114) [catalog-scopes](#catalog-scopes)
- [115-129](../app/frontend/templates/components/discovery.html#L115-L129) [catalog-grid](#catalog-grid)

### `templates/components/draft_actions.html`

Referenced by [components/exercise_editor.html:181](../app/frontend/templates/components/exercise_editor.html#L181), [components/program_editor.html:33](../app/frontend/templates/components/program_editor.html#L33), [components/program_editor.html:64](../app/frontend/templates/components/program_editor.html#L64), [components/workout_editor.html:148](../app/frontend/templates/components/workout_editor.html#L148), [components/workout_editor.html:155](../app/frontend/templates/components/workout_editor.html#L155)

- [1-8](../app/frontend/templates/components/draft_actions.html#L1-L8) [draft-empty](#draft-empty)
- [9-62](../app/frontend/templates/components/draft_actions.html#L9-L62) [draft-items](#draft-items)
- [63-104](../app/frontend/templates/components/draft_actions.html#L63-L104) [draft-actions](#draft-actions)

### `templates/components/draft_picker.html`

Referenced by [programs/new.html:8](../app/frontend/templates/programs/new.html#L8), [workouts/new.html:11](../app/frontend/templates/workouts/new.html#L11)

- [1-72](../app/frontend/templates/components/draft_picker.html#L1-L72) [draft-picker](#draft-picker)

### `templates/components/editor_fields.html`

Referenced by [components/exercise_editor.html:182](../app/frontend/templates/components/exercise_editor.html#L182), [components/program_editor.html:12](../app/frontend/templates/components/program_editor.html#L12), [components/program_editor.html:88](../app/frontend/templates/components/program_editor.html#L88), [components/workout_editor.html:84](../app/frontend/templates/components/workout_editor.html#L84), [workouts/_role.html:1](../app/frontend/templates/workouts/_role.html#L1)

- [1-54](../app/frontend/templates/components/editor_fields.html#L1-L54) [recovery-fields](#recovery-fields)
- [55-74](../app/frontend/templates/components/editor_fields.html#L55-L74) [placement-fields](#placement-fields)
- [75-174](../app/frontend/templates/components/editor_fields.html#L75-L174) [exercise-classification](#exercise-classification)
- [175-222](../app/frontend/templates/components/editor_fields.html#L175-L222) [exercise-guidance](#exercise-guidance)
- [223-263](../app/frontend/templates/components/editor_fields.html#L223-L263) [copy-fields](#copy-fields)

### `templates/components/exercise_editor.html`

Referenced by [exercises/new.html:4](../app/frontend/templates/exercises/new.html#L4)

- [1-17](../app/frontend/templates/components/exercise_editor.html#L1-L17) [exercise-header](#exercise-header)
- [18-43](../app/frontend/templates/components/exercise_editor.html#L18-L43) [exercise-identity](#exercise-identity)
- [44-64](../app/frontend/templates/components/exercise_editor.html#L44-L64) [exercise-name](#exercise-name)
- [65-86](../app/frontend/templates/components/exercise_editor.html#L65-L86) [exercise-measurements](#exercise-measurements)
- [87-106](../app/frontend/templates/components/exercise_editor.html#L87-L106) [equipment-disclosure](#equipment-disclosure)
- [107-120](../app/frontend/templates/components/exercise_editor.html#L107-L120) [exercise-role-guide](#exercise-role-guide)
- [121-178](../app/frontend/templates/components/exercise_editor.html#L121-L178) [muscle-assignment](#muscle-assignment)
- [179-221](../app/frontend/templates/components/exercise_editor.html#L179-L221) [exercise-builder](#exercise-builder)

### `templates/components/forms.html`

Referenced by [_account.html:90](../app/frontend/templates/_account.html#L90), [_hold_preferences.html:3](../app/frontend/templates/_hold_preferences.html#L3), [_weight_step.html:3](../app/frontend/templates/_weight_step.html#L3), [components/choice_sheet.html:30](../app/frontend/templates/components/choice_sheet.html#L30), [components/collections.html:73](../app/frontend/templates/components/collections.html#L73), [components/draft_actions.html:65](../app/frontend/templates/components/draft_actions.html#L65), [components/editor_fields.html:34](../app/frontend/templates/components/editor_fields.html#L34), [components/editor_fields.html:76](../app/frontend/templates/components/editor_fields.html#L76), [components/exercise_editor.html:45](../app/frontend/templates/components/exercise_editor.html#L45), [components/exercise_editor.html:66](../app/frontend/templates/components/exercise_editor.html#L66), [components/exercise_editor.html:89](../app/frontend/templates/components/exercise_editor.html#L89), [components/exercise_editor.html:122](../app/frontend/templates/components/exercise_editor.html#L122), [components/exercise_editor.html:180](../app/frontend/templates/components/exercise_editor.html#L180), [components/input_dialog.html:3](../app/frontend/templates/components/input_dialog.html#L3), [components/preferences.html:2](../app/frontend/templates/components/preferences.html#L2), [components/preferences.html:36](../app/frontend/templates/components/preferences.html#L36), [components/preview_sheet.html:72](../app/frontend/templates/components/preview_sheet.html#L72), [components/program_editor.html:62](../app/frontend/templates/components/program_editor.html#L62), [components/publication.html:14](../app/frontend/templates/components/publication.html#L14), [components/publication.html:24](../app/frontend/templates/components/publication.html#L24), [components/publication.html:158](../app/frontend/templates/components/publication.html#L158), [components/schedule.html:3](../app/frontend/templates/components/schedule.html#L3), [components/schedule.html:44](../app/frontend/templates/components/schedule.html#L44), [components/workout_editor.html:146](../app/frontend/templates/components/workout_editor.html#L146), [exercises/_management.html:14](../app/frontend/templates/exercises/_management.html#L14), [exercises/_management.html:54](../app/frontend/templates/exercises/_management.html#L54), [home/_reminders.html:7](../app/frontend/templates/home/_reminders.html#L7), [home/_reminders.html:98](../app/frontend/templates/home/_reminders.html#L98), [home/_schedule.html:2](../app/frontend/templates/home/_schedule.html#L2), [home/_workout_row.html:69](../app/frontend/templates/home/_workout_row.html#L69), [programs/_comparison.html:2](../app/frontend/templates/programs/_comparison.html#L2), [programs/_details.html:2](../app/frontend/templates/programs/_details.html#L2), [programs/_details.html:38](../app/frontend/templates/programs/_details.html#L38), [programs/_follow_actions.html:20](../app/frontend/templates/programs/_follow_actions.html#L20), [programs/_preferences.html:2](../app/frontend/templates/programs/_preferences.html#L2), [programs/_publication.html:50](../app/frontend/templates/programs/_publication.html#L50), [programs/restart_options.html:72](../app/frontend/templates/programs/restart_options.html#L72), [progress/_controls_script.html:1](../app/frontend/templates/progress/_controls_script.html#L1), [progress/_controls_script.html:7](../app/frontend/templates/progress/_controls_script.html#L7), [progress/_filters.html:3](../app/frontend/templates/progress/_filters.html#L3), [sessions/_cardio.html:75](../app/frontend/templates/sessions/_cardio.html#L75), [sessions/_cardio.html:169](../app/frontend/templates/sessions/_cardio.html#L169), [sessions/_cardio.html:246](../app/frontend/templates/sessions/_cardio.html#L246), [sessions/_options.html:79](../app/frontend/templates/sessions/_options.html#L79), [sessions/_review.html:76](../app/frontend/templates/sessions/_review.html#L76), [sessions/_visit.html:2](../app/frontend/templates/sessions/_visit.html#L2), [sessions/active.html:88](../app/frontend/templates/sessions/active.html#L88), [settings.html:19](../app/frontend/templates/settings.html#L19), [workouts/_details.html:40](../app/frontend/templates/workouts/_details.html#L40), [workouts/_details.html:72](../app/frontend/templates/workouts/_details.html#L72), [workouts/_details.html:110](../app/frontend/templates/workouts/_details.html#L110), [workouts/_positions.html:172](../app/frontend/templates/workouts/_positions.html#L172), [workouts/_positions.html:264](../app/frontend/templates/workouts/_positions.html#L264), [workouts/_prescribe.html:2](../app/frontend/templates/workouts/_prescribe.html#L2), [workouts/_prescribe.html:49](../app/frontend/templates/workouts/_prescribe.html#L49), [workouts/_reminder.html:27](../app/frontend/templates/workouts/_reminder.html#L27), [workouts/_settings.html:17](../app/frontend/templates/workouts/_settings.html#L17), [workouts/next_targets.html:102](../app/frontend/templates/workouts/next_targets.html#L102), [workouts/next_targets.html:195](../app/frontend/templates/workouts/next_targets.html#L195), [workouts/review.html:82](../app/frontend/templates/workouts/review.html#L82)

- [1-26](../app/frontend/templates/components/forms.html#L1-L26) [action](#action)
- [27-49](../app/frontend/templates/components/forms.html#L27-L49) [feedback](#feedback)
- [50-86](../app/frontend/templates/components/forms.html#L50-L86) [select-field](#select-field)
- [87-96](../app/frontend/templates/components/forms.html#L87-L96) [select-form](#select-form)
- [97-138](../app/frontend/templates/components/forms.html#L97-L138) [entry-field](#entry-field)
- [139-155](../app/frontend/templates/components/forms.html#L139-L155) [program-basics](#program-basics)
- [156-173](../app/frontend/templates/components/forms.html#L156-L173) [choice-group](#choice-group)
- [174-184](../app/frontend/templates/components/forms.html#L174-L184) [workout-basics](#workout-basics)

### `templates/components/icon.html`

Referenced by [_account.html:2](../app/frontend/templates/_account.html#L2), [_account.html:23](../app/frontend/templates/_account.html#L23), [_account.html:59](../app/frontend/templates/_account.html#L59), [base.html:2](../app/frontend/templates/base.html#L2), [components/bookmark.html:13](../app/frontend/templates/components/bookmark.html#L13), [components/catalog_card.html:6](../app/frontend/templates/components/catalog_card.html#L6), [components/catalog_card.html:98](../app/frontend/templates/components/catalog_card.html#L98), [components/catalog_card.html:153](../app/frontend/templates/components/catalog_card.html#L153), [components/catalog_filters.html:37](../app/frontend/templates/components/catalog_filters.html#L37), [components/choice_sheet.html:2](../app/frontend/templates/components/choice_sheet.html#L2), [components/choice_sheet.html:91](../app/frontend/templates/components/choice_sheet.html#L91), [components/collections.html:31](../app/frontend/templates/components/collections.html#L31), [components/collections.html:100](../app/frontend/templates/components/collections.html#L100), [components/collections.html:154](../app/frontend/templates/components/collections.html#L154), [components/collections.html:179](../app/frontend/templates/components/collections.html#L179), [components/create.html:3](../app/frontend/templates/components/create.html#L3), [components/discovery.html:3](../app/frontend/templates/components/discovery.html#L3), [components/draft_actions.html:2](../app/frontend/templates/components/draft_actions.html#L2), [components/draft_actions.html:10](../app/frontend/templates/components/draft_actions.html#L10), [components/draft_actions.html:64](../app/frontend/templates/components/draft_actions.html#L64), [components/draft_picker.html:3](../app/frontend/templates/components/draft_picker.html#L3), [components/exercise_editor.html:2](../app/frontend/templates/components/exercise_editor.html#L2), [components/exercise_editor.html:19](../app/frontend/templates/components/exercise_editor.html#L19), [components/exercise_editor.html:88](../app/frontend/templates/components/exercise_editor.html#L88), [components/forms.html:2](../app/frontend/templates/components/forms.html#L2), [components/library_cards.html:91](../app/frontend/templates/components/library_cards.html#L91), [components/picker.html:8](../app/frontend/templates/components/picker.html#L8), [components/picker.html:52](../app/frontend/templates/components/picker.html#L52), [components/picker.html:75](../app/frontend/templates/components/picker.html#L75), [components/picker.html:91](../app/frontend/templates/components/picker.html#L91), [components/preview_banner.html:20](../app/frontend/templates/components/preview_banner.html#L20), [components/preview_sheet.html:2](../app/frontend/templates/components/preview_sheet.html#L2), [components/private_exercises.html:2](../app/frontend/templates/components/private_exercises.html#L2), [components/private_exercises.html:43](../app/frontend/templates/components/private_exercises.html#L43), [components/program_editor.html:2](../app/frontend/templates/components/program_editor.html#L2), [components/program_editor.html:74](../app/frontend/templates/components/program_editor.html#L74), [components/publication.html:2](../app/frontend/templates/components/publication.html#L2), [components/publication.html:68](../app/frontend/templates/components/publication.html#L68), [components/publication.html:80](../app/frontend/templates/components/publication.html#L80), [components/resume.html:11](../app/frontend/templates/components/resume.html#L11), [components/schedule.html:2](../app/frontend/templates/components/schedule.html#L2), [components/schedule.html:43](../app/frontend/templates/components/schedule.html#L43), [components/schedule.html:56](../app/frontend/templates/components/schedule.html#L56), [components/shell.html:22](../app/frontend/templates/components/shell.html#L22), [components/template_picker.html:2](../app/frontend/templates/components/template_picker.html#L2), [components/ui.html:2](../app/frontend/templates/components/ui.html#L2), [components/ui.html:17](../app/frontend/templates/components/ui.html#L17), [components/workout_editor.html:2](../app/frontend/templates/components/workout_editor.html#L2), [components/workout_editor.html:26](../app/frontend/templates/components/workout_editor.html#L26), [components/workout_editor.html:44](../app/frontend/templates/components/workout_editor.html#L44), [components/workout_editor.html:72](../app/frontend/templates/components/workout_editor.html#L72), [components/workout_editor.html:169](../app/frontend/templates/components/workout_editor.html#L169), [error.html:27](../app/frontend/templates/error.html#L27), [exercises/_management.html:13](../app/frontend/templates/exercises/_management.html#L13), [exercises/_management.html:53](../app/frontend/templates/exercises/_management.html#L53), [exercises/_pagination.html:2](../app/frontend/templates/exercises/_pagination.html#L2), [exercises/_preview.html:2](../app/frontend/templates/exercises/_preview.html#L2), [exercises/_preview.html:70](../app/frontend/templates/exercises/_preview.html#L70), [exercises/_preview.html:96](../app/frontend/templates/exercises/_preview.html#L96), [exercises/_preview.html:123](../app/frontend/templates/exercises/_preview.html#L123), [exercises/_publication.html:3](../app/frontend/templates/exercises/_publication.html#L3), [exercises/_source.html:12](../app/frontend/templates/exercises/_source.html#L12), [exercises/_source.html:33](../app/frontend/templates/exercises/_source.html#L33), [home/_dashboard.html:39](../app/frontend/templates/home/_dashboard.html#L39), [home/_dashboard.html:91](../app/frontend/templates/home/_dashboard.html#L91), [home/_program.html:2](../app/frontend/templates/home/_program.html#L2), [home/_program.html:13](../app/frontend/templates/home/_program.html#L13), [home/_recent.html:1](../app/frontend/templates/home/_recent.html#L1), [home/_reminders.html:2](../app/frontend/templates/home/_reminders.html#L2), [home/_reminders.html:6](../app/frontend/templates/home/_reminders.html#L6), [home/_reminders.html:97](../app/frontend/templates/home/_reminders.html#L97), [home/_reminders.html:112](../app/frontend/templates/home/_reminders.html#L112), [home/_reminders.html:153](../app/frontend/templates/home/_reminders.html#L153), [home/_rest.html:1](../app/frontend/templates/home/_rest.html#L1), [home/_suggestions.html:37](../app/frontend/templates/home/_suggestions.html#L37), [home/_training.html:1](../app/frontend/templates/home/_training.html#L1), [home/_week.html:25](../app/frontend/templates/home/_week.html#L25), [home/_week.html:58](../app/frontend/templates/home/_week.html#L58), [home/_workout_row.html:1](../app/frontend/templates/home/_workout_row.html#L1), [programs/_details.html:14](../app/frontend/templates/programs/_details.html#L14), [programs/_details.html:37](../app/frontend/templates/programs/_details.html#L37), [programs/_details.html:98](../app/frontend/templates/programs/_details.html#L98), [programs/_details.html:118](../app/frontend/templates/programs/_details.html#L118), [programs/_details.html:127](../app/frontend/templates/programs/_details.html#L127), [programs/_details.html:148](../app/frontend/templates/programs/_details.html#L148), [programs/_details.html:217](../app/frontend/templates/programs/_details.html#L217), [programs/_details.html:286](../app/frontend/templates/programs/_details.html#L286), [programs/_follow_actions.html:1](../app/frontend/templates/programs/_follow_actions.html#L1), [programs/_pause.html:1](../app/frontend/templates/programs/_pause.html#L1), [programs/_preview.html:2](../app/frontend/templates/programs/_preview.html#L2), [programs/_preview.html:59](../app/frontend/templates/programs/_preview.html#L59), [programs/_preview_workouts.html:1](../app/frontend/templates/programs/_preview_workouts.html#L1), [programs/_rest_preview.html:1](../app/frontend/templates/programs/_rest_preview.html#L1), [programs/_run.html:1](../app/frontend/templates/programs/_run.html#L1), [programs/_runs.html:2](../app/frontend/templates/programs/_runs.html#L2), [programs/_unavailable.html:2](../app/frontend/templates/programs/_unavailable.html#L2), [programs/saved.html:4](../app/frontend/templates/programs/saved.html#L4), [progress/_calendar.html:1](../app/frontend/templates/progress/_calendar.html#L1), [progress/_controls.html:1](../app/frontend/templates/progress/_controls.html#L1), [progress/_efforts.html:11](../app/frontend/templates/progress/_efforts.html#L11), [progress/_exercise.html:1](../app/frontend/templates/progress/_exercise.html#L1), [progress/_header.html:3](../app/frontend/templates/progress/_header.html#L3), [progress/_highlights.html:1](../app/frontend/templates/progress/_highlights.html#L1), [progress/_history.html:1](../app/frontend/templates/progress/_history.html#L1), [progress/_metrics.html:1](../app/frontend/templates/progress/_metrics.html#L1), [progress/_overview.html:3](../app/frontend/templates/progress/_overview.html#L3), [progress/_programs.html:1](../app/frontend/templates/progress/_programs.html#L1), [progress/_workouts.html:1](../app/frontend/templates/progress/_workouts.html#L1), [sessions/_cardio.html:76](../app/frontend/templates/sessions/_cardio.html#L76), [sessions/_cardio.html:170](../app/frontend/templates/sessions/_cardio.html#L170), [sessions/_cardio.html:247](../app/frontend/templates/sessions/_cardio.html#L247), [sessions/_cardio.html:283](../app/frontend/templates/sessions/_cardio.html#L283), [sessions/_cardio.html:296](../app/frontend/templates/sessions/_cardio.html#L296), [sessions/_exercise.html:2](../app/frontend/templates/sessions/_exercise.html#L2), [sessions/_history.html:2](../app/frontend/templates/sessions/_history.html#L2), [sessions/_history.html:32](../app/frontend/templates/sessions/_history.html#L32), [sessions/_history.html:73](../app/frontend/templates/sessions/_history.html#L73), [sessions/_navigation.html:2](../app/frontend/templates/sessions/_navigation.html#L2), [sessions/_navigation.html:26](../app/frontend/templates/sessions/_navigation.html#L26), [sessions/_navigation.html:41](../app/frontend/templates/sessions/_navigation.html#L41), [sessions/_navigation.html:47](../app/frontend/templates/sessions/_navigation.html#L47), [sessions/_navigation.html:58](../app/frontend/templates/sessions/_navigation.html#L58), [sessions/_navigation.html:82](../app/frontend/templates/sessions/_navigation.html#L82), [sessions/_navigation.html:86](../app/frontend/templates/sessions/_navigation.html#L86), [sessions/_navigation.html:92](../app/frontend/templates/sessions/_navigation.html#L92), [sessions/_navigation.html:101](../app/frontend/templates/sessions/_navigation.html#L101), [sessions/_options.html:2](../app/frontend/templates/sessions/_options.html#L2), [sessions/_report.html:2](../app/frontend/templates/sessions/_report.html#L2), [sessions/_report.html:61](../app/frontend/templates/sessions/_report.html#L61), [sessions/_report.html:88](../app/frontend/templates/sessions/_report.html#L88), [sessions/_report.html:126](../app/frontend/templates/sessions/_report.html#L126), [sessions/_report.html:164](../app/frontend/templates/sessions/_report.html#L164), [sessions/_report.html:201](../app/frontend/templates/sessions/_report.html#L201), [sessions/_report.html:244](../app/frontend/templates/sessions/_report.html#L244), [sessions/_report.html:249](../app/frontend/templates/sessions/_report.html#L249), [sessions/_results.html:2](../app/frontend/templates/sessions/_results.html#L2), [sessions/_results.html:55](../app/frontend/templates/sessions/_results.html#L55), [sessions/_results.html:71](../app/frontend/templates/sessions/_results.html#L71), [sessions/_results.html:175](../app/frontend/templates/sessions/_results.html#L175), [sessions/_review.html:17](../app/frontend/templates/sessions/_review.html#L17), [sessions/_review.html:28](../app/frontend/templates/sessions/_review.html#L28), [sessions/_review.html:45](../app/frontend/templates/sessions/_review.html#L45), [sessions/_review.html:52](../app/frontend/templates/sessions/_review.html#L52), [sessions/_review.html:77](../app/frontend/templates/sessions/_review.html#L77), [sessions/_row.html:1](../app/frontend/templates/sessions/_row.html#L1), [sessions/_sets.html:1](../app/frontend/templates/sessions/_sets.html#L1), [sessions/_sheet.html:2](../app/frontend/templates/sessions/_sheet.html#L2), [sessions/_training.html:2](../app/frontend/templates/sessions/_training.html#L2), [sessions/_visit.html:3](../app/frontend/templates/sessions/_visit.html#L3), [sessions/start_conflict.html:9](../app/frontend/templates/sessions/start_conflict.html#L9), [workouts/_details.html:2](../app/frontend/templates/workouts/_details.html#L2), [workouts/_details.html:41](../app/frontend/templates/workouts/_details.html#L41), [workouts/_details.html:73](../app/frontend/templates/workouts/_details.html#L73), [workouts/_details.html:111](../app/frontend/templates/workouts/_details.html#L111), [workouts/_details.html:170](../app/frontend/templates/workouts/_details.html#L170), [workouts/_details.html:223](../app/frontend/templates/workouts/_details.html#L223), [workouts/_details.html:245](../app/frontend/templates/workouts/_details.html#L245), [workouts/_details.html:256](../app/frontend/templates/workouts/_details.html#L256), [workouts/_muscles.html:2](../app/frontend/templates/workouts/_muscles.html#L2), [workouts/_positions.html:2](../app/frontend/templates/workouts/_positions.html#L2), [workouts/_positions.html:84](../app/frontend/templates/workouts/_positions.html#L84), [workouts/_positions.html:117](../app/frontend/templates/workouts/_positions.html#L117), [workouts/_positions.html:173](../app/frontend/templates/workouts/_positions.html#L173), [workouts/_positions.html:235](../app/frontend/templates/workouts/_positions.html#L235), [workouts/_positions.html:265](../app/frontend/templates/workouts/_positions.html#L265), [workouts/_prescribe.html:48](../app/frontend/templates/workouts/_prescribe.html#L48), [workouts/_prescribe.html:176](../app/frontend/templates/workouts/_prescribe.html#L176), [workouts/_preview.html:2](../app/frontend/templates/workouts/_preview.html#L2), [workouts/_preview.html:35](../app/frontend/templates/workouts/_preview.html#L35), [workouts/_preview.html:64](../app/frontend/templates/workouts/_preview.html#L64), [workouts/_preview_muscles.html:1](../app/frontend/templates/workouts/_preview_muscles.html#L1), [workouts/_preview_position.html:1](../app/frontend/templates/workouts/_preview_position.html#L1), [workouts/_publication.html:43](../app/frontend/templates/workouts/_publication.html#L43), [workouts/_settings.html:18](../app/frontend/templates/workouts/_settings.html#L18), [workouts/next_targets.html:14](../app/frontend/templates/workouts/next_targets.html#L14), [workouts/next_targets.html:101](../app/frontend/templates/workouts/next_targets.html#L101), [workouts/next_targets.html:139](../app/frontend/templates/workouts/next_targets.html#L139), [workouts/next_targets.html:159](../app/frontend/templates/workouts/next_targets.html#L159), [workouts/next_targets.html:194](../app/frontend/templates/workouts/next_targets.html#L194), [workouts/review.html:83](../app/frontend/templates/workouts/review.html#L83)

- [1-60](../app/frontend/templates/components/icon.html#L1-L60) [icon](#icon)
- [61-76](../app/frontend/templates/components/icon.html#L61-L76) [icon](#icon)

### `templates/components/input_dialog.html`

Referenced by [programs/_preferences.html:105](../app/frontend/templates/programs/_preferences.html#L105)

- [1-25](../app/frontend/templates/components/input_dialog.html#L1-L25) [input-dialog](#input-dialog)

### `templates/components/library_cards.html`

Referenced by [components/discovery.html:127](../app/frontend/templates/components/discovery.html#L127), [components/preview_sheet.html:66](../app/frontend/templates/components/preview_sheet.html#L66), [exercises/collection.html:4](../app/frontend/templates/exercises/collection.html#L4), [exercises/list.html:5](../app/frontend/templates/exercises/list.html#L5), [programs/list.html:5](../app/frontend/templates/programs/list.html#L5), [programs/new.html:12](../app/frontend/templates/programs/new.html#L12), [programs/published.html:6](../app/frontend/templates/programs/published.html#L6), [programs/saved.html:5](../app/frontend/templates/programs/saved.html#L5), [programs/saved.html:21](../app/frontend/templates/programs/saved.html#L21), [workouts/list.html:4](../app/frontend/templates/workouts/list.html#L4), [workouts/new.html:17](../app/frontend/templates/workouts/new.html#L17), [workouts/published.html:6](../app/frontend/templates/workouts/published.html#L6), [workouts/saved.html:4](../app/frontend/templates/workouts/saved.html#L4)

- [1-20](../app/frontend/templates/components/library_cards.html#L1-L20) [saved-grid](#saved-grid)
- [21-51](../app/frontend/templates/components/library_cards.html#L21-L51) [personal-grid](#personal-grid)
- [52-89](../app/frontend/templates/components/library_cards.html#L52-L89) [personal-program-card](#personal-program-card)
- [90-115](../app/frontend/templates/components/library_cards.html#L90-L115) [published-exercises](#published-exercises)
- [116-123](../app/frontend/templates/components/library_cards.html#L116-L123) [clear-exercise-filters](#clear-exercise-filters)
- [124-126](../app/frontend/templates/components/library_cards.html#L124-L126) [preview-host](#preview-host)

### `templates/components/picker.html`

Referenced by [components/draft_picker.html:2](../app/frontend/templates/components/draft_picker.html#L2), [components/template_picker.html:12](../app/frontend/templates/components/template_picker.html#L12), [programs/_template.html:2](../app/frontend/templates/programs/_template.html#L2), [workouts/_template.html:2](../app/frontend/templates/workouts/_template.html#L2)

- [1-6](../app/frontend/templates/components/picker.html#L1-L6) [workout-metrics](#workout-metrics)
- [7-50](../app/frontend/templates/components/picker.html#L7-L50) [picker-result](#picker-result)
- [51-73](../app/frontend/templates/components/picker.html#L51-L73) [picker-heading](#picker-heading)
- [74-89](../app/frontend/templates/components/picker.html#L74-L89) [picker-search](#picker-search)
- [90-98](../app/frontend/templates/components/picker.html#L90-L98) [template-actions](#template-actions)

### `templates/components/preferences.html`

Referenced by [_account.html:89](../app/frontend/templates/_account.html#L89), [_hold_preferences.html:2](../app/frontend/templates/_hold_preferences.html#L2), [_weight_step.html:2](../app/frontend/templates/_weight_step.html#L2), [settings.html:9](../app/frontend/templates/settings.html#L9)

- [1-34](../app/frontend/templates/components/preferences.html#L1-L34) [preference-fields](#preference-fields)
- [35-51](../app/frontend/templates/components/preferences.html#L35-L51) [weekly-goal](#weekly-goal)

### `templates/components/preview.html`

Referenced by [components/library_cards.html:125](../app/frontend/templates/components/library_cards.html#L125), [workouts/_details.html:287](../app/frontend/templates/workouts/_details.html#L287)

- [1-2](../app/frontend/templates/components/preview.html#L1-L2) [preview-dialog](#preview-dialog)

### `templates/components/preview_banner.html`

Referenced by [exercises/_preview.html:97](../app/frontend/templates/exercises/_preview.html#L97), [programs/_preview_summary.html:2](../app/frontend/templates/programs/_preview_summary.html#L2), [workouts/_preview.html:3](../app/frontend/templates/workouts/_preview.html#L3)

- [1-18](../app/frontend/templates/components/preview_banner.html#L1-L18) [preview-banner](#preview-banner)
- [19-49](../app/frontend/templates/components/preview_banner.html#L19-L49) [preview-credit](#preview-credit)

### `templates/components/preview_sheet.html`

Referenced by [exercises/detail.html:20](../app/frontend/templates/exercises/detail.html#L20), [programs/preview.html:10](../app/frontend/templates/programs/preview.html#L10), [workouts/publication.html:12](../app/frontend/templates/workouts/publication.html#L12)

- [1-69](../app/frontend/templates/components/preview_sheet.html#L1-L69) [preview-sheet](#preview-sheet)
- [70-83](../app/frontend/templates/components/preview_sheet.html#L70-L83) [preview-return](#preview-return)

### `templates/components/preview_title.html`

Referenced by [components/preview_banner.html:3](../app/frontend/templates/components/preview_banner.html#L3), [components/preview_sheet.html:3](../app/frontend/templates/components/preview_sheet.html#L3)

- [1-14](../app/frontend/templates/components/preview_title.html#L1-L14) [preview-title](#preview-title)

### `templates/components/private_exercises.html`

Referenced by [programs/private_exercises.html:6](../app/frontend/templates/programs/private_exercises.html#L6)

- [1-40](../app/frontend/templates/components/private_exercises.html#L1-L40) [exercise-consent](#exercise-consent)
- [41-64](../app/frontend/templates/components/private_exercises.html#L41-L64) [exercise-replacements](#exercise-replacements)
- [65-80](../app/frontend/templates/components/private_exercises.html#L65-L80) [private-decisions](#private-decisions)

### `templates/components/program_editor.html`

Referenced by [programs/new.html:4](../app/frontend/templates/programs/new.html#L4)

- [1-31](../app/frontend/templates/components/program_editor.html#L1-L31) [weekly-schedule](#weekly-schedule)
- [32-71](../app/frontend/templates/components/program_editor.html#L32-L71) [program-form](#program-form)
- [72-104](../app/frontend/templates/components/program_editor.html#L72-L104) [placement-template](#placement-template)
- [105-109](../app/frontend/templates/components/program_editor.html#L105-L109) [nested-workout](#nested-workout)

### `templates/components/publication.html`

Referenced by [components/private_exercises.html:3](../app/frontend/templates/components/private_exercises.html#L3), [exercises/_preview.html:114](../app/frontend/templates/exercises/_preview.html#L114), [exercises/_publication.html:2](../app/frontend/templates/exercises/_publication.html#L2), [exercises/_publication.html:40](../app/frontend/templates/exercises/_publication.html#L40), [programs/_preview.html:5](../app/frontend/templates/programs/_preview.html#L5), [programs/_preview.html:31](../app/frontend/templates/programs/_preview.html#L31), [programs/_publication.html:2](../app/frontend/templates/programs/_publication.html#L2), [programs/_publication.html:112](../app/frontend/templates/programs/_publication.html#L112), [programs/private_exercises.html:5](../app/frontend/templates/programs/private_exercises.html#L5), [programs/publish.html:5](../app/frontend/templates/programs/publish.html#L5), [programs/published.html:7](../app/frontend/templates/programs/published.html#L7), [workouts/_preview.html:29](../app/frontend/templates/workouts/_preview.html#L29), [workouts/_publication.html:8](../app/frontend/templates/workouts/_publication.html#L8), [workouts/_publication.html:44](../app/frontend/templates/workouts/_publication.html#L44), [workouts/_publication.html:68](../app/frontend/templates/workouts/_publication.html#L68), [workouts/_publication_info.html:4](../app/frontend/templates/workouts/_publication_info.html#L4), [workouts/published.html:7](../app/frontend/templates/workouts/published.html#L7)

- [1-11](../app/frontend/templates/components/publication.html#L1-L11) [publication-heading](#publication-heading)
- [12-20](../app/frontend/templates/components/publication.html#L12-L20) [publication-actions](#publication-actions)
- [21-65](../app/frontend/templates/components/publication.html#L21-L65) [private-report](#private-report)
- [66-77](../app/frontend/templates/components/publication.html#L66-L77) [withdraw-listing](#withdraw-listing)
- [78-132](../app/frontend/templates/components/publication.html#L78-L132) [published-plans](#published-plans)
- [133-162](../app/frontend/templates/components/publication.html#L133-L162) [public-author](#public-author)
- [163-166](../app/frontend/templates/components/publication.html#L163-L166) [variation-credit](#variation-credit)
- [167-175](../app/frontend/templates/components/publication.html#L167-L175) [exercise-releases](#exercise-releases)
- [176-186](../app/frontend/templates/components/publication.html#L176-L186) [publication-proof](#publication-proof)

### `templates/components/resume.html`

Referenced by [base.html:3](../app/frontend/templates/base.html#L3), [base.html:44](../app/frontend/templates/base.html#L44), [home/_suggestions.html:2](../app/frontend/templates/home/_suggestions.html#L2), [sessions/start_conflict.html:10](../app/frontend/templates/sessions/start_conflict.html#L10)

- [1-9](../app/frontend/templates/components/resume.html#L1-L9) [elapsed-time](#elapsed-time)
- [10-40](../app/frontend/templates/components/resume.html#L10-L40) [resume-action](#resume-action)
- [41-48](../app/frontend/templates/components/resume.html#L41-L48) [resume-links](#resume-links)
- [49-71](../app/frontend/templates/components/resume.html#L49-L71) [availability](#availability)

### `templates/components/schedule.html`

Referenced by [home/_arrange.html:1](../app/frontend/templates/home/_arrange.html#L1), [home/_schedule.html:1](../app/frontend/templates/home/_schedule.html#L1), [home/_training.html:80](../app/frontend/templates/home/_training.html#L80), [home/_workout_row.html:88](../app/frontend/templates/home/_workout_row.html#L88), [programs/_preferences.html:112](../app/frontend/templates/programs/_preferences.html#L112), [workouts/_details.html:66](../app/frontend/templates/workouts/_details.html#L66), [workouts/_reminder.html:26](../app/frontend/templates/workouts/_reminder.html#L26), [workouts/detail.html:24](../app/frontend/templates/workouts/detail.html#L24)

- [1-9](../app/frontend/templates/components/schedule.html#L1-L9) [schedule-save](#schedule-save)
- [10-16](../app/frontend/templates/components/schedule.html#L10-L16) [schedule-controls](#schedule-controls)
- [17-41](../app/frontend/templates/components/schedule.html#L17-L41) [visit-order](#visit-order)
- [42-54](../app/frontend/templates/components/schedule.html#L42-L54) [visit-start](#visit-start)
- [55-70](../app/frontend/templates/components/schedule.html#L55-L70) [visit-trigger](#visit-trigger)

### `templates/components/shell.html`

Referenced by [base.html:33](../app/frontend/templates/base.html#L33), [components/collections.html:32](../app/frontend/templates/components/collections.html#L32), [components/collections.html:80](../app/frontend/templates/components/collections.html#L80), [components/preview_sheet.html:71](../app/frontend/templates/components/preview_sheet.html#L71), [error.html:28](../app/frontend/templates/error.html#L28), [exercises/_navigation.html:6](../app/frontend/templates/exercises/_navigation.html#L6), [home/dashboard.html:4](../app/frontend/templates/home/dashboard.html#L4), [home/landing.html:9](../app/frontend/templates/home/landing.html#L9), [programs/private_exercises.html:4](../app/frontend/templates/programs/private_exercises.html#L4), [programs/publish.html:4](../app/frontend/templates/programs/publish.html#L4), [settings.html:8](../app/frontend/templates/settings.html#L8), [workouts/_publication.html:2](../app/frontend/templates/workouts/_publication.html#L2)

- [1-20](../app/frontend/templates/components/shell.html#L1-L20) [site-header](#site-header)
- [21-28](../app/frontend/templates/components/shell.html#L21-L28) [sign-in](#sign-in)
- [29-47](../app/frontend/templates/components/shell.html#L29-L47) [breadcrumbs](#breadcrumbs)

### `templates/components/template_picker.html`

Referenced by [programs/new.html:9](../app/frontend/templates/programs/new.html#L9), [workouts/new.html:12](../app/frontend/templates/workouts/new.html#L12)

- [1-10](../app/frontend/templates/components/template_picker.html#L1-L10) [template-undo](#template-undo)
- [11-45](../app/frontend/templates/components/template_picker.html#L11-L45) [template-picker](#template-picker)

### `templates/components/ui.html`

Referenced by [base.html:1](../app/frontend/templates/base.html#L1), [components/catalog_filters.html:36](../app/frontend/templates/components/catalog_filters.html#L36), [components/exercise_editor.html:67](../app/frontend/templates/components/exercise_editor.html#L67), [components/shell.html:2](../app/frontend/templates/components/shell.html#L2), [exercises/_requirements.html:2](../app/frontend/templates/exercises/_requirements.html#L2), [home/landing.html:24](../app/frontend/templates/home/landing.html#L24), [programs/_publication.html:51](../app/frontend/templates/programs/_publication.html#L51), [workouts/_reminder.html:24](../app/frontend/templates/workouts/_reminder.html#L24)

- [1-15](../app/frontend/templates/components/ui.html#L1-L15) [main-navigation](#main-navigation)
- [16-24](../app/frontend/templates/components/ui.html#L16-L24) [benefit](#benefit)
- [25-40](../app/frontend/templates/components/ui.html#L25-L40) [checkbox](#checkbox)

### `templates/components/workout_editor.html`

Referenced by [components/program_editor.html:35](../app/frontend/templates/components/program_editor.html#L35), [components/program_editor.html:73](../app/frontend/templates/components/program_editor.html#L73), [workouts/new.html:7](../app/frontend/templates/workouts/new.html#L7)

- [1-24](../app/frontend/templates/components/workout_editor.html#L1-L24) [draft-heading](#draft-heading)
- [25-42](../app/frontend/templates/components/workout_editor.html#L25-L42) [draft-hero](#draft-hero)
- [43-70](../app/frontend/templates/components/workout_editor.html#L43-L70) [draft-order](#draft-order)
- [71-124](../app/frontend/templates/components/workout_editor.html#L71-L124) [assignment-sources](#assignment-sources)
- [125-153](../app/frontend/templates/components/workout_editor.html#L125-L153) [workout-form](#workout-form)
- [154-167](../app/frontend/templates/components/workout_editor.html#L154-L167) [workout-layout](#workout-layout)
- [168-180](../app/frontend/templates/components/workout_editor.html#L168-L180) [draft-symbols](#draft-symbols)

### `templates/error.html`

Referenced by [application.py:35](../app/application.py#L35), [routes/program.py:520](../app/routes/program.py#L520), [routes/program.py:464](../app/routes/program.py#L464)

- [1-6](../app/frontend/templates/error.html#L1-L6) [error-notice](#error-notice)
- [7-25](../app/frontend/templates/error.html#L7-L25) [error-notice](#error-notice)
- [26-69](../app/frontend/templates/error.html#L26-L69) [recovery-actions](#recovery-actions)

### `templates/exercises/_filters.html`

Referenced by [components/discovery.html:53](../app/frontend/templates/components/discovery.html#L53)

- [1-12](../app/frontend/templates/exercises/_filters.html#L1-L12) [exercise-filters](#exercise-filters)

### `templates/exercises/_management.html`

Referenced by [exercises/_preview.html:65](../app/frontend/templates/exercises/_preview.html#L65)

- [1-11](../app/frontend/templates/exercises/_management.html#L1-L11) [manage-exercise](#manage-exercise)
- [12-51](../app/frontend/templates/exercises/_management.html#L12-L51) [edit-exercise-details](#edit-exercise-details)
- [52-93](../app/frontend/templates/exercises/_management.html#L52-L93) [edit-exercise-equipment](#edit-exercise-equipment)

### `templates/exercises/_navigation.html`

Referenced by [components/exercise_editor.html:183](../app/frontend/templates/components/exercise_editor.html#L183), [exercises/detail.html:4](../app/frontend/templates/exercises/detail.html#L4), [exercises/detail.html:8](../app/frontend/templates/exercises/detail.html#L8), [exercises/discover.html:8](../app/frontend/templates/exercises/discover.html#L8), [exercises/list.html:7](../app/frontend/templates/exercises/list.html#L7), [exercises/new.html:5](../app/frontend/templates/exercises/new.html#L5), [exercises/publish.html:4](../app/frontend/templates/exercises/publish.html#L4)

- [1-19](../app/frontend/templates/exercises/_navigation.html#L1-L19) [exercise-trail](#exercise-trail)

### `templates/exercises/_pagination.html`

Referenced by [exercises/discover.html:9](../app/frontend/templates/exercises/discover.html#L9), [exercises/list.html:19](../app/frontend/templates/exercises/list.html#L19)

- [1-31](../app/frontend/templates/exercises/_pagination.html#L1-L31) [exercise-pages](#exercise-pages)

### `templates/exercises/_picker.html`

Referenced by [exercises/_selected.html:1](../app/frontend/templates/exercises/_selected.html#L1), [workouts/_prescribe.html:93](../app/frontend/templates/workouts/_prescribe.html#L93), [workouts/new.html:15](../app/frontend/templates/workouts/new.html#L15)

- [1-8](../app/frontend/templates/exercises/_picker.html#L1-L8) [private-editor](#private-editor)
- [9-15](../app/frontend/templates/exercises/_picker.html#L9-L15) [created-exercise](#created-exercise)

### `templates/exercises/_preview.html`

Referenced by [components/preview_sheet.html:7](../app/frontend/templates/components/preview_sheet.html#L7)

- [1-68](../app/frontend/templates/exercises/_preview.html#L1-L68) [exercise-factsheet](#exercise-factsheet)
- [69-94](../app/frontend/templates/exercises/_preview.html#L69-L94) [exercise-anatomy](#exercise-anatomy)
- [95-121](../app/frontend/templates/exercises/_preview.html#L95-L121) [exercise-author](#exercise-author)
- [122-184](../app/frontend/templates/exercises/_preview.html#L122-L184) [exercise-actions](#exercise-actions)

### `templates/exercises/_publication.html`

Referenced by [exercises/_management.html:8](../app/frontend/templates/exercises/_management.html#L8), [exercises/publish.html:5](../app/frontend/templates/exercises/publish.html#L5)

- [1-37](../app/frontend/templates/exercises/_publication.html#L1-L37) [exercise-publication](#exercise-publication)
- [38-58](../app/frontend/templates/exercises/_publication.html#L38-L58) [confirm-exercise](#confirm-exercise)

### `templates/exercises/_release.html`

Referenced by [components/publication.html:172](../app/frontend/templates/components/publication.html#L172), [exercises/_publication.html:43](../app/frontend/templates/exercises/_publication.html#L43)

- [1-60](../app/frontend/templates/exercises/_release.html#L1-L60) [exercise-release](#exercise-release)

### `templates/exercises/_requirements.html`

Referenced by [components/exercise_editor.html:90](../app/frontend/templates/components/exercise_editor.html#L90), [exercises/_management.html:85](../app/frontend/templates/exercises/_management.html#L85)

- [1-32](../app/frontend/templates/exercises/_requirements.html#L1-L32) [equipment-requirements](#equipment-requirements)

### `templates/exercises/_selected.html`

Referenced by [routes/exercises.py:523](../app/routes/exercises.py#L523)

- [1-2](../app/frontend/templates/exercises/_selected.html#L1-L2) [created-exercise](#created-exercise)

### `templates/exercises/_source.html`

Referenced by [components/private_exercises.html:44](../app/frontend/templates/components/private_exercises.html#L44), [progress/_controls.html:5](../app/frontend/templates/progress/_controls.html#L5), [progress/_exercise.html:4](../app/frontend/templates/progress/_exercise.html#L4), [progress/_highlights.html:2](../app/frontend/templates/progress/_highlights.html#L2), [sessions/_exercise.html:3](../app/frontend/templates/sessions/_exercise.html#L3), [sessions/_results.html:72](../app/frontend/templates/sessions/_results.html#L72), [workouts/_positions.html:85](../app/frontend/templates/workouts/_positions.html#L85), [workouts/_positions.html:266](../app/frontend/templates/workouts/_positions.html#L266), [workouts/review.html:21](../app/frontend/templates/workouts/review.html#L21)

- [1-4](../app/frontend/templates/exercises/_source.html#L1-L4) [exercise-label](#exercise-label)
- [5-10](../app/frontend/templates/exercises/_source.html#L5-L10) [private-label](#private-label)
- [11-31](../app/frontend/templates/exercises/_source.html#L11-L31) [reviewed-details](#reviewed-details)
- [32-46](../app/frontend/templates/exercises/_source.html#L32-L46) [exercise-link](#exercise-link)
- [47-51](../app/frontend/templates/exercises/_source.html#L47-L51) [session-exercise-link](#session-exercise-link)

### `templates/exercises/collection.html`

Referenced by [routes/exercises.py:248](../app/routes/exercises.py#L248)

- [1-7](../app/frontend/templates/exercises/collection.html#L1-L7) [library-navigation](#library-navigation)
- [8-9](../app/frontend/templates/exercises/collection.html#L8-L9) [library-search](#library-search)
- [10-11](../app/frontend/templates/exercises/collection.html#L10-L11) [published-exercises](#published-exercises)
- [12-13](../app/frontend/templates/exercises/collection.html#L12-L13) [saved-grid](#saved-grid)
- [14-15](../app/frontend/templates/exercises/collection.html#L14-L15) [library-empty](#library-empty)
- [16-17](../app/frontend/templates/exercises/collection.html#L16-L17) [preview-host](#preview-host)

### `templates/exercises/detail.html`

Referenced by [routes/exercises.py:437](../app/routes/exercises.py#L437)

- [1-19](../app/frontend/templates/exercises/detail.html#L1-L19) [collection-heading](#collection-heading)
- [20-22](../app/frontend/templates/exercises/detail.html#L20-L22) [preview-sheet](#preview-sheet)

### `templates/exercises/discover.html`

Referenced by [routes/exercises.py:144](../app/routes/exercises.py#L144)

- [1-10](../app/frontend/templates/exercises/discover.html#L1-L10) [discover-navigation](#discover-navigation)
- [11-11](../app/frontend/templates/exercises/discover.html#L11-L11) [catalog-filters](#catalog-filters)
- [12-12](../app/frontend/templates/exercises/discover.html#L12-L12) [result-count](#result-count)
- [13-13](../app/frontend/templates/exercises/discover.html#L13-L13) [catalog-grid](#catalog-grid)
- [14-15](../app/frontend/templates/exercises/discover.html#L14-L15) [exercise-pages](#exercise-pages)

### `templates/exercises/list.html`

Referenced by [routes/exercises.py:144](../app/routes/exercises.py#L144)

- [1-12](../app/frontend/templates/exercises/list.html#L1-L12) [library-navigation](#library-navigation)
- [13-14](../app/frontend/templates/exercises/list.html#L13-L14) [library-search](#library-search)
- [15-17](../app/frontend/templates/exercises/list.html#L15-L17) [clear-exercise-filters](#clear-exercise-filters)
- [18-19](../app/frontend/templates/exercises/list.html#L18-L19) [personal-grid](#personal-grid)
- [20-21](../app/frontend/templates/exercises/list.html#L20-L21) [exercise-pages](#exercise-pages)
- [22-24](../app/frontend/templates/exercises/list.html#L22-L24) [library-empty](#library-empty)

### `templates/exercises/new.html`

Referenced by [routes/exercises.py:217](../app/routes/exercises.py#L217), [routes/exercises.py:489](../app/routes/exercises.py#L489), [routes/exercises.py:506](../app/routes/exercises.py#L506)

- [1-6](../app/frontend/templates/exercises/new.html#L1-L6) [exercise-header](#exercise-header)
- [7-8](../app/frontend/templates/exercises/new.html#L7-L8) [exercise-builder](#exercise-builder)

### `templates/exercises/publish.html`

Referenced by [routes/exercises.py:625](../app/routes/exercises.py#L625)

- [1-6](../app/frontend/templates/exercises/publish.html#L1-L6) [exercise-trail](#exercise-trail)
- [7-8](../app/frontend/templates/exercises/publish.html#L7-L8) [confirm-exercise](#confirm-exercise)

### `templates/home/_arrange.html`

Referenced by [home/_training.html:78](../app/frontend/templates/home/_training.html#L78), [workouts/_details.html:32](../app/frontend/templates/workouts/_details.html#L32)

- [1-46](../app/frontend/templates/home/_arrange.html#L1-L46) [visit-planner](#visit-planner)

### `templates/home/_choices.html`

Referenced by [home/_training.html:64](../app/frontend/templates/home/_training.html#L64), [home/_training.html:67](../app/frontend/templates/home/_training.html#L67)

- [1-2](../app/frontend/templates/home/_choices.html#L1-L2) [program-header](#program-header)
- [3-4](../app/frontend/templates/home/_choices.html#L3-L4) [training-choices](#training-choices)
- [5-33](../app/frontend/templates/home/_choices.html#L5-L33) [training-week](#training-week)
- [34-48](../app/frontend/templates/home/_choices.html#L34-L48) [training-choices](#training-choices)
- [49-65](../app/frontend/templates/home/_choices.html#L49-L65) [other-training](#other-training)
- [66-78](../app/frontend/templates/home/_choices.html#L66-L78) [training-choices](#training-choices)
- [79-96](../app/frontend/templates/home/_choices.html#L79-L96) [training-links](#training-links)

### `templates/home/_dashboard.html`

Referenced by [home/dashboard.html:5](../app/frontend/templates/home/dashboard.html#L5)

- [1-12](../app/frontend/templates/home/_dashboard.html#L1-L12) [dashboard-heading](#dashboard-heading)
- [13-22](../app/frontend/templates/home/_dashboard.html#L13-L22) [training-counts](#training-counts)
- [23-37](../app/frontend/templates/home/_dashboard.html#L23-L37) [dashboard-columns](#dashboard-columns)
- [38-64](../app/frontend/templates/home/_dashboard.html#L38-L64) [activity-preview](#activity-preview)
- [65-89](../app/frontend/templates/home/_dashboard.html#L65-L89) [activity-bars](#activity-bars)
- [90-116](../app/frontend/templates/home/_dashboard.html#L90-L116) [discover-shortcuts](#discover-shortcuts)

### `templates/home/_program.html`

Referenced by [home/_choices.html:1](../app/frontend/templates/home/_choices.html#L1), [home/_training.html:46](../app/frontend/templates/home/_training.html#L46)

- [1-11](../app/frontend/templates/home/_program.html#L1-L11) [completed-today](#completed-today)
- [12-31](../app/frontend/templates/home/_program.html#L12-L31) [program-header](#program-header)

### `templates/home/_recent.html`

Referenced by [home/_dashboard.html:28](../app/frontend/templates/home/_dashboard.html#L28)

- [1-19](../app/frontend/templates/home/_recent.html#L1-L19) [recent-sessions](#recent-sessions)

### `templates/home/_reminders.html`

Referenced by [home/_training.html:76](../app/frontend/templates/home/_training.html#L76)

- [1-4](../app/frontend/templates/home/_reminders.html#L1-L4) [reminder-toggle](#reminder-toggle)
- [5-95](../app/frontend/templates/home/_reminders.html#L5-L95) [reminder-options](#reminder-options)
- [96-110](../app/frontend/templates/home/_reminders.html#L96-L110) [reminder-start](#reminder-start)
- [111-152](../app/frontend/templates/home/_reminders.html#L111-L152) [reminder-row](#reminder-row)
- [153-192](../app/frontend/templates/home/_reminders.html#L153-L192) [reminder-list](#reminder-list)

### `templates/home/_rest.html`

Referenced by [home/_choices.html:35](../app/frontend/templates/home/_choices.html#L35), [home/_workout_row.html:59](../app/frontend/templates/home/_workout_row.html#L59), [workouts/_details.html:33](../app/frontend/templates/workouts/_details.html#L33)

- [1-19](../app/frontend/templates/home/_rest.html#L1-L19) [rest-advice](#rest-advice)

### `templates/home/_schedule.html`

Referenced by [home/_choices.html:93](../app/frontend/templates/home/_choices.html#L93), [programs/_preferences.html:93](../app/frontend/templates/programs/_preferences.html#L93)

- [1-73](../app/frontend/templates/home/_schedule.html#L1-L73) [personal-schedule](#personal-schedule)

### `templates/home/_suggestions.html`

Referenced by [home/_dashboard.html:24](../app/frontend/templates/home/_dashboard.html#L24), [home/_training.html:2](../app/frontend/templates/home/_training.html#L2), [programs/current.html:7](../app/frontend/templates/programs/current.html#L7)

- [1-9](../app/frontend/templates/home/_suggestions.html#L1-L9) [training-suggestions](#training-suggestions)
- [10-35](../app/frontend/templates/home/_suggestions.html#L10-L35) [active-training](#active-training)
- [36-55](../app/frontend/templates/home/_suggestions.html#L36-L55) [choose-program](#choose-program)

### `templates/home/_training.html`

Referenced by [home/_suggestions.html:3](../app/frontend/templates/home/_suggestions.html#L3)

- [1-5](../app/frontend/templates/home/_training.html#L1-L5) [followed-programs](#followed-programs)
- [6-8](../app/frontend/templates/home/_training.html#L6-L8) [visit-handoff](#visit-handoff)
- [9-19](../app/frontend/templates/home/_training.html#L9-L19) [followed-programs](#followed-programs)
- [20-32](../app/frontend/templates/home/_training.html#L20-L32) [followed-programs](#followed-programs)
- [33-56](../app/frontend/templates/home/_training.html#L33-L56) [training-card](#training-card)
- [57-69](../app/frontend/templates/home/_training.html#L57-L69) [program-options](#program-options)
- [70-75](../app/frontend/templates/home/_training.html#L70-L75) [followed-programs](#followed-programs)
- [76-79](../app/frontend/templates/home/_training.html#L76-L79) [followed-programs](#followed-programs)
- [80-81](../app/frontend/templates/home/_training.html#L80-L81) [schedule-controls](#schedule-controls)

### `templates/home/_week.html`

Referenced by [home/_dashboard.html:31](../app/frontend/templates/home/_dashboard.html#L31)

- [1-23](../app/frontend/templates/home/_week.html#L1-L23) [goal-ring](#goal-ring)
- [24-57](../app/frontend/templates/home/_week.html#L24-L57) [training-day](#training-day)
- [58-70](../app/frontend/templates/home/_week.html#L58-L70) [week-summary](#week-summary)
- [71-102](../app/frontend/templates/home/_week.html#L71-L102) [week-picker](#week-picker)
- [103-116](../app/frontend/templates/home/_week.html#L103-L116) [week-summary](#week-summary)

### `templates/home/_workout_row.html`

Referenced by [home/_choices.html:43](../app/frontend/templates/home/_choices.html#L43), [home/_choices.html:61](../app/frontend/templates/home/_choices.html#L61), [home/_training.html:41](../app/frontend/templates/home/_training.html#L41), [home/_training.html:53](../app/frontend/templates/home/_training.html#L53)

- [1-26](../app/frontend/templates/home/_workout_row.html#L1-L26) [workout-suggestion](#workout-suggestion)
- [27-32](../app/frontend/templates/home/_workout_row.html#L27-L32) [training-title](#training-title)
- [33-61](../app/frontend/templates/home/_workout_row.html#L33-L61) [workout-suggestion](#workout-suggestion)
- [62-68](../app/frontend/templates/home/_workout_row.html#L62-L68) [workout-suggestion](#workout-suggestion)
- [69-83](../app/frontend/templates/home/_workout_row.html#L69-L83) [training-action](#training-action)
- [84-86](../app/frontend/templates/home/_workout_row.html#L84-L86) [training-preview](#training-preview)
- [87-89](../app/frontend/templates/home/_workout_row.html#L87-L89) [visit-trigger](#visit-trigger)
- [90-106](../app/frontend/templates/home/_workout_row.html#L90-L106) [visit-fallback](#visit-fallback)
- [107-108](../app/frontend/templates/home/_workout_row.html#L107-L108) [workout-suggestion](#workout-suggestion)

### `templates/home/dashboard.html`

Referenced by [routes/__init__.py:50](../app/routes/__init__.py#L50)

- [1-6](../app/frontend/templates/home/dashboard.html#L1-L6) [breadcrumbs](#breadcrumbs)
- [7-7](../app/frontend/templates/home/dashboard.html#L7-L7) [dashboard-heading](#dashboard-heading)
- [8-9](../app/frontend/templates/home/dashboard.html#L8-L9) [dashboard-columns](#dashboard-columns)

### `templates/home/landing.html`

Referenced by [routes/__init__.py:33](../app/routes/__init__.py#L33)

- [1-7](../app/frontend/templates/home/landing.html#L1-L7) [landing-hero](#landing-hero)
- [8-22](../app/frontend/templates/home/landing.html#L8-L22) [landing-hero](#landing-hero)
- [23-30](../app/frontend/templates/home/landing.html#L23-L30) [benefits](#benefits)

### `templates/programs/_comparison.html`

Referenced by [programs/restart_options.html:5](../app/frontend/templates/programs/restart_options.html#L5)

- [1-30](../app/frontend/templates/programs/_comparison.html#L1-L30) [revision-review](#revision-review)

### `templates/programs/_details.html`

Referenced by [programs/_runs.html:3](../app/frontend/templates/programs/_runs.html#L3), [programs/detail.html:9](../app/frontend/templates/programs/detail.html#L9), [workouts/_details.html:55](../app/frontend/templates/workouts/_details.html#L55)

- [1-12](../app/frontend/templates/programs/_details.html#L1-L12) [follow-personal](#follow-personal)
- [13-35](../app/frontend/templates/programs/_details.html#L13-L35) [program-totals](#program-totals)
- [36-96](../app/frontend/templates/programs/_details.html#L36-L96) [program-cover](#program-cover)
- [97-116](../app/frontend/templates/programs/_details.html#L97-L116) [program-guidance](#program-guidance)
- [117-125](../app/frontend/templates/programs/_details.html#L117-L125) [program-settings](#program-settings)
- [126-146](../app/frontend/templates/programs/_details.html#L126-L146) [completed-run](#completed-run)
- [147-215](../app/frontend/templates/programs/_details.html#L147-L215) [program-placement](#program-placement)
- [216-284](../app/frontend/templates/programs/_details.html#L216-L284) [program-rotation](#program-rotation)
- [285-305](../app/frontend/templates/programs/_details.html#L285-L305) [program-management](#program-management)

### `templates/programs/_equipment.html`

Referenced by [programs/_preferences.html:23](../app/frontend/templates/programs/_preferences.html#L23)

- [1-20](../app/frontend/templates/programs/_equipment.html#L1-L20) [setup-coverage](#setup-coverage)
- [21-60](../app/frontend/templates/programs/_equipment.html#L21-L60) [equipment-alternatives](#equipment-alternatives)
- [61-78](../app/frontend/templates/programs/_equipment.html#L61-L78) [setup-contents](#setup-contents)
- [79-104](../app/frontend/templates/programs/_equipment.html#L79-L104) [equipment-form](#equipment-form)

### `templates/programs/_facts.html`

Referenced by [components/library_cards.html:54](../app/frontend/templates/components/library_cards.html#L54), [home/_program.html:29](../app/frontend/templates/home/_program.html#L29)

- [1-25](../app/frontend/templates/programs/_facts.html#L1-L25) [personal-program-facts](#personal-program-facts)

### `templates/programs/_follow_actions.html`

Referenced by [components/preview_sheet.html:56](../app/frontend/templates/components/preview_sheet.html#L56)

- [1-24](../app/frontend/templates/programs/_follow_actions.html#L1-L24) [follow-actions](#follow-actions)

### `templates/programs/_navigation.html`

Referenced by [exercises/collection.html:6](../app/frontend/templates/exercises/collection.html#L6), [exercises/list.html:10](../app/frontend/templates/exercises/list.html#L10), [programs/current.html:5](../app/frontend/templates/programs/current.html#L5), [programs/list.html:8](../app/frontend/templates/programs/list.html#L8), [programs/published.html:4](../app/frontend/templates/programs/published.html#L4), [programs/saved.html:8](../app/frontend/templates/programs/saved.html#L8), [workouts/list.html:7](../app/frontend/templates/workouts/list.html#L7), [workouts/published.html:4](../app/frontend/templates/workouts/published.html#L4), [workouts/saved.html:8](../app/frontend/templates/workouts/saved.html#L8)

- [1-12](../app/frontend/templates/programs/_navigation.html#L1-L12) [library-navigation](#library-navigation)

### `templates/programs/_pause.html`

Referenced by [programs/_details.html:61](../app/frontend/templates/programs/_details.html#L61), [programs/_run.html:26](../app/frontend/templates/programs/_run.html#L26)

- [1-21](../app/frontend/templates/programs/_pause.html#L1-L21) [run-pause](#run-pause)

### `templates/programs/_preferences.html`

Referenced by [programs/_details.html:119](../app/frontend/templates/programs/_details.html#L119)

- [1-8](../app/frontend/templates/programs/_preferences.html#L1-L8) [preference-save](#preference-save)
- [9-28](../app/frontend/templates/programs/_preferences.html#L9-L28) [preference-sheet](#preference-sheet)
- [29-48](../app/frontend/templates/programs/_preferences.html#L29-L48) [progression-notes](#progression-notes)
- [49-55](../app/frontend/templates/programs/_preferences.html#L49-L55) [preference-link](#preference-link)
- [56-62](../app/frontend/templates/programs/_preferences.html#L56-L62) [program-week](#program-week)
- [63-71](../app/frontend/templates/programs/_preferences.html#L63-L71) [plan-link](#plan-link)
- [72-94](../app/frontend/templates/programs/_preferences.html#L72-L94) [program-week](#program-week)
- [95-104](../app/frontend/templates/programs/_preferences.html#L95-L104) [preference-list](#preference-list)
- [105-106](../app/frontend/templates/programs/_preferences.html#L105-L106) [input-dialog](#input-dialog)
- [107-110](../app/frontend/templates/programs/_preferences.html#L107-L110) [preference-list](#preference-list)
- [111-114](../app/frontend/templates/programs/_preferences.html#L111-L114) [schedule-controls](#schedule-controls)

### `templates/programs/_preview.html`

Referenced by [components/preview_sheet.html:9](../app/frontend/templates/components/preview_sheet.html#L9)

- [1-34](../app/frontend/templates/programs/_preview.html#L1-L34) [program-overview](#program-overview)
- [35-56](../app/frontend/templates/programs/_preview.html#L35-L56) [revision-notice](#revision-notice)
- [57-90](../app/frontend/templates/programs/_preview.html#L57-L90) [archived-copies](#archived-copies)

### `templates/programs/_preview_summary.html`

Referenced by [programs/_preview.html:3](../app/frontend/templates/programs/_preview.html#L3), [programs/_template.html:27](../app/frontend/templates/programs/_template.html#L27)

- [1-33](../app/frontend/templates/programs/_preview_summary.html#L1-L33) [program-summary](#program-summary)

### `templates/programs/_preview_workouts.html`

Referenced by [programs/_preview.html:22](../app/frontend/templates/programs/_preview.html#L22), [programs/_publication.html:43](../app/frontend/templates/programs/_publication.html#L43), [programs/_template.html:34](../app/frontend/templates/programs/_template.html#L34)

- [1-60](../app/frontend/templates/programs/_preview_workouts.html#L1-L60) [preview-sequence](#preview-sequence)

### `templates/programs/_publication.html`

Referenced by [programs/publish.html:6](../app/frontend/templates/programs/publish.html#L6)

- [1-47](../app/frontend/templates/programs/_publication.html#L1-L47) [program-snapshot](#program-snapshot)
- [48-109](../app/frontend/templates/programs/_publication.html#L48-L109) [program-audience](#program-audience)
- [110-125](../app/frontend/templates/programs/_publication.html#L110-L125) [confirm-program](#confirm-program)
- [126-133](../app/frontend/templates/programs/_publication.html#L126-L133) [program-review](#program-review)

### `templates/programs/_rest_preview.html`

Referenced by [components/input_dialog.html:18](../app/frontend/templates/components/input_dialog.html#L18)

- [1-10](../app/frontend/templates/programs/_rest_preview.html#L1-L10) [rest-preview](#rest-preview)

### `templates/programs/_revision_changes.html`

Referenced by [programs/_comparison.html:23](../app/frontend/templates/programs/_comparison.html#L23), [programs/_preview.html:50](../app/frontend/templates/programs/_preview.html#L50)

- [1-7](../app/frontend/templates/programs/_revision_changes.html#L1-L7) [revision-changes](#revision-changes)

### `templates/programs/_routine_selection.html`

Referenced by [programs/_preview.html:18](../app/frontend/templates/programs/_preview.html#L18)

- [1-60](../app/frontend/templates/programs/_routine_selection.html#L1-L60) [routine-selection](#routine-selection)

### `templates/programs/_run.html`

Referenced by [home/_program.html:26](../app/frontend/templates/home/_program.html#L26), [programs/_details.html:49](../app/frontend/templates/programs/_details.html#L49), [workouts/_details.html:53](../app/frontend/templates/workouts/_details.html#L53)

- [1-29](../app/frontend/templates/programs/_run.html#L1-L29) [run-status](#run-status)

### `templates/programs/_runs.html`

Referenced by [programs/detail.html:10](../app/frontend/templates/programs/detail.html#L10)

- [1-67](../app/frontend/templates/programs/_runs.html#L1-L67) [run-history](#run-history)
- [68-81](../app/frontend/templates/programs/_runs.html#L68-L81) [run-decisions](#run-decisions)

### `templates/programs/_setup.html`

Referenced by [programs/_equipment.html:89](../app/frontend/templates/programs/_equipment.html#L89), [programs/_preview.html:16](../app/frontend/templates/programs/_preview.html#L16)

- [1-23](../app/frontend/templates/programs/_setup.html#L1-L23) [equipment-setup](#equipment-setup)

### `templates/programs/_setup_inventories.html`

Referenced by [components/discovery.html:47](../app/frontend/templates/components/discovery.html#L47), [programs/_setup.html:22](../app/frontend/templates/programs/_setup.html#L22)

- [1-15](../app/frontend/templates/programs/_setup_inventories.html#L1-L15) [setup-inventories](#setup-inventories)

### `templates/programs/_snapshot_rest_days.html`

Referenced by [programs/_preview_summary.html:28](../app/frontend/templates/programs/_preview_summary.html#L28), [programs/_publication.html:40](../app/frontend/templates/programs/_publication.html#L40), [programs/_template.html:22](../app/frontend/templates/programs/_template.html#L22)

- [1-3](../app/frontend/templates/programs/_snapshot_rest_days.html#L1-L3) [published-rest](#published-rest)

### `templates/programs/_template.html`

Referenced by [routes/program.py:198](../app/routes/program.py#L198)

- [1-42](../app/frontend/templates/programs/_template.html#L1-L42) [program-template](#program-template)
- [43-43](../app/frontend/templates/programs/_template.html#L43-L43) [program-template](#program-template)

### `templates/programs/_unavailable.html`

Referenced by [programs/saved.html:18](../app/frontend/templates/programs/saved.html#L18)

- [1-29](../app/frontend/templates/programs/_unavailable.html#L1-L29) [unavailable-programs](#unavailable-programs)

### `templates/programs/current.html`

Referenced by [routes/program.py:93](../app/routes/program.py#L93)

- [1-6](../app/frontend/templates/programs/current.html#L1-L6) [library-navigation](#library-navigation)
- [7-9](../app/frontend/templates/programs/current.html#L7-L9) [training-suggestions](#training-suggestions)

### `templates/programs/detail.html`

Referenced by [routes/program.py:719](../app/routes/program.py#L719)

- [1-8](../app/frontend/templates/programs/detail.html#L1-L8) [collection-heading](#collection-heading)
- [9-12](../app/frontend/templates/programs/detail.html#L9-L12) [program-cover](#program-cover)
- [13-13](../app/frontend/templates/programs/detail.html#L13-L13) [run-history](#run-history)
- [14-14](../app/frontend/templates/programs/detail.html#L14-L14) [run-decisions](#run-decisions)
- [15-15](../app/frontend/templates/programs/detail.html#L15-L15) [program-guidance](#program-guidance)
- [16-16](../app/frontend/templates/programs/detail.html#L16-L16) [program-settings](#program-settings)
- [17-17](../app/frontend/templates/programs/detail.html#L17-L17) [completed-run](#completed-run)
- [18-18](../app/frontend/templates/programs/detail.html#L18-L18) [program-rotation](#program-rotation)
- [19-20](../app/frontend/templates/programs/detail.html#L19-L20) [program-management](#program-management)

### `templates/programs/discover.html`

Referenced by [routes/program.py:271](../app/routes/program.py#L271)

- [1-8](../app/frontend/templates/programs/discover.html#L1-L8) [discover-navigation](#discover-navigation)
- [9-9](../app/frontend/templates/programs/discover.html#L9-L9) [catalog-filters](#catalog-filters)
- [10-10](../app/frontend/templates/programs/discover.html#L10-L10) [result-count](#result-count)
- [11-12](../app/frontend/templates/programs/discover.html#L11-L12) [catalog-grid](#catalog-grid)

### `templates/programs/list.html`

Referenced by [routes/program.py:104](../app/routes/program.py#L104), [routes/program.py:132](../app/routes/program.py#L132)

- [1-10](../app/frontend/templates/programs/list.html#L1-L10) [library-navigation](#library-navigation)
- [11-14](../app/frontend/templates/programs/list.html#L11-L14) [library-search](#library-search)
- [15-17](../app/frontend/templates/programs/list.html#L15-L17) [personal-grid](#personal-grid)
- [18-20](../app/frontend/templates/programs/list.html#L18-L20) [library-empty](#library-empty)

### `templates/programs/new.html`

Referenced by [routes/program.py:171](../app/routes/program.py#L171), [routes/program.py:912](../app/routes/program.py#L912), [routes/program.py:934](../app/routes/program.py#L934)

- [1-5](../app/frontend/templates/programs/new.html#L1-L5) [program-form](#program-form)
- [6-6](../app/frontend/templates/programs/new.html#L6-L6) [placement-template](#placement-template)
- [7-7](../app/frontend/templates/programs/new.html#L7-L7) [nested-workout](#nested-workout)
- [8-10](../app/frontend/templates/programs/new.html#L8-L10) [template-picker](#template-picker)
- [11-11](../app/frontend/templates/programs/new.html#L11-L11) [draft-picker](#draft-picker)
- [12-14](../app/frontend/templates/programs/new.html#L12-L14) [preview-host](#preview-host)

### `templates/programs/preview.html`

Referenced by [routes/program.py:330](../app/routes/program.py#L330)

- [1-9](../app/frontend/templates/programs/preview.html#L1-L9) [collection-heading](#collection-heading)
- [10-12](../app/frontend/templates/programs/preview.html#L10-L12) [preview-sheet](#preview-sheet)

### `templates/programs/private_exercises.html`

Referenced by [routes/program.py:585](../app/routes/program.py#L585), [routes/workout_publication.py:90](../app/routes/workout_publication.py#L90)

- [1-9](../app/frontend/templates/programs/private_exercises.html#L1-L9) [breadcrumbs](#breadcrumbs)
- [10-10](../app/frontend/templates/programs/private_exercises.html#L10-L10) [publication-heading](#publication-heading)
- [11-12](../app/frontend/templates/programs/private_exercises.html#L11-L12) [private-decisions](#private-decisions)

### `templates/programs/publish.html`

Referenced by [routes/program.py:610](../app/routes/program.py#L610)

- [1-8](../app/frontend/templates/programs/publish.html#L1-L8) [breadcrumbs](#breadcrumbs)
- [9-9](../app/frontend/templates/programs/publish.html#L9-L9) [publication-heading](#publication-heading)
- [10-11](../app/frontend/templates/programs/publish.html#L10-L11) [program-review](#program-review)

### `templates/programs/published.html`

Referenced by [routes/program.py:496](../app/routes/program.py#L496)

- [1-8](../app/frontend/templates/programs/published.html#L1-L8) [library-navigation](#library-navigation)
- [9-9](../app/frontend/templates/programs/published.html#L9-L9) [library-search](#library-search)
- [10-11](../app/frontend/templates/programs/published.html#L10-L11) [published-plans](#published-plans)
- [12-14](../app/frontend/templates/programs/published.html#L12-L14) [library-empty](#library-empty)
- [15-16](../app/frontend/templates/programs/published.html#L15-L16) [preview-host](#preview-host)

### `templates/programs/restart.html`

Referenced by [routes/program.py:878](../app/routes/program.py#L878)

- [1-5](../app/frontend/templates/programs/restart.html#L1-L5) [restart-review](#restart-review)
- [6-7](../app/frontend/templates/programs/restart.html#L6-L7) [restart-options](#restart-options)

### `templates/programs/restart_options.html`

Referenced by [programs/restart.html:4](../app/frontend/templates/programs/restart.html#L4)

- [1-9](../app/frontend/templates/programs/restart_options.html#L1-L9) [restart-review](#restart-review)
- [10-80](../app/frontend/templates/programs/restart_options.html#L10-L80) [restart-options](#restart-options)
- [81-99](../app/frontend/templates/programs/restart_options.html#L81-L99) [restart-reminders](#restart-reminders)

### `templates/programs/saved.html`

Referenced by [routes/program.py:220](../app/routes/program.py#L220)

- [1-9](../app/frontend/templates/programs/saved.html#L1-L9) [library-navigation](#library-navigation)
- [10-12](../app/frontend/templates/programs/saved.html#L10-L12) [library-search](#library-search)
- [13-14](../app/frontend/templates/programs/saved.html#L13-L14) [saved-grid](#saved-grid)
- [15-17](../app/frontend/templates/programs/saved.html#L15-L17) [library-empty](#library-empty)
- [18-20](../app/frontend/templates/programs/saved.html#L18-L20) [unavailable-programs](#unavailable-programs)
- [21-23](../app/frontend/templates/programs/saved.html#L21-L23) [preview-host](#preview-host)

### `templates/progress/_attempt.html`

Referenced by [progress/_exercise.html:190](../app/frontend/templates/progress/_exercise.html#L190), [progress/_workouts.html:58](../app/frontend/templates/progress/_workouts.html#L58)

- [1-21](../app/frontend/templates/progress/_attempt.html#L1-L21) [attempt-details](#attempt-details)
- [22-39](../app/frontend/templates/progress/_attempt.html#L22-L39) [attempt-steps](#attempt-steps)

### `templates/progress/_calendar.html`

Referenced by [progress/_overview.html:85](../app/frontend/templates/progress/_overview.html#L85)

- [1-27](../app/frontend/templates/progress/_calendar.html#L1-L27) [training-calendar](#training-calendar)
- [28-33](../app/frontend/templates/progress/_calendar.html#L28-L33) [activity-scale](#activity-scale)
- [34-38](../app/frontend/templates/progress/_calendar.html#L34-L38) [activity-legend](#activity-legend)
- [39-41](../app/frontend/templates/progress/_calendar.html#L39-L41) [activity-scale](#activity-scale)
- [42-75](../app/frontend/templates/progress/_calendar.html#L42-L75) [calendar-grid](#calendar-grid)
- [76-85](../app/frontend/templates/progress/_calendar.html#L76-L85) [activity-date](#activity-date)
- [86-94](../app/frontend/templates/progress/_calendar.html#L86-L94) [activity-day](#activity-day)
- [95-105](../app/frontend/templates/progress/_calendar.html#L95-L105) [activity-date](#activity-date)
- [106-110](../app/frontend/templates/progress/_calendar.html#L106-L110) [calendar-grid](#calendar-grid)
- [111-123](../app/frontend/templates/progress/_calendar.html#L111-L123) [streak-summaries](#streak-summaries)
- [124-165](../app/frontend/templates/progress/_calendar.html#L124-L165) [day-table](#day-table)
- [166-166](../app/frontend/templates/progress/_calendar.html#L166-L166) [training-calendar](#training-calendar)

### `templates/progress/_controls.html`

Referenced by [progress/_exercise.html:3](../app/frontend/templates/progress/_exercise.html#L3), [progress/_filters.html:2](../app/frontend/templates/progress/_filters.html#L2), [progress/_filters.html:85](../app/frontend/templates/progress/_filters.html#L85), [progress/_filters.html:165](../app/frontend/templates/progress/_filters.html#L165), [progress/_header.html:2](../app/frontend/templates/progress/_header.html#L2), [progress/_overview.html:1](../app/frontend/templates/progress/_overview.html#L1), [progress/_programs.html:3](../app/frontend/templates/progress/_programs.html#L3), [progress/_workouts.html:3](../app/frontend/templates/progress/_workouts.html#L3)

- [1-7](../app/frontend/templates/progress/_controls.html#L1-L7) [progress-labels](#progress-labels)
- [8-29](../app/frontend/templates/progress/_controls.html#L8-L29) [progress-switch](#progress-switch)
- [30-33](../app/frontend/templates/progress/_controls.html#L30-L33) [progress-measures](#progress-measures)
- [34-44](../app/frontend/templates/progress/_controls.html#L34-L44) [subject-picture](#subject-picture)
- [45-66](../app/frontend/templates/progress/_controls.html#L45-L66) [subject-description](#subject-description)
- [67-122](../app/frontend/templates/progress/_controls.html#L67-L122) [progress-picker](#progress-picker)
- [123-134](../app/frontend/templates/progress/_controls.html#L123-L134) [scope-toggle](#scope-toggle)
- [135-139](../app/frontend/templates/progress/_controls.html#L135-L139) [progress-heading-close](#progress-heading-close)
- [140-155](../app/frontend/templates/progress/_controls.html#L140-L155) [range-field](#range-field)
- [156-172](../app/frontend/templates/progress/_controls.html#L156-L172) [custom-dates](#custom-dates)
- [173-203](../app/frontend/templates/progress/_controls.html#L173-L203) [measure-menu](#measure-menu)
- [204-213](../app/frontend/templates/progress/_controls.html#L204-L213) [chart-action](#chart-action)
- [214-228](../app/frontend/templates/progress/_controls.html#L214-L228) [trend-heading](#trend-heading)
- [229-241](../app/frontend/templates/progress/_controls.html#L229-L241) [series-gradient](#series-gradient)
- [242-245](../app/frontend/templates/progress/_controls.html#L242-L245) [attempt-target](#attempt-target)
- [246-266](../app/frontend/templates/progress/_controls.html#L246-L266) [trend-series](#trend-series)
- [267-291](../app/frontend/templates/progress/_controls.html#L267-L291) [progress-empty](#progress-empty)

### `templates/progress/_controls_script.html`

Referenced by [progress/_exercise.html:312](../app/frontend/templates/progress/_exercise.html#L312), [progress/_overview.html:92](../app/frontend/templates/progress/_overview.html#L92), [progress/_programs.html:126](../app/frontend/templates/progress/_programs.html#L126), [progress/_workouts.html:172](../app/frontend/templates/progress/_workouts.html#L172)

- [1-11](../app/frontend/templates/progress/_controls_script.html#L1-L11) [custom-range](#custom-range)
- [12-12](../app/frontend/templates/progress/_controls_script.html#L12-L12) [progress-enhancement](#progress-enhancement)

### `templates/progress/_dates.html`

Referenced by [progress/_series.html:1](../app/frontend/templates/progress/_series.html#L1)

- [1-16](../app/frontend/templates/progress/_dates.html#L1-L16) [attempt-dates](#attempt-dates)

### `templates/progress/_direction.html`

Referenced by [sessions/_results.html:127](../app/frontend/templates/sessions/_results.html#L127), [workouts/_positions.html:323](../app/frontend/templates/workouts/_positions.html#L323)

- [1-6](../app/frontend/templates/progress/_direction.html#L1-L6) [comparison-tag](#comparison-tag)

### `templates/progress/_efforts.html`

Referenced by [progress/_exercise.html:6](../app/frontend/templates/progress/_exercise.html#L6), [progress/_highlights.html:3](../app/frontend/templates/progress/_highlights.html#L3)

- [1-9](../app/frontend/templates/progress/_efforts.html#L1-L9) [record-amount](#record-amount)
- [10-37](../app/frontend/templates/progress/_efforts.html#L10-L37) [effort-records](#effort-records)
- [38-46](../app/frontend/templates/progress/_efforts.html#L38-L46) [effort-notes](#effort-notes)
- [47-65](../app/frontend/templates/progress/_efforts.html#L47-L65) [cardio-lines](#cardio-lines)
- [66-97](../app/frontend/templates/progress/_efforts.html#L66-L97) [strength-lines](#strength-lines)

### `templates/progress/_exercise.html`

Referenced by [routes/progress.py:75](../app/routes/progress.py#L75), [progress/exercises.html:7](../app/frontend/templates/progress/exercises.html#L7)

- [1-6](../app/frontend/templates/progress/_exercise.html#L1-L6) [exercises-response](#exercises-response)
- [7-9](../app/frontend/templates/progress/_exercise.html#L7-L9) [exercise-value](#exercise-value)
- [10-19](../app/frontend/templates/progress/_exercise.html#L10-L19) [hold-metrics](#hold-metrics)
- [20-45](../app/frontend/templates/progress/_exercise.html#L20-L45) [exercise-marker](#exercise-marker)
- [46-51](../app/frontend/templates/progress/_exercise.html#L46-L51) [exercises-response](#exercises-response)
- [52-90](../app/frontend/templates/progress/_exercise.html#L52-L90) [progress-matches](#progress-matches)
- [91-99](../app/frontend/templates/progress/_exercise.html#L91-L99) [exercises-response](#exercises-response)
- [100-134](../app/frontend/templates/progress/_exercise.html#L100-L134) [hold-review](#hold-review)
- [135-158](../app/frontend/templates/progress/_exercise.html#L135-L158) [exercise-summary](#exercise-summary)
- [159-160](../app/frontend/templates/progress/_exercise.html#L159-L160) [exercises-response](#exercises-response)
- [161-178](../app/frontend/templates/progress/_exercise.html#L161-L178) [exercise-trend](#exercise-trend)
- [179-185](../app/frontend/templates/progress/_exercise.html#L179-L185) [empty-measure](#empty-measure)
- [186-186](../app/frontend/templates/progress/_exercise.html#L186-L186) [exercise-trend](#exercise-trend)
- [187-191](../app/frontend/templates/progress/_exercise.html#L187-L191) [exercises-response](#exercises-response)
- [192-305](../app/frontend/templates/progress/_exercise.html#L192-L305) [exercise-table](#exercise-table)
- [306-313](../app/frontend/templates/progress/_exercise.html#L306-L313) [exercises-response](#exercises-response)

### `templates/progress/_exercise_points.html`

Referenced by [progress/_series.html:20](../app/frontend/templates/progress/_series.html#L20)

- [1-41](../app/frontend/templates/progress/_exercise_points.html#L1-L41) [exercise-points](#exercise-points)

### `templates/progress/_filters.html`

Referenced by [progress/_exercise.html:49](../app/frontend/templates/progress/_exercise.html#L49), [progress/_overview.html:7](../app/frontend/templates/progress/_overview.html#L7), [progress/_programs.html:29](../app/frontend/templates/progress/_programs.html#L29), [progress/_workouts.html:12](../app/frontend/templates/progress/_workouts.html#L12)

- [1-83](../app/frontend/templates/progress/_filters.html#L1-L83) [progress-filters](#progress-filters)
- [84-143](../app/frontend/templates/progress/_filters.html#L84-L143) [progress-program](#progress-program)
- [144-163](../app/frontend/templates/progress/_filters.html#L144-L163) [progress-workout](#progress-workout)
- [164-198](../app/frontend/templates/progress/_filters.html#L164-L198) [progress-exercise](#progress-exercise)
- [199-219](../app/frontend/templates/progress/_filters.html#L199-L219) [scope-field](#scope-field)

### `templates/progress/_focused.html`

Referenced by [progress/_overview.html:84](../app/frontend/templates/progress/_overview.html#L84), [progress/_programs.html:124](../app/frontend/templates/progress/_programs.html#L124)

- [1-1](../app/frontend/templates/progress/_focused.html#L1-L1) [focused-sessions](#focused-sessions)
- [2-15](../app/frontend/templates/progress/_focused.html#L2-L15) [period-stepper](#period-stepper)
- [16-72](../app/frontend/templates/progress/_focused.html#L16-L72) [focused-sessions](#focused-sessions)

### `templates/progress/_frequency_chart.html`

Referenced by [progress/_controls.html:3](../app/frontend/templates/progress/_controls.html#L3), [progress/_periods.html:1](../app/frontend/templates/progress/_periods.html#L1)

- [1-13](../app/frontend/templates/progress/_frequency_chart.html#L1-L13) [selection-gradient](#selection-gradient)
- [14-30](../app/frontend/templates/progress/_frequency_chart.html#L14-L30) [plot-target](#plot-target)
- [31-52](../app/frontend/templates/progress/_frequency_chart.html#L31-L52) [plot-guides](#plot-guides)
- [53-71](../app/frontend/templates/progress/_frequency_chart.html#L53-L71) [period-bar](#period-bar)
- [72-89](../app/frontend/templates/progress/_frequency_chart.html#L72-L89) [period-date](#period-date)

### `templates/progress/_header.html`

Referenced by [progress/exercises.html:5](../app/frontend/templates/progress/exercises.html#L5), [progress/overview.html:5](../app/frontend/templates/progress/overview.html#L5), [progress/workouts.html:4](../app/frontend/templates/progress/workouts.html#L4)

- [1-29](../app/frontend/templates/progress/_header.html#L1-L29) [progress-header](#progress-header)

### `templates/progress/_highlights.html`

Referenced by [progress/_exercise.html:188](../app/frontend/templates/progress/_exercise.html#L188), [progress/_overview.html:82](../app/frontend/templates/progress/_overview.html#L82), [progress/_programs.html:69](../app/frontend/templates/progress/_programs.html#L69), [progress/_workouts.html:53](../app/frontend/templates/progress/_workouts.html#L53)

- [1-3](../app/frontend/templates/progress/_highlights.html#L1-L3) [record-highlights](#record-highlights)
- [4-31](../app/frontend/templates/progress/_highlights.html#L4-L31) [record-award](#record-award)
- [32-67](../app/frontend/templates/progress/_highlights.html#L32-L67) [record-highlights](#record-highlights)
- [68-82](../app/frontend/templates/progress/_highlights.html#L68-L82) [record-dialog](#record-dialog)
- [83-88](../app/frontend/templates/progress/_highlights.html#L83-L88) [record-highlights](#record-highlights)

### `templates/progress/_history.html`

Referenced by [progress/_exercise.html:191](../app/frontend/templates/progress/_exercise.html#L191), [progress/_programs.html:71](../app/frontend/templates/progress/_programs.html#L71), [progress/_workouts.html:59](../app/frontend/templates/progress/_workouts.html#L59)

- [1-1](../app/frontend/templates/progress/_history.html#L1-L1) [result-history](#result-history)
- [2-8](../app/frontend/templates/progress/_history.html#L2-L8) [set-summary](#set-summary)
- [9-42](../app/frontend/templates/progress/_history.html#L9-L42) [history-entry](#history-entry)
- [43-64](../app/frontend/templates/progress/_history.html#L43-L64) [result-history](#result-history)
- [65-76](../app/frontend/templates/progress/_history.html#L65-L76) [history-dialog](#history-dialog)
- [77-86](../app/frontend/templates/progress/_history.html#L77-L86) [result-history](#result-history)

### `templates/progress/_metrics.html`

Referenced by [progress/_controls.html:2](../app/frontend/templates/progress/_controls.html#L2), [progress/_exercise.html:2](../app/frontend/templates/progress/_exercise.html#L2), [progress/_overview.html:2](../app/frontend/templates/progress/_overview.html#L2), [progress/_programs.html:2](../app/frontend/templates/progress/_programs.html#L2), [progress/_workouts.html:2](../app/frontend/templates/progress/_workouts.html#L2)

- [1-1](../app/frontend/templates/progress/_metrics.html#L1-L1) [metric-labels](#metric-labels)
- [2-10](../app/frontend/templates/progress/_metrics.html#L2-L10) [metric-glyph](#metric-glyph)
- [11-16](../app/frontend/templates/progress/_metrics.html#L11-L16) [metric-count](#metric-count)
- [17-36](../app/frontend/templates/progress/_metrics.html#L17-L36) [metric-value](#metric-value)
- [37-38](../app/frontend/templates/progress/_metrics.html#L37-L38) [metric-labels](#metric-labels)
- [39-65](../app/frontend/templates/progress/_metrics.html#L39-L65) [metric-sparkline](#metric-sparkline)
- [66-111](../app/frontend/templates/progress/_metrics.html#L66-L111) [metric-card](#metric-card)
- [112-118](../app/frontend/templates/progress/_metrics.html#L112-L118) [overview-cards](#overview-cards)
- [119-120](../app/frontend/templates/progress/_metrics.html#L119-L120) [metric-labels](#metric-labels)
- [121-125](../app/frontend/templates/progress/_metrics.html#L121-L125) [metric-dates](#metric-dates)
- [126-135](../app/frontend/templates/progress/_metrics.html#L126-L135) [metric-comparison](#metric-comparison)

### `templates/progress/_overview.html`

Referenced by [routes/progress.py:101](../app/routes/progress.py#L101), [progress/overview.html:10](../app/frontend/templates/progress/overview.html#L10)

- [1-12](../app/frontend/templates/progress/_overview.html#L1-L12) [overview-response](#overview-response)
- [13-40](../app/frontend/templates/progress/_overview.html#L13-L40) [frequency-trend](#frequency-trend)
- [41-77](../app/frontend/templates/progress/_overview.html#L41-L77) [frequency-table](#frequency-table)
- [78-86](../app/frontend/templates/progress/_overview.html#L78-L86) [overview-response](#overview-response)
- [87-91](../app/frontend/templates/progress/_overview.html#L87-L91) [progress-cardio](#progress-cardio)
- [92-93](../app/frontend/templates/progress/_overview.html#L92-L93) [overview-response](#overview-response)

### `templates/progress/_periods.html`

Referenced by [progress/_overview.html:37](../app/frontend/templates/progress/_overview.html#L37), [progress/_programs.html:65](../app/frontend/templates/progress/_programs.html#L65)

- [1-54](../app/frontend/templates/progress/_periods.html#L1-L54) [period-plot](#period-plot)

### `templates/progress/_plan_chart.html`

Referenced by [progress/_exercise.html:178](../app/frontend/templates/progress/_exercise.html#L178), [progress/_overview.html:39](../app/frontend/templates/progress/_overview.html#L39), [progress/_programs.html:67](../app/frontend/templates/progress/_programs.html#L67), [progress/_workouts.html:50](../app/frontend/templates/progress/_workouts.html#L50)

- [1-15](../app/frontend/templates/progress/_plan_chart.html#L1-L15) [plot-hint](#plot-hint)

### `templates/progress/_plan_totals.html`

Referenced by [progress/_programs.html:49](../app/frontend/templates/progress/_programs.html#L49), [progress/_workouts.html:33](../app/frontend/templates/progress/_workouts.html#L33)

- [1-14](../app/frontend/templates/progress/_plan_totals.html#L1-L14) [plan-totals](#plan-totals)
- [15-24](../app/frontend/templates/progress/_plan_totals.html#L15-L24) [more-totals](#more-totals)
- [25-26](../app/frontend/templates/progress/_plan_totals.html#L25-L26) [plan-totals](#plan-totals)

### `templates/progress/_programs.html`

Referenced by [routes/progress.py:61](../app/routes/progress.py#L61), [progress/overview.html:8](../app/frontend/templates/progress/overview.html#L8)

- [1-4](../app/frontend/templates/progress/_programs.html#L1-L4) [programs-response](#programs-response)
- [5-25](../app/frontend/templates/progress/_programs.html#L5-L25) [week-result](#week-result)
- [26-50](../app/frontend/templates/progress/_programs.html#L26-L50) [programs-response](#programs-response)
- [51-68](../app/frontend/templates/progress/_programs.html#L51-L68) [program-trend](#program-trend)
- [69-71](../app/frontend/templates/progress/_programs.html#L69-L71) [programs-response](#programs-response)
- [72-81](../app/frontend/templates/progress/_programs.html#L72-L81) [plan-history](#plan-history)
- [82-121](../app/frontend/templates/progress/_programs.html#L82-L121) [week-table](#week-table)
- [122-127](../app/frontend/templates/progress/_programs.html#L122-L127) [programs-response](#programs-response)

### `templates/progress/_record.html`

Referenced by [progress/_exercise.html:5](../app/frontend/templates/progress/_exercise.html#L5), [sessions/_results.html:56](../app/frontend/templates/sessions/_results.html#L56)

- [1-8](../app/frontend/templates/progress/_record.html#L1-L8) [record-summary](#record-summary)

### `templates/progress/_series.html`

Referenced by [progress/_exercise.html:176](../app/frontend/templates/progress/_exercise.html#L176), [progress/_workouts.html:48](../app/frontend/templates/progress/_workouts.html#L48)

- [1-33](../app/frontend/templates/progress/_series.html#L1-L33) [attempt-plot](#attempt-plot)

### `templates/progress/_workout_points.html`

Referenced by [progress/_series.html:30](../app/frontend/templates/progress/_series.html#L30)

- [1-40](../app/frontend/templates/progress/_workout_points.html#L1-L40) [workout-points](#workout-points)

### `templates/progress/_workouts.html`

Referenced by [routes/progress.py:88](../app/routes/progress.py#L88), [progress/workouts.html:6](../app/frontend/templates/progress/workouts.html#L6)

- [1-34](../app/frontend/templates/progress/_workouts.html#L1-L34) [workouts-response](#workouts-response)
- [35-52](../app/frontend/templates/progress/_workouts.html#L35-L52) [workout-trend](#workout-trend)
- [53-59](../app/frontend/templates/progress/_workouts.html#L53-L59) [workouts-response](#workouts-response)
- [60-124](../app/frontend/templates/progress/_workouts.html#L60-L124) [attempt-table](#attempt-table)
- [125-154](../app/frontend/templates/progress/_workouts.html#L125-L154) [prescription-change](#prescription-change)
- [155-167](../app/frontend/templates/progress/_workouts.html#L155-L167) [attempt-table](#attempt-table)
- [168-173](../app/frontend/templates/progress/_workouts.html#L168-L173) [workouts-response](#workouts-response)

### `templates/progress/exercises.html`

Referenced by [routes/progress.py:75](../app/routes/progress.py#L75)

- [1-6](../app/frontend/templates/progress/exercises.html#L1-L6) [progress-header](#progress-header)
- [7-8](../app/frontend/templates/progress/exercises.html#L7-L8) [exercises-response](#exercises-response)

### `templates/progress/overview.html`

Referenced by [routes/progress.py:61](../app/routes/progress.py#L61), [routes/progress.py:101](../app/routes/progress.py#L101)

- [1-6](../app/frontend/templates/progress/overview.html#L1-L6) [progress-header](#progress-header)
- [7-12](../app/frontend/templates/progress/overview.html#L7-L12) [overview-response](#overview-response)

### `templates/progress/workouts.html`

Referenced by [routes/progress.py:88](../app/routes/progress.py#L88)

- [1-5](../app/frontend/templates/progress/workouts.html#L1-L5) [progress-header](#progress-header)
- [6-7](../app/frontend/templates/progress/workouts.html#L6-L7) [workouts-response](#workouts-response)

### `templates/sessions/_cardio.html`

Referenced by [sessions/_results.html:73](../app/frontend/templates/sessions/_results.html#L73), [sessions/active.html:2](../app/frontend/templates/sessions/active.html#L2), [sessions/active.html:83](../app/frontend/templates/sessions/active.html#L83), [sessions/active.html:111](../app/frontend/templates/sessions/active.html#L111), [workouts/_positions.html:311](../app/frontend/templates/workouts/_positions.html#L311), [workouts/next_targets.html:15](../app/frontend/templates/workouts/next_targets.html#L15)

- [1-7](../app/frontend/templates/sessions/_cardio.html#L1-L7) [cardio-measurement](#cardio-measurement)
- [8-15](../app/frontend/templates/sessions/_cardio.html#L8-L15) [cardio-measures](#cardio-measures)
- [16-63](../app/frontend/templates/sessions/_cardio.html#L16-L63) [cardio-field](#cardio-field)
- [64-73](../app/frontend/templates/sessions/_cardio.html#L64-L73) [cardio-prescription](#cardio-prescription)
- [74-136](../app/frontend/templates/sessions/_cardio.html#L74-L136) [cardio-entry](#cardio-entry)
- [137-158](../app/frontend/templates/sessions/_cardio.html#L137-L158) [saved-measurements](#saved-measurements)
- [159-167](../app/frontend/templates/sessions/_cardio.html#L159-L167) [cardio-outcome](#cardio-outcome)
- [168-244](../app/frontend/templates/sessions/_cardio.html#L168-L244) [effort-timer](#effort-timer)
- [245-281](../app/frontend/templates/sessions/_cardio.html#L245-L281) [timer-decision](#timer-decision)
- [282-294](../app/frontend/templates/sessions/_cardio.html#L282-L294) [cardio-target](#cardio-target)
- [295-344](../app/frontend/templates/sessions/_cardio.html#L295-L344) [cardio-fields](#cardio-fields)

### `templates/sessions/_exercise.html`

Referenced by [sessions/active.html:43](../app/frontend/templates/sessions/active.html#L43)

- [1-15](../app/frontend/templates/sessions/_exercise.html#L1-L15) [exercise-artwork](#exercise-artwork)
- [16-87](../app/frontend/templates/sessions/_exercise.html#L16-L87) [exercise-choices](#exercise-choices)
- [88-111](../app/frontend/templates/sessions/_exercise.html#L88-L111) [exercise-switch](#exercise-switch)
- [112-158](../app/frontend/templates/sessions/_exercise.html#L112-L158) [current-exercise](#current-exercise)
- [159-188](../app/frontend/templates/sessions/_exercise.html#L159-L188) [guide-source](#guide-source)
- [189-273](../app/frontend/templates/sessions/_exercise.html#L189-L273) [exercise-instructions](#exercise-instructions)
- [274-275](../app/frontend/templates/sessions/_exercise.html#L274-L275) [current-exercise](#current-exercise)

### `templates/sessions/_history.html`

Referenced by [sessions/_row.html:31](../app/frontend/templates/sessions/_row.html#L31), [sessions/list.html:6](../app/frontend/templates/sessions/list.html#L6)

- [1-30](../app/frontend/templates/sessions/_history.html#L1-L30) [history-filters](#history-filters)
- [31-55](../app/frontend/templates/sessions/_history.html#L31-L55) [history-empty](#history-empty)
- [56-71](../app/frontend/templates/sessions/_history.html#L56-L71) [history-month](#history-month)
- [72-86](../app/frontend/templates/sessions/_history.html#L72-L86) [history-results](#history-results)
- [87-92](../app/frontend/templates/sessions/_history.html#L87-L92) [history-photo](#history-photo)

### `templates/sessions/_navigation.html`

Referenced by [sessions/_sets.html:244](../app/frontend/templates/sessions/_sets.html#L244), [sessions/active.html:7](../app/frontend/templates/sessions/active.html#L7)

- [1-24](../app/frontend/templates/sessions/_navigation.html#L1-L24) [attempt-title](#attempt-title)
- [25-39](../app/frontend/templates/sessions/_navigation.html#L25-L39) [training-progress](#training-progress)
- [40-45](../app/frontend/templates/sessions/_navigation.html#L40-L45) [training-symbols](#training-symbols)
- [46-56](../app/frontend/templates/sessions/_navigation.html#L46-L56) [exercise-navigation](#exercise-navigation)
- [57-80](../app/frontend/templates/sessions/_navigation.html#L57-L80) [training-target](#training-target)
- [81-84](../app/frontend/templates/sessions/_navigation.html#L81-L84) [next-exercise](#next-exercise)
- [85-90](../app/frontend/templates/sessions/_navigation.html#L85-L90) [order-link](#order-link)
- [91-99](../app/frontend/templates/sessions/_navigation.html#L91-L99) [progression-guide](#progression-guide)
- [100-115](../app/frontend/templates/sessions/_navigation.html#L100-L115) [workout-queue](#workout-queue)
- [116-128](../app/frontend/templates/sessions/_navigation.html#L116-L128) [finish-launcher](#finish-launcher)

### `templates/sessions/_options.html`

Referenced by [sessions/active.html:16](../app/frontend/templates/sessions/active.html#L16)

- [1-24](../app/frontend/templates/sessions/_options.html#L1-L24) [training-option](#training-option)
- [25-34](../app/frontend/templates/sessions/_options.html#L25-L34) [order-dialog](#order-dialog)
- [35-61](../app/frontend/templates/sessions/_options.html#L35-L61) [workout-options](#workout-options)
- [62-73](../app/frontend/templates/sessions/_options.html#L62-L73) [training-preferences](#training-preferences)
- [74-76](../app/frontend/templates/sessions/_options.html#L74-L76) [training-preferences](#training-preferences)
- [77-96](../app/frontend/templates/sessions/_options.html#L77-L96) [discard-attempt](#discard-attempt)
- [97-98](../app/frontend/templates/sessions/_options.html#L97-L98) [discard-attempt](#discard-attempt)
- [99-105](../app/frontend/templates/sessions/_options.html#L99-L105) [training-heading](#training-heading)
- [106-107](../app/frontend/templates/sessions/_options.html#L106-L107) [result-editor](#result-editor)
- [108-108](../app/frontend/templates/sessions/_options.html#L108-L108) [training-heading](#training-heading)

### `templates/sessions/_report.html`

Referenced by [sessions/detail.html:11](../app/frontend/templates/sessions/detail.html#L11)

- [1-16](../app/frontend/templates/sessions/_report.html#L1-L16) [finish-navigation](#finish-navigation)
- [17-23](../app/frontend/templates/sessions/_report.html#L17-L23) [summary-stat](#summary-stat)
- [24-59](../app/frontend/templates/sessions/_report.html#L24-L59) [report-totals](#report-totals)
- [60-86](../app/frontend/templates/sessions/_report.html#L60-L86) [report-actions](#report-actions)
- [87-124](../app/frontend/templates/sessions/_report.html#L87-L124) [report-cover](#report-cover)
- [125-162](../app/frontend/templates/sessions/_report.html#L125-L162) [report-records](#report-records)
- [163-192](../app/frontend/templates/sessions/_report.html#L163-L192) [report-next](#report-next)
- [193-199](../app/frontend/templates/sessions/_report.html#L193-L199) [report-notes](#report-notes)
- [200-227](../app/frontend/templates/sessions/_report.html#L200-L227) [report-comparison](#report-comparison)
- [228-242](../app/frontend/templates/sessions/_report.html#L228-L242) [report-grid](#report-grid)
- [243-247](../app/frontend/templates/sessions/_report.html#L243-L247) [finish-done](#finish-done)
- [248-258](../app/frontend/templates/sessions/_report.html#L248-L258) [delete-link](#delete-link)

### `templates/sessions/_results.html`

Referenced by [sessions/_report.html:229](../app/frontend/templates/sessions/_report.html#L229)

- [1-16](../app/frontend/templates/sessions/_results.html#L1-L16) [report-dose](#report-dose)
- [17-53](../app/frontend/templates/sessions/_results.html#L17-L53) [report-sets](#report-sets)
- [54-69](../app/frontend/templates/sessions/_results.html#L54-L69) [report-awards](#report-awards)
- [70-173](../app/frontend/templates/sessions/_results.html#L70-L173) [report-exercise](#report-exercise)
- [174-213](../app/frontend/templates/sessions/_results.html#L174-L213) [report-results](#report-results)

### `templates/sessions/_review.html`

Referenced by [sessions/_options.html:78](../app/frontend/templates/sessions/_options.html#L78), [sessions/active.html:6](../app/frontend/templates/sessions/active.html#L6)

- [1-15](../app/frontend/templates/sessions/_review.html#L1-L15) [review-totals](#review-totals)
- [16-26](../app/frontend/templates/sessions/_review.html#L16-L26) [logged-entries](#logged-entries)
- [27-43](../app/frontend/templates/sessions/_review.html#L27-L43) [logged-review](#logged-review)
- [44-50](../app/frontend/templates/sessions/_review.html#L44-L50) [review-return](#review-return)
- [51-74](../app/frontend/templates/sessions/_review.html#L51-L74) [session-notes](#session-notes)
- [75-94](../app/frontend/templates/sessions/_review.html#L75-L94) [training-decision](#training-decision)
- [95-118](../app/frontend/templates/sessions/_review.html#L95-L118) [finish-review](#finish-review)
- [119-121](../app/frontend/templates/sessions/_review.html#L119-L121) [finish-status](#finish-status)

### `templates/sessions/_row.html`

Referenced by [home/_recent.html:11](../app/frontend/templates/home/_recent.html#L11), [home/_week.html:41](../app/frontend/templates/home/_week.html#L41), [progress/_focused.html:67](../app/frontend/templates/progress/_focused.html#L67), [progress/_history.html:73](../app/frontend/templates/progress/_history.html#L73), [sessions/_history.html:66](../app/frontend/templates/sessions/_history.html#L66)

- [1-99](../app/frontend/templates/sessions/_row.html#L1-L99) [history-link](#history-link)

### `templates/sessions/_set_comparison.html`

Referenced by [sessions/_sets.html:99](../app/frontend/templates/sessions/_sets.html#L99)

- [1-41](../app/frontend/templates/sessions/_set_comparison.html#L1-L41) [set-comparison](#set-comparison)

### `templates/sessions/_sets.html`

Referenced by [sessions/_options.html:106](../app/frontend/templates/sessions/_options.html#L106), [sessions/_review.html:97](../app/frontend/templates/sessions/_review.html#L97), [sessions/active.html:8](../app/frontend/templates/sessions/active.html#L8)

- [1-39](../app/frontend/templates/sessions/_sets.html#L1-L39) [resistance-review](#resistance-review)
- [40-44](../app/frontend/templates/sessions/_sets.html#L40-L44) [movement-note](#movement-note)
- [45-57](../app/frontend/templates/sessions/_sets.html#L45-L57) [set-strip](#set-strip)
- [58-85](../app/frontend/templates/sessions/_sets.html#L58-L85) [set-position](#set-position)
- [86-95](../app/frontend/templates/sessions/_sets.html#L86-L95) [rest-marker](#rest-marker)
- [96-111](../app/frontend/templates/sessions/_sets.html#L96-L111) [set-history](#set-history)
- [112-153](../app/frontend/templates/sessions/_sets.html#L112-L153) [effort-stepper](#effort-stepper)
- [154-167](../app/frontend/templates/sessions/_sets.html#L154-L167) [set-fields](#set-fields)
- [168-185](../app/frontend/templates/sessions/_sets.html#L168-L185) [set-notes](#set-notes)
- [186-217](../app/frontend/templates/sessions/_sets.html#L186-L217) [discomfort](#discomfort)
- [218-232](../app/frontend/templates/sessions/_sets.html#L218-L232) [saved-bar](#saved-bar)
- [233-242](../app/frontend/templates/sessions/_sets.html#L233-L242) [rest-actions](#rest-actions)
- [243-252](../app/frontend/templates/sessions/_sets.html#L243-L252) [logging-dock](#logging-dock)
- [253-261](../app/frontend/templates/sessions/_sets.html#L253-L261) [result-line](#result-line)
- [262-284](../app/frontend/templates/sessions/_sets.html#L262-L284) [result-editor](#result-editor)
- [285-290](../app/frontend/templates/sessions/_sets.html#L285-L290) [skipped-efforts](#skipped-efforts)

### `templates/sessions/_sheet.html`

Referenced by [base.html:47](../app/frontend/templates/base.html#L47)

- [1-11](../app/frontend/templates/sessions/_sheet.html#L1-L11) [session-sheet](#session-sheet)

### `templates/sessions/_training.html`

Referenced by [sessions/_exercise.html:1](../app/frontend/templates/sessions/_exercise.html#L1), [sessions/_options.html:1](../app/frontend/templates/sessions/_options.html#L1), [sessions/_review.html:96](../app/frontend/templates/sessions/_review.html#L96)

- [1-21](../app/frontend/templates/sessions/_training.html#L1-L21) [training-heading](#training-heading)

### `templates/sessions/_visit.html`

Referenced by [home/_training.html:6](../app/frontend/templates/home/_training.html#L6), [sessions/detail.html:19](../app/frontend/templates/sessions/detail.html#L19)

- [1-40](../app/frontend/templates/sessions/_visit.html#L1-L40) [visit-handoff](#visit-handoff)

### `templates/sessions/active.html`

Referenced by [routes/sessions.py:218](../app/routes/sessions.py#L218)

- [1-10](../app/frontend/templates/sessions/active.html#L1-L10) [training-frame](#training-frame)
- [11-11](../app/frontend/templates/sessions/active.html#L11-L11) [attempt-title](#attempt-title)
- [12-12](../app/frontend/templates/sessions/active.html#L12-L12) [finish-launcher](#finish-launcher)
- [13-13](../app/frontend/templates/sessions/active.html#L13-L13) [training-progress](#training-progress)
- [14-14](../app/frontend/templates/sessions/active.html#L14-L14) [training-frame](#training-frame)
- [15-15](../app/frontend/templates/sessions/active.html#L15-L15) [finish-status](#finish-status)
- [16-16](../app/frontend/templates/sessions/active.html#L16-L16) [training-frame](#training-frame)
- [17-17](../app/frontend/templates/sessions/active.html#L17-L17) [training-symbols](#training-symbols)
- [18-20](../app/frontend/templates/sessions/active.html#L18-L20) [training-frame](#training-frame)
- [21-21](../app/frontend/templates/sessions/active.html#L21-L21) [logged-review](#logged-review)
- [22-22](../app/frontend/templates/sessions/active.html#L22-L22) [exercise-navigation](#exercise-navigation)
- [23-45](../app/frontend/templates/sessions/active.html#L23-L45) [exercise-card](#exercise-card)
- [46-46](../app/frontend/templates/sessions/active.html#L46-L46) [training-target](#training-target)
- [47-47](../app/frontend/templates/sessions/active.html#L47-L47) [exercise-card](#exercise-card)
- [48-48](../app/frontend/templates/sessions/active.html#L48-L48) [resistance-review](#resistance-review)
- [49-51](../app/frontend/templates/sessions/active.html#L49-L51) [exercise-card](#exercise-card)
- [52-52](../app/frontend/templates/sessions/active.html#L52-L52) [movement-note](#movement-note)
- [53-63](../app/frontend/templates/sessions/active.html#L53-L63) [exercise-card](#exercise-card)
- [64-65](../app/frontend/templates/sessions/active.html#L64-L65) [set-strip](#set-strip)
- [66-77](../app/frontend/templates/sessions/active.html#L66-L77) [set-row](#set-row)
- [78-78](../app/frontend/templates/sessions/active.html#L78-L78) [set-position](#set-position)
- [79-79](../app/frontend/templates/sessions/active.html#L79-L79) [rest-marker](#rest-marker)
- [80-81](../app/frontend/templates/sessions/active.html#L80-L81) [set-history](#set-history)
- [82-82](../app/frontend/templates/sessions/active.html#L82-L82) [set-row](#set-row)
- [83-85](../app/frontend/templates/sessions/active.html#L83-L85) [effort-timer](#effort-timer)
- [86-86](../app/frontend/templates/sessions/active.html#L86-L86) [set-fields](#set-fields)
- [87-87](../app/frontend/templates/sessions/active.html#L87-L87) [set-notes](#set-notes)
- [88-89](../app/frontend/templates/sessions/active.html#L88-L89) [feedback](#feedback)
- [90-93](../app/frontend/templates/sessions/active.html#L90-L93) [set-row](#set-row)
- [94-96](../app/frontend/templates/sessions/active.html#L94-L96) [discomfort](#discomfort)
- [97-100](../app/frontend/templates/sessions/active.html#L97-L100) [exercise-card](#exercise-card)
- [101-101](../app/frontend/templates/sessions/active.html#L101-L101) [next-exercise](#next-exercise)
- [102-102](../app/frontend/templates/sessions/active.html#L102-L102) [training-frame](#training-frame)
- [103-103](../app/frontend/templates/sessions/active.html#L103-L103) [finish-review](#finish-review)
- [104-104](../app/frontend/templates/sessions/active.html#L104-L104) [saved-bar](#saved-bar)
- [105-105](../app/frontend/templates/sessions/active.html#L105-L105) [logging-dock](#logging-dock)
- [106-106](../app/frontend/templates/sessions/active.html#L106-L106) [training-frame](#training-frame)
- [107-107](../app/frontend/templates/sessions/active.html#L107-L107) [workout-queue](#workout-queue)
- [108-110](../app/frontend/templates/sessions/active.html#L108-L110) [training-frame](#training-frame)
- [111-112](../app/frontend/templates/sessions/active.html#L111-L112) [timer-decision](#timer-decision)
- [113-125](../app/frontend/templates/sessions/active.html#L113-L125) [training-frame](#training-frame)

### `templates/sessions/detail.html`

Referenced by [routes/sessions.py:218](../app/routes/sessions.py#L218)

- [1-9](../app/frontend/templates/sessions/detail.html#L1-L9) [report-frame](#report-frame)
- [10-14](../app/frontend/templates/sessions/detail.html#L10-L14) [finish-navigation](#finish-navigation)
- [15-17](../app/frontend/templates/sessions/detail.html#L15-L17) [collection-heading](#collection-heading)
- [18-18](../app/frontend/templates/sessions/detail.html#L18-L18) [report-cover](#report-cover)
- [19-20](../app/frontend/templates/sessions/detail.html#L19-L20) [visit-handoff](#visit-handoff)
- [21-21](../app/frontend/templates/sessions/detail.html#L21-L21) [report-grid](#report-grid)
- [22-22](../app/frontend/templates/sessions/detail.html#L22-L22) [finish-done](#finish-done)
- [23-23](../app/frontend/templates/sessions/detail.html#L23-L23) [delete-link](#delete-link)
- [24-25](../app/frontend/templates/sessions/detail.html#L24-L25) [confirmation](#confirmation)
- [26-27](../app/frontend/templates/sessions/detail.html#L26-L27) [report-frame](#report-frame)

### `templates/sessions/list.html`

Referenced by [routes/sessions.py:474](../app/routes/sessions.py#L474)

- [1-5](../app/frontend/templates/sessions/list.html#L1-L5) [collection-heading](#collection-heading)
- [6-7](../app/frontend/templates/sessions/list.html#L6-L7) [history-filters](#history-filters)
- [8-9](../app/frontend/templates/sessions/list.html#L8-L9) [history-empty](#history-empty)
- [10-10](../app/frontend/templates/sessions/list.html#L10-L10) [history-results](#history-results)
- [11-14](../app/frontend/templates/sessions/list.html#L11-L14) [history-empty](#history-empty)

### `templates/sessions/start_conflict.html`

Referenced by [routes/sessions.py:121](../app/routes/sessions.py#L121)

- [1-7](../app/frontend/templates/sessions/start_conflict.html#L1-L7) [start-conflict](#start-conflict)
- [8-29](../app/frontend/templates/sessions/start_conflict.html#L8-L29) [start-conflict](#start-conflict)

### `templates/settings.html`

Referenced by [routes/settings.py:26](../app/routes/settings.py#L26)

- [1-6](../app/frontend/templates/settings.html#L1-L6) [settings-panels](#settings-panels)
- [7-27](../app/frontend/templates/settings.html#L7-L27) [settings-panels](#settings-panels)

### `templates/workouts/_catalog_actions.html`

Referenced by [workouts/_preview.html:27](../app/frontend/templates/workouts/_preview.html#L27)

- [1-135](../app/frontend/templates/workouts/_catalog_actions.html#L1-L135) [catalog-actions](#catalog-actions)

### `templates/workouts/_covers.html`

Referenced by [components/workout_editor.html:27](../app/frontend/templates/components/workout_editor.html#L27), [workouts/_settings.html:32](../app/frontend/templates/workouts/_settings.html#L32)

- [1-16](../app/frontend/templates/workouts/_covers.html#L1-L16) [draft-covers](#draft-covers)

### `templates/workouts/_details.html`

Referenced by [workouts/detail.html:19](../app/frontend/templates/workouts/detail.html#L19)

- [1-38](../app/frontend/templates/workouts/_details.html#L1-L38) [routine-cover](#routine-cover)
- [39-70](../app/frontend/templates/workouts/_details.html#L39-L70) [routine-start](#routine-start)
- [71-108](../app/frontend/templates/workouts/_details.html#L71-L108) [routine-links](#routine-links)
- [109-168](../app/frontend/templates/workouts/_details.html#L109-L168) [assign-workout](#assign-workout)
- [169-221](../app/frontend/templates/workouts/_details.html#L169-L221) [routine-latest](#routine-latest)
- [222-243](../app/frontend/templates/workouts/_details.html#L222-L243) [scheduled-copies](#scheduled-copies)
- [244-254](../app/frontend/templates/workouts/_details.html#L244-L254) [publish-workout-link](#publish-workout-link)
- [255-288](../app/frontend/templates/workouts/_details.html#L255-L288) [workout-management](#workout-management)

### `templates/workouts/_muscles.html`

Referenced by [workouts/_positions.html:52](../app/frontend/templates/workouts/_positions.html#L52), [workouts/_summary.html:44](../app/frontend/templates/workouts/_summary.html#L44)

- [1-34](../app/frontend/templates/workouts/_muscles.html#L1-L34) [workout-anatomy](#workout-anatomy)

### `templates/workouts/_positions.html`

Referenced by [workouts/detail.html:20](../app/frontend/templates/workouts/detail.html#L20)

- [1-60](../app/frontend/templates/workouts/_positions.html#L1-L60) [routine-layout](#routine-layout)
- [61-82](../app/frontend/templates/workouts/_positions.html#L61-L82) [routine-position](#routine-position)
- [83-115](../app/frontend/templates/workouts/_positions.html#L83-L115) [routine-option](#routine-option)
- [116-170](../app/frontend/templates/workouts/_positions.html#L116-L170) [routine-targets](#routine-targets)
- [171-233](../app/frontend/templates/workouts/_positions.html#L171-L233) [option-actions](#option-actions)
- [234-262](../app/frontend/templates/workouts/_positions.html#L234-L262) [move-position](#move-position)
- [263-309](../app/frontend/templates/workouts/_positions.html#L263-L309) [option-guidance](#option-guidance)
- [310-344](../app/frontend/templates/workouts/_positions.html#L310-L344) [option-history](#option-history)

### `templates/workouts/_prescribe.html`

Referenced by [workouts/detail.html:22](../app/frontend/templates/workouts/detail.html#L22)

- [1-46](../app/frontend/templates/workouts/_prescribe.html#L1-L46) [exercise-search](#exercise-search)
- [47-174](../app/frontend/templates/workouts/_prescribe.html#L47-L174) [prescription-editor](#prescription-editor)
- [175-205](../app/frontend/templates/workouts/_prescribe.html#L175-L205) [selected-movement](#selected-movement)
- [206-299](../app/frontend/templates/workouts/_prescribe.html#L206-L299) [strength-fields](#strength-fields)
- [300-330](../app/frontend/templates/workouts/_prescribe.html#L300-L330) [cardio-fields-form](#cardio-fields-form)

### `templates/workouts/_preview.html`

Referenced by [components/preview_sheet.html:11](../app/frontend/templates/components/preview_sheet.html#L11)

- [1-33](../app/frontend/templates/workouts/_preview.html#L1-L33) [workout-overview](#workout-overview)
- [34-62](../app/frontend/templates/workouts/_preview.html#L34-L62) [workout-links](#workout-links)
- [63-91](../app/frontend/templates/workouts/_preview.html#L63-L91) [workout-start](#workout-start)

### `templates/workouts/_preview_muscles.html`

Referenced by [programs/_preview_workouts.html:49](../app/frontend/templates/programs/_preview_workouts.html#L49), [workouts/_preview.html:20](../app/frontend/templates/workouts/_preview.html#L20)

- [1-26](../app/frontend/templates/workouts/_preview_muscles.html#L1-L26) [preview-muscles](#preview-muscles)

### `templates/workouts/_preview_position.html`

Referenced by [programs/_preview_workouts.html:54](../app/frontend/templates/programs/_preview_workouts.html#L54), [workouts/_preview.html:25](../app/frontend/templates/workouts/_preview.html#L25), [workouts/_publication.html:61](../app/frontend/templates/workouts/_publication.html#L61), [workouts/_template.html:18](../app/frontend/templates/workouts/_template.html#L18)

- [1-81](../app/frontend/templates/workouts/_preview_position.html#L1-L81) [preview-position](#preview-position)

### `templates/workouts/_publication.html`

Referenced by [workouts/publish.html:4](../app/frontend/templates/workouts/publish.html#L4), [workouts/publish_preview.html:4](../app/frontend/templates/workouts/publish_preview.html#L4)

- [1-5](../app/frontend/templates/workouts/_publication.html#L1-L5) [workout-trail](#workout-trail)
- [6-40](../app/frontend/templates/workouts/_publication.html#L6-L40) [workout-advice-form](#workout-advice-form)
- [41-65](../app/frontend/templates/workouts/_publication.html#L41-L65) [workout-snapshot](#workout-snapshot)
- [66-84](../app/frontend/templates/workouts/_publication.html#L66-L84) [confirm-workout](#confirm-workout)

### `templates/workouts/_publication_info.html`

Referenced by [workouts/_preview.html:22](../app/frontend/templates/workouts/_preview.html#L22), [workouts/_publication.html:57](../app/frontend/templates/workouts/_publication.html#L57), [workouts/_template.html:15](../app/frontend/templates/workouts/_template.html#L15)

- [1-14](../app/frontend/templates/workouts/_publication_info.html#L1-L14) [workout-advice](#workout-advice)

### `templates/workouts/_reminder.html`

Referenced by [workouts/_settings.html:9](../app/frontend/templates/workouts/_settings.html#L9)

- [1-23](../app/frontend/templates/workouts/_reminder.html#L1-L23) [reminder-weekdays](#reminder-weekdays)
- [24-43](../app/frontend/templates/workouts/_reminder.html#L24-L43) [reminder-summary](#reminder-summary)
- [44-213](../app/frontend/templates/workouts/_reminder.html#L44-L213) [reminder-fields](#reminder-fields)
- [214-216](../app/frontend/templates/workouts/_reminder.html#L214-L216) [confirmation](#confirmation)

### `templates/workouts/_role.html`

Referenced by [workouts/_catalog_actions.html:47](../app/frontend/templates/workouts/_catalog_actions.html#L47)

- [1-2](../app/frontend/templates/workouts/_role.html#L1-L2) [copy-fields](#copy-fields)

### `templates/workouts/_settings.html`

Referenced by [workouts/detail.html:21](../app/frontend/templates/workouts/detail.html#L21)

- [1-15](../app/frontend/templates/workouts/_settings.html#L1-L15) [workout-settings](#workout-settings)
- [16-89](../app/frontend/templates/workouts/_settings.html#L16-L89) [workout-metadata](#workout-metadata)

### `templates/workouts/_summary.html`

Referenced by [workouts/_publication.html:54](../app/frontend/templates/workouts/_publication.html#L54), [workouts/_template.html:12](../app/frontend/templates/workouts/_template.html#L12)

- [1-48](../app/frontend/templates/workouts/_summary.html#L1-L48) [workout-cover](#workout-cover)
- [49-51](../app/frontend/templates/workouts/_summary.html#L49-L51) [workout-badge](#workout-badge)

### `templates/workouts/_targets.html`

Referenced by [workouts/_preview_position.html:40](../app/frontend/templates/workouts/_preview_position.html#L40)

- [1-13](../app/frontend/templates/workouts/_targets.html#L1-L13) [preview-targets](#preview-targets)

### `templates/workouts/_template.html`

Referenced by [routes/workout.py:412](../app/routes/workout.py#L412)

- [1-26](../app/frontend/templates/workouts/_template.html#L1-L26) [workout-template](#workout-template)
- [27-27](../app/frontend/templates/workouts/_template.html#L27-L27) [workout-template](#workout-template)

### `templates/workouts/detail.html`

Referenced by [routes/workout.py:259](../app/routes/workout.py#L259)

- [1-16](../app/frontend/templates/workouts/detail.html#L1-L16) [collection-heading](#collection-heading)
- [17-26](../app/frontend/templates/workouts/detail.html#L17-L26) [schedule-controls](#schedule-controls)
- [27-27](../app/frontend/templates/workouts/detail.html#L27-L27) [routine-cover](#routine-cover)
- [28-28](../app/frontend/templates/workouts/detail.html#L28-L28) [assign-workout](#assign-workout)
- [29-29](../app/frontend/templates/workouts/detail.html#L29-L29) [routine-latest](#routine-latest)
- [30-30](../app/frontend/templates/workouts/detail.html#L30-L30) [scheduled-copies](#scheduled-copies)
- [31-31](../app/frontend/templates/workouts/detail.html#L31-L31) [workout-settings](#workout-settings)
- [32-32](../app/frontend/templates/workouts/detail.html#L32-L32) [routine-layout](#routine-layout)
- [33-33](../app/frontend/templates/workouts/detail.html#L33-L33) [workout-settings](#workout-settings)
- [34-34](../app/frontend/templates/workouts/detail.html#L34-L34) [publish-workout-link](#publish-workout-link)
- [35-35](../app/frontend/templates/workouts/detail.html#L35-L35) [prescription-editor](#prescription-editor)
- [36-37](../app/frontend/templates/workouts/detail.html#L36-L37) [workout-management](#workout-management)

### `templates/workouts/discover.html`

Referenced by [routes/workout_publication.py:260](../app/routes/workout_publication.py#L260)

- [1-8](../app/frontend/templates/workouts/discover.html#L1-L8) [discover-navigation](#discover-navigation)
- [9-9](../app/frontend/templates/workouts/discover.html#L9-L9) [catalog-filters](#catalog-filters)
- [10-10](../app/frontend/templates/workouts/discover.html#L10-L10) [result-count](#result-count)
- [11-12](../app/frontend/templates/workouts/discover.html#L11-L12) [catalog-grid](#catalog-grid)

### `templates/workouts/list.html`

Referenced by [routes/workout.py:137](../app/routes/workout.py#L137)

- [1-8](../app/frontend/templates/workouts/list.html#L1-L8) [library-navigation](#library-navigation)
- [9-10](../app/frontend/templates/workouts/list.html#L9-L10) [library-search](#library-search)
- [11-12](../app/frontend/templates/workouts/list.html#L11-L12) [personal-grid](#personal-grid)
- [13-15](../app/frontend/templates/workouts/list.html#L13-L15) [library-empty](#library-empty)

### `templates/workouts/new.html`

Referenced by [routes/workout.py:496](../app/routes/workout.py#L496)

- [1-10](../app/frontend/templates/workouts/new.html#L1-L10) [workout-layout](#workout-layout)
- [11-13](../app/frontend/templates/workouts/new.html#L11-L13) [template-picker](#template-picker)
- [14-14](../app/frontend/templates/workouts/new.html#L14-L14) [draft-picker](#draft-picker)
- [15-16](../app/frontend/templates/workouts/new.html#L15-L16) [private-editor](#private-editor)
- [17-18](../app/frontend/templates/workouts/new.html#L17-L18) [preview-host](#preview-host)
- [19-20](../app/frontend/templates/workouts/new.html#L19-L20) [draft-symbols](#draft-symbols)

### `templates/workouts/next_targets.html`

Referenced by [routes/workout.py:556](../app/routes/workout.py#L556)

- [1-6](../app/frontend/templates/workouts/next_targets.html#L1-L6) [next-targets](#next-targets)
- [7-12](../app/frontend/templates/workouts/next_targets.html#L7-L12) [target-name](#target-name)
- [13-50](../app/frontend/templates/workouts/next_targets.html#L13-L50) [last-result](#last-result)
- [51-81](../app/frontend/templates/workouts/next_targets.html#L51-L81) [target-fields](#target-fields)
- [82-99](../app/frontend/templates/workouts/next_targets.html#L82-L99) [resistance-steps](#resistance-steps)
- [100-137](../app/frontend/templates/workouts/next_targets.html#L100-L137) [target-entry](#target-entry)
- [138-157](../app/frontend/templates/workouts/next_targets.html#L138-L157) [target-diff](#target-diff)
- [158-192](../app/frontend/templates/workouts/next_targets.html#L158-L192) [target-actions](#target-actions)
- [193-252](../app/frontend/templates/workouts/next_targets.html#L193-L252) [next-targets](#next-targets)

### `templates/workouts/publication.html`

Referenced by [routes/workout_publication.py:154](../app/routes/workout_publication.py#L154)

- [1-11](../app/frontend/templates/workouts/publication.html#L1-L11) [collection-heading](#collection-heading)
- [12-14](../app/frontend/templates/workouts/publication.html#L12-L14) [preview-sheet](#preview-sheet)

### `templates/workouts/publish.html`

Referenced by [routes/workout_publication.py:54](../app/routes/workout_publication.py#L54)

- [1-5](../app/frontend/templates/workouts/publish.html#L1-L5) [workout-trail](#workout-trail)
- [6-7](../app/frontend/templates/workouts/publish.html#L6-L7) [workout-advice-form](#workout-advice-form)

### `templates/workouts/publish_preview.html`

Referenced by [routes/workout_publication.py:104](../app/routes/workout_publication.py#L104)

- [1-5](../app/frontend/templates/workouts/publish_preview.html#L1-L5) [workout-trail](#workout-trail)
- [6-6](../app/frontend/templates/workouts/publish_preview.html#L6-L6) [workout-snapshot](#workout-snapshot)
- [7-8](../app/frontend/templates/workouts/publish_preview.html#L7-L8) [confirm-workout](#confirm-workout)

### `templates/workouts/published.html`

Referenced by [routes/workout_publication.py:235](../app/routes/workout_publication.py#L235)

- [1-8](../app/frontend/templates/workouts/published.html#L1-L8) [library-navigation](#library-navigation)
- [9-9](../app/frontend/templates/workouts/published.html#L9-L9) [library-search](#library-search)
- [10-11](../app/frontend/templates/workouts/published.html#L10-L11) [published-plans](#published-plans)
- [12-14](../app/frontend/templates/workouts/published.html#L12-L14) [library-empty](#library-empty)
- [15-16](../app/frontend/templates/workouts/published.html#L15-L16) [preview-host](#preview-host)

### `templates/workouts/review.html`

Referenced by [routes/workout.py:347](../app/routes/workout.py#L347)

- [1-4](../app/frontend/templates/workouts/review.html#L1-L4) [source-comparison](#source-comparison)
- [5-7](../app/frontend/templates/workouts/review.html#L5-L7) [source-decision](#source-decision)
- [8-19](../app/frontend/templates/workouts/review.html#L8-L19) [source-comparison](#source-comparison)
- [20-80](../app/frontend/templates/workouts/review.html#L20-L80) [source-version](#source-version)
- [81-99](../app/frontend/templates/workouts/review.html#L81-L99) [source-decision](#source-decision)

### `templates/workouts/saved.html`

Referenced by [routes/workout_publication.py:326](../app/routes/workout_publication.py#L326)

- [1-9](../app/frontend/templates/workouts/saved.html#L1-L9) [library-navigation](#library-navigation)
- [10-11](../app/frontend/templates/workouts/saved.html#L10-L11) [library-search](#library-search)
- [12-13](../app/frontend/templates/workouts/saved.html#L12-L13) [saved-grid](#saved-grid)
- [14-15](../app/frontend/templates/workouts/saved.html#L14-L15) [library-empty](#library-empty)
- [16-17](../app/frontend/templates/workouts/saved.html#L16-L17) [preview-host](#preview-host)
