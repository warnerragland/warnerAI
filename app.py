import gradio as gr
import requests
from PIL import Image
from io import BytesIO
import os
import glob

# Import the generateImage function from main.py
from main import generateImage

def get_warner_images():
    """Get list of images from warnerImages directory"""
    try:
        images = glob.glob("warnerImages/*.jpg") + glob.glob("warnerImages/*.png") + glob.glob("warnerImages/*.jpeg")
        return sorted(images)
    except:
        return []

def get_warner_image_gallery():
    """Get images for gallery display without names"""
    images = get_warner_images()
    if images:
        return [(img, None) for img in images]  # No names displayed
    return []

def convert_local_path_to_url(file_path: str) -> str:
    """
    Convert local file path to accessible URL for Gen-4 API

    Args:
        file_path: Local file path from Gradio upload

    Returns:
        URL string that can be accessed by the API
    """
    if not file_path or not os.path.exists(file_path):
        return None

    # For now, convert to file:// URL with absolute path
    # In production, you'd upload to a cloud service and return the URL
    absolute_path = os.path.abspath(file_path)
    return f"file://{absolute_path}"

def check_password(password: str):
    """Check if the entered password is correct"""
    CORRECT_PASSWORD = "warner2024"  # Hardcoded password
    return password == CORRECT_PASSWORD

def handle_gallery_selection(evt: gr.SelectData):
    """Handle gallery image selection"""
    try:
        gallery_images = get_warner_images()
        if evt.index < len(gallery_images):
            selected_image = gallery_images[evt.index]
            print(f"Gallery selection: {selected_image}")
            return selected_image
    except Exception as e:
        print(f"Error in gallery selection: {e}")
    return None

def process_image_generation(
    password: str,
    prompt: str,
    resolution: str,
    aspect_ratio: str,
    selected_gallery_image,
    uploaded_ref_image1,
    ref_image2,
    ref_image3,
    tag_input2: str,
    tag_input3: str
):
    """
    Process image generation using the main.py generateImage function

    Args:
        password: Authentication password
        prompt: Text prompt for image generation
        resolution: Image resolution (1080p, 720p, etc.)
        aspect_ratio: Aspect ratio (16:9, 4:3, 1:1, etc.)
        tags_input: Comma-separated tags
        ref_image1, ref_image2, ref_image3: Reference images (optional)

    Returns:
        Generated image
    """
    try:
        # Check password first
        if not check_password(password):
            return None, "❌ Access denied. Incorrect password."
        # Process tags - build list from individual tag inputs
        tags = []

        # Add 'me' tag if Warner gallery image is selected
        if selected_gallery_image:
            tags.append("me")

        # Add tags for reference images 2 and 3 if they have images and tags
        if ref_image2 and tag_input2.strip():
            # Remove @ if present and add to tags
            tag2 = tag_input2.strip().replace('@', '')
            if tag2:
                tags.append(tag2)

        if ref_image3 and tag_input3.strip():
            # Remove @ if present and add to tags
            tag3 = tag_input3.strip().replace('@', '')
            if tag3:
                tags.append(tag3)

        # Ensure we have at least one tag
        if not tags:
            tags = ["me"]

        # Process reference images
        ref_images = []

        # Debug: Print uploaded image information
        print("=== Upload Debug Info ===")
        print(f"selected_gallery_image: {selected_gallery_image}")
        print(f"uploaded_ref_image1: {uploaded_ref_image1}")
        print(f"ref_image2: {ref_image2}")
        print(f"ref_image3: {ref_image3}")
        print("========================")

        # Handle reference image 1: either from Warner gallery OR uploaded
        ref_image1_added = False

        # First priority: Warner gallery selection
        if selected_gallery_image and isinstance(selected_gallery_image, str) and os.path.exists(selected_gallery_image):
            ref_images.append(f"file://{os.path.abspath(selected_gallery_image)}")
            ref_image1_added = True
            print(f"Using Warner gallery image: {selected_gallery_image}")

        # Second priority: uploaded reference image 1 (only if no Warner gallery selection)
        if not ref_image1_added and uploaded_ref_image1:
            url = convert_local_path_to_url(uploaded_ref_image1)
            if url:
                ref_images.append(url)

        # Handle other uploaded reference images (2 and 3)
        for ref_img in [ref_image2, ref_image3]:
            if ref_img:  # ref_img is now a file path string
                url = convert_local_path_to_url(ref_img)
                if url:
                    ref_images.append(url)

        # If no reference images uploaded, use empty list
        if not ref_images:
            ref_images = []

        # Ensure prompt starts with "Image of @me"
        if not prompt.startswith("Image of @me"):
            if prompt.startswith("@me"):
                prompt = "Image of " + prompt
            else:
                prompt = "Image of @me " + prompt

        # Call the generateImage function from main.py
        result = generateImage(
            prompt=prompt,
            res=resolution,
            aspectRatio=aspect_ratio,
            tags=tags,
            refImages=ref_images
        )

        # Download and return the generated image
        if result:
            response = requests.get(result)
            if response.status_code == 200:
                image = Image.open(BytesIO(response.content))
                return image, f"✅ Image generated successfully!\nURL: {result}"
            else:
                return None, f"❌ Failed to download image from: {result}"
        else:
            return None, "❌ Image generation failed - no result returned"

    except Exception as e:
        return None, f"❌ Error: {str(e)}"

