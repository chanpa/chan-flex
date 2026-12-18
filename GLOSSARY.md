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
A training plan containing **Workouts**, optionally with a duration in weeks. A person's own plan is private by default.

**Program Catalog**:
The collection of **Official Programs** and **Community Programs** available to all signed-in people.

**Official Program**:
A **Program** Chan Flex provides in the **Program Catalog** for everyone to discover and follow.

**Equipment requirements**:
Everything needed to perform an **Exercise**, including accessories such as a pull-up bar for a Pull-Up.

**Equipment preset**:
A predefined set of available equipment. A **Program** fits the preset when every position in every **Workout** has at least one **Exercise** the person can perform with that equipment.

**Barbell setup**:
A barbell, plates, a rack and an adjustable bench, plus bodyweight movements that need no additional equipment.

**Dumbbell setup**:
Dumbbells and an adjustable bench, plus bodyweight movements that need no additional equipment.

**Community Program**:
A snapshot of a person's **Program** shared in the **Program Catalog**. It changes only when the author explicitly updates the publication.

**Public display name**:
The name an author chooses to identify themselves on **Community Programs** and in credits for variations.

**Program variation**:
A **Community Program** adapted from another **Program** in the **Program Catalog**. It credits the source **Program** and its author.

**Saved Program**:
A bookmark that points to the latest published version of a **Program** in the **Program Catalog**.
_Avoid_: Interested

**Followed Program**:
A personal **Program** someone currently trains with, either created by them or copied from the **Program Catalog**. A person can follow several different **Programs** at once.

**Archived Program**:
A personal **Program** set aside from training and editing. It retains edits and training history and can be restored. A person can stop following a Program they created and keep it available for editing without archiving it.

**Training goal**:
An outcome a **Program** aims to support. A **Program** can target several goals, such as strength and muscle growth.

**Experience level**:
The recommended training background for a **Program**, expressed as beginner, intermediate, advanced or all levels.

**Recommended training frequency**:
The number or range of **Workouts** recommended per week for a **Program**. The same **Workout** can occur several times in a week.

**Workout sequence**:
The repeating order of **Workouts** in a **Program**, independent of weekdays.

**Personal schedule**:
A person's optional assignment of **Workouts** to weekdays for a **Followed Program**.

**Recommended rest days**:
The suggested number of days off between **Workout Sessions** in a **Program**.

**Program Run**:
One attempt to complete a personal **Program**. A person can repeat the same **Program** across several runs.

**Program start date**:
The date the first **Finished Session** in a **Program Run** began. The date is provisional during the first **Active Session** and becomes fixed on finishing it.

**Program week**:
A seven-day period counted from the **Program start date**, excluding time paused. It can begin on any day of a **Training week**.

**Paused Run**:
A temporarily suspended **Program Run** whose **Program week** stops advancing until the person resumes it.

**Stopped Run**:
A **Program Run** the person ended early without marking it complete.

**Completed Run**:
A **Program Run** the person explicitly marked complete, regardless of planned duration.

**Next Workout**:
The suggested **Workout** following the most recently completed **Workout** in the **Program Run**, wrapping back to the first after the last.

**Workout**:
A reusable plan within a **Program** with an ordered list of **Workout Exercises**.
_Avoid_: Session, workout session

**Alternative group**:
Two or more **Workout Exercises** explicitly prescribed at the same position. Each has its own targets and notes. The group moves together. Starting a **Workout Session** captures the options. Choosing one during training makes its prescription available to record.

**Remembered choice**:
The **Workout Exercise** a person most recently performed in the same **Alternative group** in a **Finished Session**. It is preselected while available if it fits the person’s preferred setup or they have no setup preference.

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
