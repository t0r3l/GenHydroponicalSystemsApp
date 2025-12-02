import streamlit as st
from diffusers import StableDiffusionPipeline
import torch

# Page configuration
st.set_page_config(
    page_title="AI Garden Designer",
    page_icon="🌿",
    layout="wide"
)

@st.cache_resource
def load_model():
    """Load the model only once and cache it."""
    model_id = "runwayml/stable-diffusion-v1-5"  # Smaller, optimized model

    # Use float16 only when a CUDA GPU is available. CPU does not support float16
    # in PyTorch for inference with these pipelines and will fail if we move
    # a float16 pipeline to CPU. For CPU, load in float32 instead.
    if torch.cuda.is_available():
        pipe = StableDiffusionPipeline.from_pretrained(
            model_id,
            torch_dtype=torch.float16,
            use_safetensors=True,
            low_cpu_mem_usage=True
        )
        # move to GPU and enable memory optimizations
        pipe = pipe.to("cuda")
        pipe.enable_attention_slicing()
    else:
        # CPU fallback: load in float32 (or omit torch_dtype) and avoid moving
        # a float16 pipeline to CPU which would fail.
        pipe = StableDiffusionPipeline.from_pretrained(
            model_id,
            torch_dtype=torch.float32,
            use_safetensors=True,
            low_cpu_mem_usage=True
        )
        # Keep the pipeline on CPU (default). Attention slicing still helps.
        pipe.enable_attention_slicing()

    return pipe

def generate_garden_prompt(thematic, dimensions):
    """Generate a detailed prompt based on user input."""
    base_prompt = f"a gride of {dimensions} where each square is filled whith distinct elements of the following: {thematic} theme. top-down view, 2D pixel art drawing"
    
    # Add more details based on the theme
    theme_details = {
        "jungle": ", dense tropical plants, large leaves, exotic flowers",
        "desert": ", succulent arrangement, cacti, desert rocks, sand patterns",
        "zen": ", minimalist Japanese garden, rocks, gravel patterns, bamboo",
        "cottage": ", English cottage garden, colorful flowers, winding paths",
        "modern": ", geometric patterns, clean lines, contemporary plant arrangement"
    }
    
    return base_prompt + theme_details.get(thematic.lower(), "")

def main():
    st.title("🌿 AI Garden Designer")
    st.write("Generate 2D garden designs using AI")
    
    # Sidebar for inputs
    with st.sidebar:
        st.header("Design Parameters")
        
        # Theme selection
        theme_options = ["Jungle", "Desert", "Zen", "Cottage", "Modern"]
        thematic = st.selectbox("Select Garden Theme", theme_options)
        
        # Dimension input
        dimension_options = ["3x3", "4x4", "5x5", "6x6"]
        dimensions = st.selectbox("Select Garden Dimensions (meters)", dimension_options)
        
        # Generate button
        generate = st.button("Generate Design")

    # Main content area
    if generate:
        try:
            with st.spinner("🎨 Generating your garden design..."):
                # Load the model
                pipe = load_model()
                
                # Generate the prompt
                prompt = generate_garden_prompt(thematic, dimensions)
                
                # Generate the image with optimized settings
                image = pipe(
                    prompt,
                    num_inference_steps=30,  # Reduced steps for faster generation
                    guidance_scale=7.5,      # Standard guidance scale
                ).images[0]
                
                # Display the result
                st.success("✨ Design generated successfully!")
                st.image(image, caption=f"{thematic} Garden ({dimensions}m)", use_column_width=True)
                
                # Add download button
                st.download_button(
                    label="Download Design",
                    data=image,
                    file_name=f"garden_design_{thematic}_{dimensions}.png",
                    mime="image/png"
                )
                
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            
    # Add instructions
    with st.expander("How to use"):
        st.write("""
        1. Select a garden theme from the sidebar
        2. Choose the desired dimensions for your garden
        3. Click 'Generate Design' to create your garden layout
        4. Download the generated design if you like it
        
        Note: Each generation may take a few moments depending on your system.
        """)

if __name__ == "__main__":
    main()