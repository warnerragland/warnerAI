---
title: Warner Twin AI
emoji: 🎨
colorFrom: blue
colorTo: purple
sdk: gradio
sdk_version: 4.44.0
app_file: app.py
pinned: false
license: mit
---

# Warner Twin AI

An AI-powered image generation tool that creates personalized images using reference photos and custom prompts.

## Features

- **Password Protection**: Secure access with authentication
- **Reference Image Gallery**: Select from pre-loaded Warner images
- **Custom Image Upload**: Upload your own reference images
- **Individual Tags**: Assign specific tags to each reference image
- **Multiple Formats**: Support for various resolutions and aspect ratios
- **Real-time Generation**: Fast image generation with status updates

## How to Use

1. **Enter Password**: Use the authentication to access the interface
2. **Write Your Prompt**: Continue the "Image of @me" prompt with your description
3. **Select Settings**: Choose resolution and aspect ratio
4. **Add Reference Images**:
   - Option A: Select from Warner Images Collection
   - Option B: Upload your own reference image
   - Add additional reference images with custom tags
5. **Generate**: Click the generate button to create your image

## Reference Tags

- `@me` - Automatically added for Warner gallery selections
- Custom tags for additional images (e.g., `@cafe`, `@outfit`, `@location`)
- Tags help the AI understand what each reference image represents

## Technical Details

- Built with Gradio for the web interface
- Uses Replicate API for AI image generation
- Supports multiple image formats (JPG, PNG, JPEG)
- AWS S3 integration for image storage

## Environment Variables Required

For Hugging Face Spaces, add these as Secrets:

- `REPLICATE_API_TOKEN` - Your Replicate API token
- `AWS_ACCESS_KEY_ID` - AWS access key
- `AWS_SECRET_ACCESS_KEY` - AWS secret key
- `AWS_REGION` - AWS region (e.g., eu-north-1)
- `S3_BUCKET_NAME` - S3 bucket name

## License

MIT License - see LICENSE file for details.