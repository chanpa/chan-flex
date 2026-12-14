# Chan Flex Training

Chan Flex organizes exercise into reusable training plans and records what a person does in each workout session.

## Language

### Planning

**Exercise**:
A named movement in the shared catalog, such as a barbell squat. Its **Exercise type** determines which details describe it.

**Exercise type**:
The distinction between strength and cardio that determines how an **Exercise** is planned and recorded.

**Strength Exercise**:
An **Exercise** classified by strength category, equipment and muscle groups and prescribed in sets and reps.

**Cardio Exercise**:
An **Exercise** such as running or cycling whose performance is recorded by duration. Equipment is optional, and the **Activity type** determines which additional measurements apply, such as distance for running or incline for treadmill walking.

**Activity type**:
The kind of activity a **Cardio Exercise** represents. It determines which measurements and targets apply, so treadmill walking and treadmill running share the treadmill type. For Other, the person adding the **Cardio Exercise** chooses its supported measurements.

**Muscle role**:
The part a muscle group plays in an **Exercise**, classified as primary, secondary, or tertiary.

**Program**:
A person's training plan containing **Workouts**, optionally with a duration in weeks.

**Workout**:
A reusable plan within a **Program** with an ordered list of **Workout Exercises**.
_Avoid_: Session, workout session

**Workout Exercise**:
An **Exercise** prescribed at a particular position in a **Workout**, with training targets and optional notes. Strength targets include sets and reps, with optional rest time.

**Cardio target**:
A planned duration, distance, or both for one occurrence of a **Cardio Exercise** in a **Workout**. A distance target requires an **Activity type** that supports distance, and additional targets can specify applicable measurements such as treadmill incline.

**Workout prescription**:
The ordered **Workout Exercises** and their targets at the start of a **Workout Session**. Later edits to the **Workout** leave that session’s prescription unchanged.

### Recording

**Workout Session**:
One attempt by a person to perform a **Workout**.
_Avoid_: Workout when referring to the attempt itself

**Active Session**:
A **Workout Session** in progress. A person can resume, finish, or abandon it.

**Finished Session**:
A **Workout Session** the person has explicitly finished and can review in history. It can include unfinished strength sets and cardio exercises.

**Session Set**:
One numbered strength set for a **Workout Exercise** during a **Workout Session**. A completed set can record the weight used, reps performed, and any notes.

**Cardio result**:
The performance recorded for one occurrence of a **Cardio Exercise** in a **Workout Session**. A positive duration establishes completion even if the person fell short of the **Cardio target**.

**Cardio timer**:
A stopwatch for one occurrence of a **Cardio Exercise**. Only one can run at a time within an **Active Session**.

**Cardio duration**:
The sum of recorded **Cardio result** durations in a **Workout Session**, independent of the session’s elapsed time.

### Progress

**Training frequency**:
The number of **Finished Sessions** with at least one completed **Session Set** or **Cardio result** in a given period. Two such sessions on the same day count twice.

**Training volume**:
The sum of weight in kilograms multiplied by reps for each completed **Session Set** with both values recorded.

**Estimated one-rep max (1RM)**:
An estimate of the heaviest weight a person could lift once for an **Exercise**, based on the weight and reps of a completed **Session Set**.

**Personal record**:
A performance that strictly improves on a person’s previous best for an **Exercise** on a particular measure across all **Programs** and **Workouts**. The first recorded value establishes a baseline.

**Distance record**:
A **Personal record** for the shortest duration over a particular milestone distance for a **Cardio Exercise**. Only a **Cardio result** covering exactly that distance qualifies.

**Training week**:
Monday through Sunday in the person’s chosen time zone. A qualifying **Finished Session** counts in the week it finished.

**Training streak**:
Consecutive **Training weeks** with at least one **Finished Session** containing a completed **Session Set** or **Cardio result**. A current streak remains alive through the end of the ongoing week.
