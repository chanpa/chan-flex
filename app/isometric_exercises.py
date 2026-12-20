"""Official holds. Body area and tendon describe focus independently of muscle roles."""

from dataclasses import dataclass

from app.db.models.exercise import Equipment, ExerciseCategory, MuscleGroup, MuscleRole


@dataclass(frozen=True)
class Focus:
    area: str
    tendon: str
    muscle: MuscleGroup


KNEE = Focus("Knee", "Patellar", MuscleGroup.QUADS)
CALF = Focus("Lower leg", "Achilles", MuscleGroup.CALF)
PRESS = Focus("Shoulder", "Pectoralis major", MuscleGroup.CHEST)
ROTATION = Focus("Shoulder", "Rotator cuff", MuscleGroup.REAR_DELTS)
CURL = Focus("Elbow and forearm", "Distal biceps", MuscleGroup.BICEPS)
EXTENSION = Focus("Elbow and forearm", "Common extensor", MuscleGroup.FOREARMS)
FLEXION = Focus("Elbow and forearm", "Common flexor", MuscleGroup.FOREARMS)
PUSHDOWN = Focus("Elbow and forearm", "Triceps", MuscleGroup.TRICEPS)


@dataclass(frozen=True)
class Hold:
    key: str
    name: str
    focus: Focus
    equipment: Equipment
    items: tuple[str, ...]
    start: str
    resistance: str
    avoid: str
    easier: str = "Use less weight"
    harder: str = "Increase the weight slightly"

    def definition(self) -> dict:
        guidance = (
            self.focus.area,
            self.focus.tendon,
            self.start,
            self.resistance,
            self.avoid,
            self.easier,
            self.harder,
        )
        if not all(isinstance(value, str) and value.strip() for value in guidance):
            raise ValueError(f"Incomplete hold guidance for {self.key!r}")
        return {
            "key": self.key,
            "name": self.name,
            "category": ExerciseCategory.STRENGTH,
            "strength_unit": "seconds",
            "equipment": self.equipment,
            "requirements": list(self.items),
            "description": f"Isometric · Body area: {self.focus.area} · Tendon target: {self.focus.tendon}",
            "instructions": (
                f"Start: {self.start}.\n"
                f"Resistance: {self.resistance}. Maintain a manageable effort and stop before failure.\n"
                "Breathing: Breathe steadily throughout the hold.\n"
                f"Avoid: {self.avoid}.\n"
                f"Easier: {self.easier}.\nHarder: {self.harder}."
            ),
            "video_url": "",
            "muscles": [(self.focus.muscle, MuscleRole.PRIMARY)],
        }


