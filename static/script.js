
const styleForm = document.getElementById("styleForm");

styleForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const occasion = document.getElementById("occasion").value;
    const gender = document.getElementById("gender").value;
    const fashionStyle = document.getElementById("fashionStyle").value;
    const budget = document.getElementById("budget").value;

    const colors = Array.from(
        document.querySelectorAll('input[name="color"]:checked')
    ).map(item => item.value);

    if (!occasion || !gender || !fashionStyle || !budget || colors.length === 0) {
        alert("Please complete all your preferences!");
        return;
    }

    const results = document.getElementById("results");
    const outfitResult = document.getElementById("outfitResult");
    const submitButton = styleForm.querySelector('button[type="submit"]');

    // Show loading message
    results.style.display = "block";
    outfitResult.innerHTML = `
        <p>✨ Creating your personalized outfit...</p>
        <p>Please wait. AI image generation may take a little time.</p>
    `;

    submitButton.disabled = true;
    submitButton.textContent = "Generating...";

    try {
        const response = await fetch("/generate-outfit", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                occasion: occasion,
                gender: gender,
                fashionStyle: fashionStyle,
                colors: colors,
                budget: budget
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Image generation failed.");
        }

        outfitResult.innerHTML = `
            <h3>Your AI-Generated Outfit ✨</h3>

            <p><strong>Occasion:</strong> ${occasion}</p>
            <p><strong>Style:</strong> ${fashionStyle}</p>
            <p><strong>Colours:</strong> ${colors.join(", ")}</p>
            <p><strong>Budget:</strong> ₹${budget}</p>

            <img
                src="${data.image_url}?t=${Date.now()}"
                alt="AI generated fashion outfit"
                class="generated-outfit"
            >

            <p>Here is your personalized fashion inspiration!</p>
        `;

    } catch (error) {
        outfitResult.innerHTML = `
            <p>Sorry! We couldn't generate your outfit.</p>
            <p>${error.message}</p>
            <p>Please check your API setup and try again.</p>
        `;
    }

    finally {
        submitButton.disabled = false;
        submitButton.textContent = "Generate My Outfit ✨";
    }
});