def create_gradio_interface():
    """
    Create and configure the Gradio interface
    """

    with gr.Blocks(title="Warner Twin") as interface:

        gr.Markdown("# Warner Twin")

        password_input = gr.Textbox(
            label="Enter Password",
            type="password",
            placeholder="Enter your password to access the interface"
        )

        selected_gallery_image = gr.State(value=None)

        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("### Image Prompt")
                gr.Markdown("**Image of @me** *(this part is fixed)*")
                prompt_input = gr.Textbox(
                    label="Continue your prompt...",
                    placeholder="in a modern @cafe drinking @coffee...",
                    lines=2,
                    value="in a modern @cafe drinking @coffee"
                )

                with gr.Row():
                    resolution_input = gr.Dropdown(
                        label="Resolution",
                        choices=["720p", "1080p", "1440p", "4K"],
                        value="1080p"
                    )
                    aspect_ratio_input = gr.Dropdown(
                        label="Aspect Ratio",
                        choices=["1:1", "4:3", "16:9", "9:16", "3:2", "2:3"],
                        value="4:3"
                    )

                gr.Markdown("### Reference Images")
                gr.Markdown("**Option A:** Select from Warner Images Collection")
                gr.Markdown("*Click on an image to select it as your first reference*")
                warner_gallery = gr.Gallery(
                    label="Warner Images Collection",
                    value=get_warner_image_gallery(),
                    columns=4,
                    rows=2,
                    height=300,
                    allow_preview=True,
                    selected_index=None,
                    interactive=True
                )

                gr.Markdown("**Option B:** OR upload your own first reference image")
                gr.Markdown("*Only used if no Warner image is selected above*")
                uploaded_ref_image1 = gr.Image(
                    label="Upload Reference Image 1",
                    type="filepath",
                    height=140
                )

                gr.Markdown("#### Additional Reference Images")
                with gr.Row():
                    with gr.Column():
                        ref_image2 = gr.Image(
                            label="Reference Image 2",
                            type="filepath",
                            height=120
                        )
                        tag_input2 = gr.Textbox(
                            label="Tag for Image 2 (e.g., @cafe, @outfit)",
                            placeholder="@cafe",
                            value=""
                        )
                    with gr.Column():
                        ref_image3 = gr.Image(
                            label="Reference Image 3",
                            type="filepath",
                            height=120
                        )
                        tag_input3 = gr.Textbox(
                            label="Tag for Image 3 (e.g., @coffee, @location)",
                            placeholder="@coffee",
                            value=""
                        )

                generate_btn = gr.Button(
                    "Generate Image",
                    variant="primary",
                    size="lg"
                )

            with gr.Column(scale=1):
                output_image = gr.Image(
                    label="Generated Image",
                    type="pil",
                    height=400,
                    show_download_button=True
                )

                output_text = gr.Textbox(
                    label="Generation Status",
                    lines=3,
                    max_lines=5,
                    interactive=False
                )

        # Handle gallery selection
        warner_gallery.select(
            fn=handle_gallery_selection,
            outputs=[selected_gallery_image]
        )

        # Connect the generate button to the processing function
        generate_btn.click(
            fn=process_image_generation,
            inputs=[
                password_input,
                prompt_input,
                resolution_input,
                aspect_ratio_input,
                selected_gallery_image,
                uploaded_ref_image1,
                ref_image2,
                ref_image3,
                tag_input2,
                tag_input3
            ],
            outputs=[output_image, output_text]
        )


    return interface

if __name__ == "__main__":
    # Create and launch the interface
    interface = create_gradio_interface()

    # Launch with options optimized for Render
    port = int(os.environ.get("PORT", 7860))
    interface.launch(
        server_name="0.0.0.0",
        server_port=port,
        show_error=True,
        share=False
    )