HOLDS = (
    Hold(
        "Leg Extension Hold",
        "Leg Extension Hold",
        KNEE,
        Equipment.MACHINE,
        ("leg_extension",),
        "Sit with knees aligned to the machine pivot and the pad above your ankles",
        "Lift the pad until your knees are about 60° from straight and keep it still",
        "Lifting your hips or kicking the pad",
    ),
    Hold(
        "Wall Sit",
        "Wall Sit",
        KNEE,
        Equipment.BODYWEIGHT,
        (),
        "Rest your back against a sturdy wall with feet forward, hip-width apart",
        "Slide down to about 60° of knee bend and press both feet into the floor",
        "Knees collapsing inward or feet slipping",
        "Stay higher on the wall",
        "Slide a little lower with heels grounded",
    ),
    Hold(
        "Spanish Squat Hold",
        "Spanish Squat Hold",
        KNEE,
        Equipment.RESISTANCE_BAND,
        ("resistance_band", "band_anchor"),
        "Secure a strong loop band to a fixed load-rated anchor at knee height. Face it, place the loop behind both knees and step back until taut",
        "Sit back to about 60° of knee bend with upright shins, pressing back against the band",
        "An unstable anchor, a damaged band or leaning forward",
        "Use a shallower squat",
        "Sit slightly deeper with heels down",
    ),
    Hold(
        "Standing Calf Raise Hold",
        "Standing Calf Raise Hold",
        CALF,
        Equipment.BODYWEIGHT,
        (),
        "Stand on level ground with parallel feet and knees straight but unlocked",
        "Rise halfway onto both forefeet and keep heels level against bodyweight",
        "Rolling onto the outer toes",
        "Raise heels less",
        "Shift a little more weight to one foot, then switch",
    ),
    Hold(
        "Single-Leg Calf Raise Hold",
        "Single-Leg Calf Raise Hold",
        CALF,
        Equipment.BODYWEIGHT,
        (),
        "Stand beside a sturdy wall for fingertip balance with the working knee nearly straight",
        "Lift the other foot and rise halfway onto the working forefoot. Hold, then switch sides",
        "Letting the ankle roll outward",
        "Leave the other toes down for support",
        "Reduce fingertip support",
    ),
    Hold(
        "Dumbbell Calf Raise Hold",
        "Dumbbell Calf Raise Hold",
        CALF,
        Equipment.DUMBBELL,
        ("dumbbell",),
        "Stand tall with dumbbells at your sides and knees nearly straight",
        "Lift both heels halfway and stay balanced over the balls of your feet",
        "Swinging the weights or rocking forward",
    ),
    Hold(
        "Bent-Knee Calf Raise Hold",
        "Bent-Knee Calf Raise Hold",
        CALF,
        Equipment.BODYWEIGHT,
        (),
        "Face a sturdy wall with fingertips touching it and bend both knees about 30°",
        "Raise both heels halfway and keep the knees bent against bodyweight",
        "Straightening the knees or leaning on your hands",
        "Start with a smaller heel lift",
        "Shift more weight onto one foot, then switch",
    ),
    Hold(
        "Seated Calf Raise Hold",
        "Seated Calf Raise Hold",
        CALF,
        Equipment.MACHINE,
        ("seated_calf_raise",),
        "Sit at the machine with knees at 90°, pads on the lower thighs and forefeet on the platform",
        "Lift the pads with your heels, release the safety and hold midway up. Re-engage the safety before exiting",
        "Bouncing or sliding your feet off the platform",
    ),
    Hold(
        "Push-Up Hold",
        "Push-Up Hold",
        PRESS,
        Equipment.BODYWEIGHT,
        (),
        "Start in a high plank with hands just wider than shoulders, elbows angled about 45° away from your sides",
        "Lower halfway and push into the floor to keep your body still",
        "Sagging hips or flaring elbows",
        "Keep both knees on the floor",
        "Hold slightly closer to the floor",
    ),
    Hold(
        "Wall Press Hold",
        "Wall Press Hold",
        PRESS,
        Equipment.BODYWEIGHT,
        (),
        "Face a sturdy wall with palms at chest height and feet a step back on a nonslip surface",
        "Lean in with elbows bent about 45° and press into the wall to hold your body in line",
        "Shrugging or arching your back",
        "Step closer",
        "Step slightly farther away",
    ),
    Hold(
        "Dumbbell Bench Press Hold",
        "Dumbbell Bench Press Hold",
        PRESS,
        Equipment.DUMBBELL,
        ("dumbbell", "bench"),
        "Lie on a flat bench with feet planted and light dumbbells over your chest",
        "Lower halfway with upper arms about 45° from your sides and hold the weights above your elbows",
        "Letting wrists fold back or weights drift toward your face",
    ),
    Hold(
        "Wall External Rotation Hold",
        "Wall External Rotation Hold",
        ROTATION,
        Equipment.BODYWEIGHT,
        (),
        "Stand sideways to a sturdy wall, near elbow at your side bent 90°, forearm forward",
        "Press the back of your hand outward into the wall without moving. Repeat on the other side",
        "Twisting the torso or lifting the elbow",
        "Press more gently",
        "Gradually press more firmly",
    ),
    Hold(
        "Cable External Rotation Hold",
        "Cable External Rotation Hold",
        ROTATION,
        Equipment.CABLE,
        ("cable", "cable_handle"),
        "Stand sideways to an elbow-height pulley. Take the handle in the far hand, elbow tucked and bent 90°",
        "Rotate outward until the forearm points forward and resist the inward pull. Switch sides",
        "Turning your trunk or moving the elbow away from your side",
    ),
    Hold(
        "Dumbbell Curl Hold",
        "Dumbbell Curl Hold",
        CURL,
        Equipment.DUMBBELL,
        ("dumbbell",),
        "Stand with a dumbbell in each hand, palms forward and upper arms at your sides",
        "Curl to a 90° elbow bend and keep both forearms horizontal against the weights",
        "Leaning back or bending the wrists",
    ),
    Hold(
        "Cable Curl Hold",
        "Cable Curl Hold",
        CURL,
        Equipment.CABLE,
        ("cable", "cable_handle"),
        "Face a low pulley with the handle in one hand, palm up and elbow by your ribs",
        "Curl until your elbow bends 90° and resist the downward pull. Switch sides",
        "Swinging the shoulder forward",
    ),
    Hold(
        "Self-Resisted Curl Hold",
        "Self-Resisted Curl Hold",
        CURL,
        Equipment.BODYWEIGHT,
        (),
        "Stand with one elbow at your side bent 90°, palm up",
        "Try to curl while pressing down on your forearm with the opposite hand. Match forces and switch sides",
        "Bending the wrist or shrugging",
        "Apply less hand pressure",
        "Increase opposing pressure gradually",
    ),
    Hold(
        "Dumbbell Wrist Extension Hold",
        "Dumbbell Wrist Extension Hold",
        EXTENSION,
        Equipment.DUMBBELL,
        ("dumbbell",),
        "In a shallow hip hinge brace your forearm on your thigh, palm down, wrist straight beyond the knee",
        "Hold a light dumbbell level by resisting wrist flexion. Repeat on the other side",
        "Lifting the elbow or bending the wrist back",
    ),
    Hold(
        "Self-Resisted Wrist Extension",
        "Self-Resisted Wrist Extension",
        EXTENSION,
        Equipment.BODYWEIGHT,
        (),
        "Bend one elbow 90° at your side with palm down and wrist straight",
        "Try to lift the knuckles against your opposite hand pressing down. Match forces and switch sides",
        "Moving the whole forearm",
        "Press more lightly",
        "Increase hand pressure gradually",
    ),
    Hold(
        "Dumbbell Wrist Flexion Hold",
        "Dumbbell Wrist Flexion Hold",
        FLEXION,
        Equipment.DUMBBELL,
        ("dumbbell",),
        "In a shallow hip hinge brace your forearm on your thigh, palm up, wrist straight beyond the knee",
        "Hold a light dumbbell level by resisting wrist extension. Repeat on the other side",
        "Curling the fingers instead of keeping the wrist steady",
    ),
    Hold(
        "Self-Resisted Wrist Flexion",
        "Self-Resisted Wrist Flexion",
        FLEXION,
        Equipment.BODYWEIGHT,
        (),
        "Bend one elbow 90° at your side with palm up and wrist straight",
        "Try to curl your palm upward against your opposite hand pressing down. Match forces and switch sides",
        "Lifting the elbow",
        "Press more lightly",
        "Increase hand pressure gradually",
    ),
    Hold(
        "Cable Triceps Pushdown Hold",
        "Cable Triceps Pushdown Hold",
        PUSHDOWN,
        Equipment.CABLE,
        ("cable", "pushdown_attachment"),
        "Face a high pulley gripping a pushdown bar or rope with elbows tucked",
        "Press down until your elbows are bent about 90° and resist the upward pull",
        "Leaning bodyweight onto the attachment or letting elbows drift",
    ),
)
