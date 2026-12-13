# Chan Flex Training

Chan Flex organizes exercise into reusable training plans and records what a person does in each workout session.

## Language

### Planning

**Exercise**:
A named movement in the shared catalog, such as a barbell squat. It has a category, equipment, and any associated muscle groups.

**Muscle role**:
The part a muscle group plays in an **Exercise**, classified as primary, secondary, or tertiary.

**Program**:
A person's training plan containing **Workouts**, optionally with a duration in weeks.

**Workout**:
A reusable plan within a **Program** with an ordered list of **Workout Exercises**.
_Avoid_: Session, workout session

**Workout Exercise**:
An **Exercise** prescribed at a particular position in a **Workout**, with target sets and reps and optional rest time and notes.

**Workout prescription**:
The ordered **Workout Exercises** and their targets at the start of a **Workout Session**. Later edits to the **Workout** leave that session’s prescription unchanged.

### Recording

**Workout Session**:
One attempt by a person to perform a **Workout**.
_Avoid_: Workout when referring to the attempt itself

**Active Session**:
A **Workout Session** in progress. A person can resume, finish, or abandon it.

**Finished Session**:
A **Workout Session** the person has explicitly finished and can review in history. Some of its **Session Sets** may still be incomplete.

**Session Set**:
One numbered set for a **Workout Exercise** during a **Workout Session**. A completed set can record the weight used, reps performed, and any notes.

### Progress

**Training frequency**:
The number of **Finished Sessions** with at least one completed **Session Set** in a given period. Two such sessions on the same day count twice.

**Training volume**:
The sum of weight in kilograms multiplied by reps for each completed **Session Set** with both values recorded.

**Estimated one-rep max (1RM)**:
An estimate of the heaviest weight a person could lift once for an **Exercise**, based on the weight and reps of a completed **Session Set**.

**Personal record**:
A performance that strictly exceeds a person’s previous best for an **Exercise** on a particular measure across all **Programs** and **Workouts**. The first recorded value establishes a baseline.

**Training week**:
Monday through Sunday in the person’s chosen time zone. A qualifying **Finished Session** counts in the week it finished.

**Training streak**:
Consecutive **Training weeks** with at least one **Finished Session** containing a completed **Session Set**. A current streak remains alive through the end of the ongoing week.
