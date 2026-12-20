
document.addEventListener("DOMContentLoaded", function () {

    // =========================================
    // ELEMENTS
    // =========================================

    const selectedExercises = [];

    const selectedContainer =
        document.getElementById("selectedExercises");

    const hiddenInput =
        document.getElementById("selectedExercisesInput");

    const durationInput =
        document.getElementById("duration");

    const caloriesInput =
        document.getElementById("calories");

    const workoutForm =
        document.getElementById("workoutForm");

    // Get body weight from the workout form.
    // No Flask/Jinja code is used in this JS file.

    const bodyWeight = workoutForm
        ? Number(workoutForm.dataset.weight) || 70
        : 70;


    // =========================================
    // WORKOUT SPLIT SCHEDULES
    // =========================================

    const schedules = {

        "Upper Lower Split":
            "Monday: Upper Body | Tuesday: Lower Body | Wednesday: Rest | Thursday: Upper Body | Friday: Lower Body | Weekend: Recovery",

        "Push Pull Legs":
            "Monday: Push | Tuesday: Pull | Wednesday: Legs | Thursday: Rest | Friday: Push | Saturday: Pull | Sunday: Rest",

        "Full Body Split":
            "Monday: Full Body | Tuesday: Rest | Wednesday: Full Body | Thursday: Rest | Friday: Full Body | Weekend: Recovery"

    };

    document.querySelectorAll(".split-card").forEach(card => {

        card.addEventListener("click", function () {

            document.querySelectorAll(".split-card").forEach(item => {
                item.classList.remove("selected", "active");
            });

            this.classList.add("selected");

            const split = this.dataset.split;

            const scheduleDisplay =
                document.getElementById("scheduleDisplay");

            if (scheduleDisplay) {
                scheduleDisplay.textContent =
                    schedules[split] || "";
            }

        });

    });


    // =========================================
    // EXERCISE FILTERS
    // =========================================

    document.querySelectorAll(".filter-btn").forEach(button => {

        button.addEventListener("click", function () {

            document.querySelectorAll(".filter-btn").forEach(item => {
                item.classList.remove("active");
            });

            this.classList.add("active");

            const filter = this.dataset.filter;

            document.querySelectorAll(
                ".exercise-library-card"
            ).forEach(card => {

                const category = card.dataset.category;

                card.style.display =
                    filter === "all" || category === filter
                        ? ""
                        : "none";

            });

        });

    });


    // =========================================
    // UPDATE HIDDEN DATABASE INPUT
    // =========================================

    function updateHiddenInput() {

        if (hiddenInput) {
            hiddenInput.value = JSON.stringify(selectedExercises);
        }

    }


    // =========================================
    // AUTOMATIC CALORIE CALCULATION
    // =========================================

    function calculateCalories() {

        if (!durationInput || !caloriesInput) return;

        const duration = Number(durationInput.value);

        const metValues = {
            "Chest": 5.0,
            "Back": 5.0,
            "Shoulders": 4.5,
            "Biceps": 3.5,
            "Triceps": 3.5,
            "Arms": 3.5,
            "Legs": 6.0,
            "Abs": 3.8,
            "Calves": 4.0
        };

        let averageMET = 5.0;

        if (selectedExercises.length > 0) {

            const totalMET = selectedExercises.reduce(
                (total, exercise) => {
                    return total +
                        (metValues[exercise.category] || 5.0);
                },
                0
            );

            averageMET =
                totalMET / selectedExercises.length;

        }

        if (
            duration > 0 &&
            duration <= 600 &&
            bodyWeight > 0
        ) {

            const calories =
                (averageMET * 3.5 * bodyWeight / 200) *
                duration;

            caloriesInput.value = Math.round(calories);

        } else {

            caloriesInput.value = "";

        }

    }

    if (durationInput) {
        durationInput.addEventListener(
            "input",
            calculateCalories
        );
    }


    // =========================================
    // DISPLAY SELECTED EXERCISES
    // =========================================

    function displaySelectedExercises() {

        if (!selectedContainer) return;

        selectedContainer.innerHTML = "";

        if (selectedExercises.length === 0) {

            const empty = document.createElement("p");

            empty.className = "empty-workout";

            empty.textContent =
                "No exercises selected yet.";

            selectedContainer.appendChild(empty);

        } else {

            selectedExercises.forEach((exercise, index) => {

                const card = document.createElement("div");

                card.className = "selected-exercise-card";

                const information =
                    document.createElement("span");

                information.textContent =
                    exercise.name + " | " +
                    exercise.category + " | " +
                    exercise.sets + " sets × " +
                    exercise.reps + " reps";

                const remove =
                    document.createElement("button");

                remove.type = "button";

                remove.className = "remove-exercise-btn";

                remove.textContent = "Remove";

                remove.addEventListener("click", function () {

                    selectedExercises.splice(index, 1);

                    displaySelectedExercises();

                });

                card.appendChild(information);

                card.appendChild(remove);

                selectedContainer.appendChild(card);

            });

        }

        updateHiddenInput();

        calculateCalories();

    }


    // =========================================
    // ADD EXERCISES
    // =========================================

    document.querySelectorAll(
        ".add-exercise-btn"
    ).forEach(button => {

        button.addEventListener("click", function () {

            const card = this.closest(
                ".exercise-library-card"
            );

            if (!card) return;

            const sets = Number(
                card.querySelector(".exercise-sets").value
            );

            const reps = Number(
                card.querySelector(".exercise-reps").value
            );

            if (
                !Number.isInteger(sets) ||
                sets < 1 || sets > 20 ||
                !Number.isInteger(reps) ||
                reps < 1 || reps > 300
            ) {

                alert("Please enter valid sets and reps.");

                return;

            }

            const name = this.dataset.name;

            const category = this.dataset.category;

            const alreadySelected =
                selectedExercises.some(exercise =>
                    exercise.name === name
                );

            if (alreadySelected) {

                alert("This exercise is already selected.");

                return;

            }

            selectedExercises.push({

                name: name,

                category: category,

                sets: sets,

                reps: reps

            });

            displaySelectedExercises();

        });

    });


    // =========================================
    // CLEAR ALL EXERCISES
    // =========================================

    const clearButton =
        document.getElementById("clearExercises");

    if (clearButton) {

        clearButton.addEventListener("click", function () {

            selectedExercises.length = 0;

            displaySelectedExercises();

        });

    }


    // =========================================
    // SAVE WORKOUT
    // =========================================

    if (workoutForm) {

        workoutForm.addEventListener("submit", function (event) {

            const workoutName =
                document.getElementById("workoutName");

            const duration = Number(durationInput.value);

            if (!workoutName.value.trim()) {

                event.preventDefault();

                alert("Please enter a workout name.");

                return;

            }

            if (
                selectedExercises.length === 0
            ) {

                event.preventDefault();

                alert("Please select at least one exercise.");

                return;

            }

            if (
                !Number.isInteger(duration) ||
                duration < 1 ||
                duration > 600
            ) {

                event.preventDefault();

                alert("Enter a valid workout duration.");

                return;

            }

            updateHiddenInput();

        });

    }


    // =========================================
    // INITIAL DISPLAY
    // =========================================

    displaySelectedExercises();

});
