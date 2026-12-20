
from main import app, db, Exercise

exercises = [

    # CHEST - 10
    ("Chest", "Push-ups", "Bodyweight", "Beginner", "Keep your body straight and lower your chest towards the floor."),
    ("Chest", "Bench Press", "Barbell", "Intermediate", "Lower the bar towards your chest and press upward."),
    ("Chest", "Incline Dumbbell Press", "Dumbbells", "Intermediate", "Press dumbbells upward on an incline bench."),
    ("Chest", "Decline Bench Press", "Barbell", "Intermediate", "Press the bar upward on a decline bench."),
    ("Chest", "Dumbbell Fly", "Dumbbells", "Intermediate", "Open your arms slowly and bring the dumbbells together."),
    ("Chest", "Cable Crossover", "Cable Machine", "Intermediate", "Bring both cable handles together in front of your chest."),
    ("Chest", "Chest Dips", "Dip Bars", "Advanced", "Lower your body with control and push upward."),
    ("Chest", "Machine Chest Press", "Machine", "Beginner", "Push the machine handles forward and return slowly."),
    ("Chest", "Incline Push-ups", "Bench", "Beginner", "Place your hands on an elevated surface and perform push-ups."),
    ("Chest", "Pec Deck Fly", "Machine", "Beginner", "Bring the machine arms together in a controlled movement."),

    # BACK - 10
    ("Back", "Pull-ups", "Pull-up Bar", "Advanced", "Pull your body upward until your chin reaches the bar."),
    ("Back", "Lat Pulldown", "Cable Machine", "Beginner", "Pull the bar towards your upper chest."),
    ("Back", "Seated Cable Row", "Cable Machine", "Beginner", "Pull the handle towards your abdomen."),
    ("Back", "Bent Over Barbell Row", "Barbell", "Intermediate", "Hinge at your hips and pull the bar towards your waist."),
    ("Back", "One Arm Dumbbell Row", "Dumbbell", "Beginner", "Pull a dumbbell towards your hip while supporting your body."),
    ("Back", "T-Bar Row", "T-Bar Machine", "Intermediate", "Pull the handle towards your torso."),
    ("Back", "Straight Arm Pulldown", "Cable Machine", "Beginner", "Pull the cable down while keeping your arms nearly straight."),
    ("Back", "Inverted Row", "Bar", "Intermediate", "Pull your chest towards the bar while keeping your body straight."),
    ("Back", "Chest Supported Row", "Dumbbells", "Beginner", "Pull dumbbells towards your body with your chest supported."),
    ("Back", "Back Extension", "Back Extension Bench", "Beginner", "Raise your torso using controlled hip and back movement."),

    # SHOULDERS - 10
    ("Shoulders", "Dumbbell Shoulder Press", "Dumbbells", "Beginner", "Press dumbbells overhead without arching your back."),
    ("Shoulders", "Barbell Overhead Press", "Barbell", "Intermediate", "Press the bar overhead with a stable torso."),
    ("Shoulders", "Dumbbell Lateral Raise", "Dumbbells", "Beginner", "Raise dumbbells out to your sides with control."),
    ("Shoulders", "Front Raise", "Dumbbells", "Beginner", "Raise your arms forward to shoulder height."),
    ("Shoulders", "Reverse Pec Deck", "Machine", "Beginner", "Move your arms outward to target the rear shoulders."),
    ("Shoulders", "Face Pull", "Cable Machine", "Beginner", "Pull the rope towards your face with elbows out."),
    ("Shoulders", "Arnold Press", "Dumbbells", "Intermediate", "Rotate your palms while pressing dumbbells overhead."),
    ("Shoulders", "Upright Row", "Barbell", "Intermediate", "Pull the bar upward close to your body."),
    ("Shoulders", "Cable Lateral Raise", "Cable Machine", "Intermediate", "Raise one arm sideways against cable resistance."),
    ("Shoulders", "Rear Delt Dumbbell Fly", "Dumbbells", "Beginner", "Raise your arms sideways while hinged forward."),

    # BICEPS - 10
    ("Biceps", "Dumbbell Bicep Curl", "Dumbbells", "Beginner", "Curl dumbbells upward without swinging your body."),
    ("Biceps", "Barbell Curl", "Barbell", "Beginner", "Curl the bar towards your shoulders."),
    ("Biceps", "Hammer Curl", "Dumbbells", "Beginner", "Curl dumbbells with palms facing each other."),
    ("Biceps", "Preacher Curl", "Preacher Bench", "Intermediate", "Curl the weight while keeping your upper arms supported."),
    ("Biceps", "Concentration Curl", "Dumbbell", "Beginner", "Curl one dumbbell while seated with your elbow supported."),
    ("Biceps", "Cable Bicep Curl", "Cable Machine", "Beginner", "Curl the cable handle towards your shoulders."),
    ("Biceps", "Incline Dumbbell Curl", "Dumbbells", "Intermediate", "Curl dumbbells while seated on an incline bench."),
    ("Biceps", "Reverse Curl", "Barbell", "Intermediate", "Curl the bar using an overhand grip."),
    ("Biceps", "Spider Curl", "Dumbbells", "Intermediate", "Curl dumbbells while leaning forward on an incline bench."),
    ("Biceps", "Zottman Curl", "Dumbbells", "Intermediate", "Curl upward and rotate your wrists before lowering."),

    # TRICEPS - 10
    ("Triceps", "Tricep Pushdown", "Cable Machine", "Beginner", "Push the cable handle down while keeping elbows close."),
    ("Triceps", "Overhead Tricep Extension", "Dumbbell", "Beginner", "Lower the weight behind your head and extend your arms."),
    ("Triceps", "Close Grip Bench Press", "Barbell", "Intermediate", "Press the bar using a closer hand position."),
    ("Triceps", "Bench Dips", "Bench", "Intermediate", "Lower your body with control and push back up."),
    ("Triceps", "Skull Crushers", "EZ Bar", "Intermediate", "Bend your elbows to lower the weight towards your forehead."),
    ("Triceps", "Rope Pushdown", "Cable Machine", "Beginner", "Push the rope down and separate the ends slightly."),
    ("Triceps", "Diamond Push-ups", "Bodyweight", "Advanced", "Perform push-ups with your hands close together."),
    ("Triceps", "Single Arm Cable Extension", "Cable Machine", "Beginner", "Extend one arm downward while keeping your elbow stable."),
    ("Triceps", "Dumbbell Kickback", "Dumbbells", "Beginner", "Extend your arm backward while keeping your upper arm still."),
    ("Triceps", "Reverse Grip Pushdown", "Cable Machine", "Intermediate", "Push the cable down using an underhand grip."),

    # LEGS - 10
    ("Legs", "Bodyweight Squat", "Bodyweight", "Beginner", "Lower your hips while keeping your chest upright."),
    ("Legs", "Barbell Back Squat", "Barbell", "Intermediate", "Squat with the bar supported across your upper back."),
    ("Legs", "Goblet Squat", "Dumbbell", "Beginner", "Hold a dumbbell at your chest and perform a squat."),
    ("Legs", "Leg Press", "Machine", "Beginner", "Push the platform away without locking your knees."),
    ("Legs", "Walking Lunges", "Bodyweight", "Beginner", "Step forward and lower your hips under control."),
    ("Legs", "Romanian Deadlift", "Barbell", "Intermediate", "Hinge at your hips while keeping your back neutral."),
    ("Legs", "Leg Extension", "Machine", "Beginner", "Extend your knees to raise the machine pad."),
    ("Legs", "Leg Curl", "Machine", "Beginner", "Bend your knees to bring the machine pad towards you."),
    ("Legs", "Bulgarian Split Squat", "Dumbbells", "Advanced", "Perform a split squat with your rear foot elevated."),
    ("Legs", "Step-ups", "Bench", "Beginner", "Step onto a stable platform and stand tall."),

    # ABS - 10
    ("Abs", "Crunches", "Bodyweight", "Beginner", "Lift your shoulders gently while keeping your lower back supported."),
    ("Abs", "Plank", "Bodyweight", "Beginner", "Hold a straight body position supported by your forearms."),
    ("Abs", "Reverse Crunch", "Bodyweight", "Beginner", "Bring your knees towards your chest with control."),
    ("Abs", "Bicycle Crunch", "Bodyweight", "Beginner", "Alternate bringing your elbow towards the opposite knee."),
    ("Abs", "Leg Raises", "Bodyweight", "Intermediate", "Raise your legs while controlling your lower back."),
    ("Abs", "Mountain Climbers", "Bodyweight", "Beginner", "Alternate driving your knees towards your chest."),
    ("Abs", "Russian Twist", "Bodyweight", "Beginner", "Rotate your torso from side to side."),
    ("Abs", "Dead Bug", "Bodyweight", "Beginner", "Extend opposite arms and legs while keeping your core stable."),
    ("Abs", "Cable Crunch", "Cable Machine", "Intermediate", "Curl your torso downward against cable resistance."),
    ("Abs", "Side Plank", "Bodyweight", "Beginner", "Hold your body sideways using one forearm."),

    # CALVES - 10
    ("Calves", "Standing Calf Raise", "Machine", "Beginner", "Rise onto your toes and lower your heels slowly."),
    ("Calves", "Seated Calf Raise", "Machine", "Beginner", "Raise your heels while seated under resistance."),
    ("Calves", "Single Leg Calf Raise", "Bodyweight", "Beginner", "Raise one heel at a time while balancing."),
    ("Calves", "Leg Press Calf Raise", "Leg Press Machine", "Beginner", "Push through your toes on the leg press platform."),
    ("Calves", "Dumbbell Calf Raise", "Dumbbells", "Beginner", "Hold dumbbells and raise your heels."),
    ("Calves", "Donkey Calf Raise", "Machine", "Intermediate", "Raise your heels while leaning forward against support."),
    ("Calves", "Smith Machine Calf Raise", "Smith Machine", "Intermediate", "Raise your heels with the bar supported."),
    ("Calves", "Farmer Walk on Toes", "Dumbbells", "Intermediate", "Walk carefully on your toes while holding light weights."),
    ("Calves", "Calf Raise on Step", "Step", "Beginner", "Raise and lower your heels through a comfortable range."),
    ("Calves", "Bent Knee Calf Raise", "Bodyweight", "Beginner", "Keep your knees slightly bent while raising your heels.")
]


with app.app_context():

    db.create_all()

    added = 0
    skipped = 0

    for muscle, name, equipment, difficulty, instructions in exercises:

        existing = Exercise.query.filter_by(name=name).first()

        if existing:
            skipped += 1
            continue

        exercise = Exercise(
            name=name,
            muscle_group=muscle,
            equipment=equipment,
            difficulty=difficulty,
            instructions=instructions
        )

        db.session.add(exercise)
        added += 1

    db.session.commit()

    print("--------------------------------")
    print("FITTRACK WORKOUT DATABASE")
    print("--------------------------------")
    print("Exercises added:", added)
    print("Already existing:", skipped)
    print("Total exercises:", Exercise.query.count())
    print("--------------------------------")
