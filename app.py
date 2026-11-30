
import os
import base64
import requests

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/generate-outfit", methods=["POST"])
def generate_outfit():

    try:
        data = request.get_json()

        occasion = data.get("occasion", "")
        gender = data.get("gender", "")
        fashion_style = data.get("fashionStyle", "")
        colors = data.get("colors", [])  
        budget = data.get("budget", "")

        # Check user preferences
        if not occasion or not gender or not fashion_style or not colors or not budget:
            return jsonify({
                "error": "Please complete all preferences."
            }), 400

        # Get Cloudflare credentials
        account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
        api_token = os.getenv("CLOUDFLARE_API_TOKEN")

        if not account_id or not api_token:
            raise ValueError(
                "Cloudflare Account ID or API Token is missing."
            )

        # Cloudflare AI image model
        model = "@cf/black-forest-labs/flux-1-schnell"

        url = (
            f"https://api.cloudflare.com/client/v4/accounts/"
            f"{account_id}/ai/run/{model}"
        )

        # Prompt for clothing-only image generation
        prompt = f"""
        Create a high-quality fashion flat-lay photograph.

        Show ONLY clothing items and fashion accessories.
        Arrange the complete outfit neatly on a clean,
        elegant studio background.

        Occasion: {occasion}
        Gender preference: {gender}
        Fashion style: {fashion_style}
        Preferred colours: {", ".join(colors)}
        Budget: Indian Rupees {budget}

        Include suitable:
        - Tops, shirts or dresses
        - Trousers, skirts or jeans
        - Shoes
        - Handbags and accessories

        IMPORTANT:
        - NO human beings.
        - NO fashion models.
        - NO mannequins.
        - NO body parts.
        - NO people wearing clothes.
        - Show clothing items separately.
        - Arrange everything neatly.
        - Use realistic fabric textures.
        - Create professional fashion catalogue photography.
        - Use a clean background.
        """

        # Send request to Cloudflare
        response = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {api_token}",
                "Content-Type": "application/json"
            },
            json={
                "prompt": prompt
            },
            timeout=120
        )

        # Check API response
        if not response.ok:
            raise Exception(
                f"Cloudflare API error {response.status_code}: "
                f"{response.text}"
            )

        result = response.json()

        if not result.get("success"):
            raise Exception(str(result.get("errors", result)))

        # Convert generated image
        image_data = result["result"]["image"]
        image_bytes = base64.b64decode(image_data)

        # Create image folder
        folder = os.path.join("static", "generated")
        os.makedirs(folder, exist_ok=True)

        # Save generated image
        image_path = os.path.join(folder, "outfit.jpg")

        with open(image_path, "wb") as image_file:
            image_file.write(image_bytes)

        # Send image URL to frontend
        return jsonify({
            "success": True,
            "image_url": "/static/generated/outfit.jpg"
        })

    except Exception as error:

        print("Image generation error:", error)

        return jsonify({
            "error": "Unable to generate outfit. Please check the terminal."
        }), 500


if __name__ == "__main__":
    app.run(debug=True)


