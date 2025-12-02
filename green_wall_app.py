"""
Pixel Art Green Wall Generator
A Streamlit app that generates pixel art green walls using AI.
"""

import streamlit as st
import os
import io
import asyncio
from PIL import Image
from typing import List, Dict
import time

# Configure page - must be first Streamlit command
st.set_page_config(
    page_title="Pixel Art Green Wall Generator",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for beautiful UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700&family=Source+Sans+Pro:wght@300;400;600&display=swap');
    
    .stApp {
        background: linear-gradient(135deg, #0d1b0d 0%, #1a2f1a 50%, #0f200f 100%);
    }
    
    .main-title {
        font-family: 'Playfair Display', serif;
        font-size: 3.5rem;
        font-weight: 700;
        background: linear-gradient(90deg, #7cb342, #aed581, #c5e1a5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
        text-shadow: 0 0 40px rgba(124, 179, 66, 0.3);
    }
    
    .subtitle {
        font-family: 'Source Sans Pro', sans-serif;
        font-size: 1.2rem;
        color: #a5d6a7;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 300;
    }
    
    .grid-container {
        background: rgba(30, 50, 30, 0.6);
        border-radius: 20px;
        padding: 30px;
        border: 2px solid rgba(124, 179, 66, 0.3);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
        backdrop-filter: blur(10px);
    }
    
    .cell-placeholder {
        background: linear-gradient(145deg, #1a2f1a, #0d1b0d);
        border: 2px dashed rgba(124, 179, 66, 0.4);
        border-radius: 12px;
        aspect-ratio: 1;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #4a7c4a;
        font-size: 2rem;
        transition: all 0.3s ease;
    }
    
    .cell-generating {
        animation: pulse 1.5s ease-in-out infinite;
        border-color: #7cb342;
    }
    
    @keyframes pulse {
        0%, 100% { box-shadow: 0 0 0 0 rgba(124, 179, 66, 0.4); }
        50% { box-shadow: 0 0 20px 10px rgba(124, 179, 66, 0.2); }
    }
    
    .stSelectbox > div > div {
        background: rgba(30, 50, 30, 0.8);
        border: 1px solid rgba(124, 179, 66, 0.4);
        border-radius: 10px;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #558b2f, #7cb342);
        color: white;
        font-family: 'Source Sans Pro', sans-serif;
        font-weight: 600;
        font-size: 1.1rem;
        padding: 0.75rem 2rem;
        border-radius: 30px;
        border: none;
        width: 100%;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(85, 139, 47, 0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(124, 179, 66, 0.5);
    }
    
    .theme-card {
        background: rgba(40, 60, 40, 0.5);
        border-radius: 15px;
        padding: 20px;
        margin: 10px 0;
        border: 1px solid rgba(124, 179, 66, 0.2);
    }
    
    .status-text {
        font-family: 'Source Sans Pro', sans-serif;
        color: #a5d6a7;
        text-align: center;
        font-size: 1rem;
        padding: 10px;
    }
    
    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1b0d 0%, #1a2f1a 100%);
        border-right: 1px solid rgba(124, 179, 66, 0.2);
    }
    
    div[data-testid="stSidebar"] .stMarkdown h2 {
        color: #7cb342;
        font-family: 'Playfair Display', serif;
    }
    
    .download-section {
        background: rgba(85, 139, 47, 0.2);
        border-radius: 15px;
        padding: 20px;
        margin-top: 20px;
        border: 1px solid rgba(124, 179, 66, 0.3);
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)


# ============== DESIGNER AGENT ==============
class DesignerAgent:
    """
    AI Designer Agent that creates plant composition descriptions
    for each cell of the green wall grid.
    """
    
    THEMES = {
        "🌴 Tropical Paradise": {
            "description": "Lush tropical plants with vibrant colors",
            "plants": [
                "monstera deliciosa with fenestrated leaves",
                "bird of paradise with orange blooms",
                "philodendron with heart-shaped leaves",
                "calathea with striped patterns",
                "anthurium with red spathe",
                "bromeliad with pink center",
                "palm fronds reaching upward",
                "tropical fern with curled fronds",
                "heliconia with hanging flowers"
            ],
            "style": "vibrant, lush, dense tropical pixel art"
        },
        "🏜️ Desert Oasis": {
            "description": "Resilient succulents and cacti",
            "plants": [
                "tall saguaro cactus",
                "prickly pear with red fruits",
                "echeveria rosette succulent",
                "agave with pointed leaves",
                "aloe vera with spiky leaves",
                "barrel cactus round shape",
                "jade plant thick stems",
                "string of pearls hanging",
                "sedum ground cover"
            ],
            "style": "warm tones, sandy, minimalist pixel art"
        },
        "🎋 Zen Garden": {
            "description": "Peaceful Japanese-inspired greenery",
            "plants": [
                "bamboo stalks tall",
                "japanese maple bonsai",
                "moss ground covering",
                "ornamental grass flowing",
                "peace lily white bloom",
                "lucky bamboo twisted",
                "japanese fern delicate",
                "azalea pink flowers",
                "stone lantern with moss"
            ],
            "style": "serene, minimalist, zen pixel art with soft colors"
        },
        "🌸 Cottage Garden": {
            "description": "Romantic English cottage flowers",
            "plants": [
                "climbing roses pink",
                "lavender purple spikes",
                "hydrangea blue clusters",
                "foxglove tall bells",
                "peony lush blooms",
                "delphinium blue spires",
                "hollyhock cottage favorite",
                "sweet pea climbing",
                "wisteria cascading purple"
            ],
            "style": "romantic, colorful, cottage core pixel art"
        },
        "🌿 Forest Floor": {
            "description": "Woodland plants and mushrooms",
            "plants": [
                "fern unfurling fronds",
                "red mushroom spotted",
                "moss covered rocks",
                "ivy climbing vines",
                "wood sorrel tiny leaves",
                "wild violets purple",
                "bracket fungus on bark",
                "jack in the pulpit",
                "trillium white flower"
            ],
            "style": "earthy, mystical, forest pixel art with dappled light"
        },
        "🌺 Mediterranean": {
            "description": "Sun-loving herbs and flowers",
            "plants": [
                "olive tree silver leaves",
                "bougainvillea magenta",
                "rosemary herb bush",
                "oregano flowering",
                "fig tree broad leaves",
                "grape vine climbing",
                "cypress tree tall",
                "geranium red pot",
                "jasmine white stars"
            ],
            "style": "warm, sunny, Mediterranean pixel art with terracotta"
        }
    }
    
    def __init__(self, use_ai: bool = False, api_key: str = None):
        """
        Initialize the designer agent.
        
        Args:
            use_ai: Whether to use OpenAI for enhanced descriptions
            api_key: OpenAI API key (optional)
        """
        self.use_ai = use_ai and api_key is not None
        self.api_key = api_key
        
        if self.use_ai:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=api_key)
            except ImportError:
                self.use_ai = False
    
    def generate_composition(self, theme: str) -> List[Dict]:
        """
        Generate a 3x3 grid composition for the selected theme.
        
        Returns a list of 9 cell descriptions with position and plant info.
        """
        theme_data = self.THEMES.get(theme, list(self.THEMES.values())[0])
        
        if self.use_ai:
            return self._generate_with_ai(theme, theme_data)
        else:
            return self._generate_local(theme, theme_data)
    
    def _generate_local(self, theme: str, theme_data: Dict) -> List[Dict]:
        """Generate composition using local logic."""
        import random
        
        plants = theme_data["plants"].copy()
        random.shuffle(plants)
        
        compositions = []
        positions = [
            "top-left", "top-center", "top-right",
            "middle-left", "center", "middle-right",
            "bottom-left", "bottom-center", "bottom-right"
        ]
        
        for i, pos in enumerate(positions):
            plant = plants[i % len(plants)]
            
            # Create detailed description for pixel art generation
            description = f"{plant}, {theme_data['style']}, single plant cell, clean background, 64x64 pixel art sprite"
            
            compositions.append({
                "position": pos,
                "cell_index": i,
                "row": i // 3,
                "col": i % 3,
                "plant": plant,
                "description": description,
                "full_prompt": f"pixel art of {description}, game asset style, no border"
            })
        
        return compositions
    
    def _generate_with_ai(self, theme: str, theme_data: Dict) -> List[Dict]:
        """Generate composition using OpenAI for enhanced creativity."""
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": """You are a botanical artist designing a 3x3 pixel art green wall.
                        For each cell, provide a specific plant description optimized for pixel art generation.
                        Return exactly 9 descriptions, one per line, format: PLANT_NAME: brief visual description"""
                    },
                    {
                        "role": "user", 
                        "content": f"Design a {theme} themed green wall. Theme style: {theme_data['style']}"
                    }
                ],
                max_tokens=500
            )
            
            lines = response.choices[0].message.content.strip().split("\n")
            compositions = []
            positions = [
                "top-left", "top-center", "top-right",
                "middle-left", "center", "middle-right", 
                "bottom-left", "bottom-center", "bottom-right"
            ]
            
            for i, line in enumerate(lines[:9]):
                if ":" in line:
                    plant, desc = line.split(":", 1)
                else:
                    plant, desc = line, line
                    
                compositions.append({
                    "position": positions[i],
                    "cell_index": i,
                    "row": i // 3,
                    "col": i % 3,
                    "plant": plant.strip(),
                    "description": desc.strip(),
                    "full_prompt": f"pixel art of {desc.strip()}, {theme_data['style']}, game asset, 64x64 sprite"
                })
            
            return compositions
            
        except Exception as e:
            st.warning(f"AI generation failed, using local mode: {e}")
            return self._generate_local(theme, theme_data)


# ============== PIXELLAB API CLIENT ==============
class PixelLabClient:
    """Client for PixelLab pixel art generation API."""
    
    def __init__(self, api_key: str):
        """Initialize with API key."""
        self.api_key = api_key
        self.client = None
        
        try:
            import pixellab
            self.client = pixellab.Client(secret=api_key)
        except ImportError:
            st.error("PixelLab SDK not installed. Please run: pip install pixellab")
        except Exception as e:
            st.error(f"Failed to initialize PixelLab client: {e}")
    
    def generate_cell_image(self, prompt: str, size: int = 64) -> Image.Image:
        """
        Generate a pixel art image for a single cell.
        
        Args:
            prompt: Description of the plant/content
            size: Image size (width and height)
            
        Returns:
            PIL Image object
        """
        if self.client is None:
            return self._generate_placeholder(prompt, size)
        
        try:
            response = self.client.generate_image_pixflux(
                description=prompt,
                image_size={"width": size, "height": size}
            )
            return response.image.pil_image()
        except Exception as e:
            st.warning(f"PixelLab generation failed: {e}")
            return self._generate_placeholder(prompt, size)
    
    def _generate_placeholder(self, prompt: str, size: int) -> Image.Image:
        """Generate a placeholder image when API is unavailable."""
        import random
        
        # Create a simple pixel art placeholder
        img = Image.new('RGB', (size, size), color=(20, 40, 20))
        pixels = img.load()
        
        # Add some random green pixels to simulate plants
        colors = [
            (34, 139, 34),   # Forest green
            (50, 205, 50),   # Lime green
            (144, 238, 144), # Light green
            (0, 100, 0),     # Dark green
            (85, 139, 47),   # Olive green
        ]
        
        for _ in range(size * size // 4):
            x = random.randint(0, size - 1)
            y = random.randint(0, size - 1)
            color = random.choice(colors)
            pixels[x, y] = color
        
        return img


# ============== FALLBACK IMAGE GENERATOR ==============
class FallbackGenerator:
    """Fallback generator using local Stable Diffusion or simple pixel art."""
    
    def __init__(self):
        self.pipe = None
        self.use_sd = False
        
    def initialize_sd(self):
        """Try to initialize Stable Diffusion pipeline."""
        try:
            import torch
            from diffusers import StableDiffusionPipeline
            
            model_id = "runwayml/stable-diffusion-v1-5"
            
            if torch.cuda.is_available():
                self.pipe = StableDiffusionPipeline.from_pretrained(
                    model_id,
                    torch_dtype=torch.float16,
                    use_safetensors=True
                ).to("cuda")
                self.pipe.enable_attention_slicing()
            else:
                self.pipe = StableDiffusionPipeline.from_pretrained(
                    model_id,
                    torch_dtype=torch.float32,
                    use_safetensors=True
                )
                self.pipe.enable_attention_slicing()
            
            self.use_sd = True
            return True
        except Exception as e:
            st.warning(f"Could not load Stable Diffusion: {e}")
            return False
    
    def generate(self, prompt: str, size: int = 64) -> Image.Image:
        """Generate pixel art image."""
        if self.use_sd and self.pipe:
            try:
                image = self.pipe(
                    prompt,
                    num_inference_steps=20,
                    guidance_scale=7.5,
                    width=size * 4,
                    height=size * 4
                ).images[0]
                # Resize to target size for pixel art effect
                return image.resize((size, size), Image.NEAREST)
            except Exception as e:
                pass
        
        # Simple procedural pixel art
        return self._procedural_plant(prompt, size)
    
    def _procedural_plant(self, prompt: str, size: int = 64) -> Image.Image:
        """Generate simple procedural pixel art plant."""
        import random
        import hashlib
        
        # Use prompt as seed for consistency
        seed = int(hashlib.md5(prompt.encode()).hexdigest()[:8], 16)
        random.seed(seed)
        
        img = Image.new('RGBA', (size, size), (20, 35, 20, 255))
        pixels = img.load()
        
        # Color palettes based on common plant keywords
        if any(word in prompt.lower() for word in ['cactus', 'desert', 'succulent']):
            colors = [(107, 142, 35), (154, 205, 50), (85, 107, 47), (189, 183, 107)]
            bg = (62, 39, 35, 255)
        elif any(word in prompt.lower() for word in ['flower', 'rose', 'bloom']):
            colors = [(34, 139, 34), (255, 105, 180), (255, 182, 193), (144, 238, 144)]
            bg = (25, 45, 25, 255)
        elif any(word in prompt.lower() for word in ['bamboo', 'zen']):
            colors = [(34, 139, 34), (85, 139, 47), (107, 142, 35), (143, 188, 143)]
            bg = (35, 35, 30, 255)
        else:
            colors = [(34, 139, 34), (50, 205, 50), (144, 238, 144), (0, 100, 0)]
            bg = (20, 35, 20, 255)
        
        # Fill background
        for x in range(size):
            for y in range(size):
                pixels[x, y] = bg
        
        # Draw plant structure
        center_x = size // 2
        
        # Stem
        stem_color = colors[3] if len(colors) > 3 else colors[0]
        for y in range(size // 3, size):
            for dx in range(-1, 2):
                if 0 <= center_x + dx < size:
                    pixels[center_x + dx, y] = stem_color + (255,)
        
        # Leaves/flowers
        num_leaves = random.randint(5, 12)
        for _ in range(num_leaves):
            lx = random.randint(size // 4, 3 * size // 4)
            ly = random.randint(size // 6, 2 * size // 3)
            color = random.choice(colors)
            leaf_size = random.randint(3, 8)
            
            for dx in range(-leaf_size, leaf_size + 1):
                for dy in range(-leaf_size, leaf_size + 1):
                    if dx * dx + dy * dy <= leaf_size * leaf_size:
                        nx, ny = lx + dx, ly + dy
                        if 0 <= nx < size and 0 <= ny < size:
                            pixels[nx, ny] = color + (255,)
        
        return img.convert('RGB')


# ============== MAIN APPLICATION ==============
def main():
    # Title
    st.markdown('<h1 class="main-title">🌿 Pixel Art Green Wall Generator</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Design your perfect vertical garden with AI-powered pixel art</p>', unsafe_allow_html=True)
    
    # Initialize session state
    if 'grid_images' not in st.session_state:
        st.session_state.grid_images = [[None for _ in range(3)] for _ in range(3)]
    if 'compositions' not in st.session_state:
        st.session_state.compositions = None
    if 'generation_complete' not in st.session_state:
        st.session_state.generation_complete = False
    
    # Sidebar
    with st.sidebar:
        st.markdown("## 🎨 Design Settings")
        
        # Theme selection
        themes = list(DesignerAgent.THEMES.keys())
        selected_theme = st.selectbox(
            "Choose Your Theme",
            themes,
            help="Select the style of plants for your green wall"
        )
        
        # Show theme description
        theme_info = DesignerAgent.THEMES[selected_theme]
        st.markdown(f"""
        <div class="theme-card">
            <strong>Theme:</strong> {theme_info['description']}<br>
            <strong>Style:</strong> {theme_info['style']}
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # API Configuration
        st.markdown("## ⚙️ API Settings")
        
        pixellab_key = st.text_input(
            "PixelLab API Key",
            type="password",
            help="Enter your PixelLab API key for pixel art generation"
        )
        
        openai_key = st.text_input(
            "OpenAI API Key (Optional)",
            type="password",
            help="For enhanced AI-powered plant descriptions"
        )
        
        use_ai_designer = st.checkbox(
            "Use AI Designer Agent",
            value=False,
            help="Use OpenAI to generate creative plant compositions"
        )
        
        st.markdown("---")
        
        # Cell size
        cell_size = st.slider(
            "Cell Size (pixels)",
            min_value=32,
            max_value=128,
            value=64,
            step=16
        )
        
        st.markdown("---")
        
        # Generate button
        generate_button = st.button("🌱 Generate Green Wall", use_container_width=True)
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 🖼️ Your Green Wall")
        
        # Create grid display
        grid_placeholder = st.empty()
        
        # Display current grid state
        with grid_placeholder.container():
            for row in range(3):
                cols = st.columns(3)
                for col in range(3):
                    with cols[col]:
                        if st.session_state.grid_images[row][col] is not None:
                            st.image(
                                st.session_state.grid_images[row][col],
                                use_container_width=True
                            )
                        else:
                            st.markdown(
                                '<div class="cell-placeholder">🌱</div>',
                                unsafe_allow_html=True
                            )
    
    with col2:
        st.markdown("### 📋 Composition Details")
        composition_placeholder = st.empty()
        
        if st.session_state.compositions:
            with composition_placeholder.container():
                for comp in st.session_state.compositions:
                    st.markdown(f"**Cell {comp['cell_index'] + 1}:** {comp['plant']}")
    
    # Generation logic
    if generate_button:
        st.session_state.generation_complete = False
        st.session_state.grid_images = [[None for _ in range(3)] for _ in range(3)]
        
        # Initialize designer agent
        designer = DesignerAgent(
            use_ai=use_ai_designer and openai_key,
            api_key=openai_key if use_ai_designer else None
        )
        
        # Initialize image generator
        if pixellab_key:
            generator = PixelLabClient(pixellab_key)
        else:
            generator = FallbackGenerator()
            st.info("🎨 Using procedural generation (no PixelLab API key provided)")
        
        # Generate composition
        with st.spinner("🧠 Designer agent is creating your composition..."):
            compositions = designer.generate_composition(selected_theme)
            st.session_state.compositions = compositions
        
        # Update composition display
        with composition_placeholder.container():
            for comp in compositions:
                st.markdown(f"**Cell {comp['cell_index'] + 1}:** {comp['plant']}")
        
        # Generate images cell by cell
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, comp in enumerate(compositions):
            row, col = comp['row'], comp['col']
            
            status_text.markdown(
                f'<p class="status-text">🎨 Generating cell {i + 1}/9: {comp["plant"]}...</p>',
                unsafe_allow_html=True
            )
            
            # Generate the image
            if isinstance(generator, PixelLabClient):
                img = generator.generate_cell_image(comp['full_prompt'], cell_size)
            else:
                img = generator.generate(comp['full_prompt'], cell_size)
            
            # Update grid
            st.session_state.grid_images[row][col] = img
            
            # Refresh grid display
            with grid_placeholder.container():
                for r in range(3):
                    cols = st.columns(3)
                    for c in range(3):
                        with cols[c]:
                            if st.session_state.grid_images[r][c] is not None:
                                st.image(
                                    st.session_state.grid_images[r][c],
                                    use_container_width=True
                                )
                            else:
                                st.markdown(
                                    '<div class="cell-placeholder">🌱</div>',
                                    unsafe_allow_html=True
                                )
            
            progress_bar.progress((i + 1) / 9)
            time.sleep(0.1)  # Small delay for visual effect
        
        status_text.markdown(
            '<p class="status-text">✨ Generation complete!</p>',
            unsafe_allow_html=True
        )
        st.session_state.generation_complete = True
        st.balloons()
    
    # Download section
    if st.session_state.generation_complete and all(
        st.session_state.grid_images[r][c] is not None 
        for r in range(3) for c in range(3)
    ):
        st.markdown("---")
        st.markdown("### 💾 Download Your Creation")
        
        # Combine images into single image
        grid_size = cell_size * 3
        combined = Image.new('RGB', (grid_size, grid_size), (20, 35, 20))
        
        for row in range(3):
            for col in range(3):
                img = st.session_state.grid_images[row][col]
                if img:
                    # Resize if needed
                    if img.size != (cell_size, cell_size):
                        img = img.resize((cell_size, cell_size), Image.NEAREST)
                    combined.paste(img, (col * cell_size, row * cell_size))
        
        # Convert to bytes for download
        buf = io.BytesIO()
        combined.save(buf, format='PNG')
        buf.seek(0)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.download_button(
                label="⬇️ Download Green Wall (PNG)",
                data=buf,
                file_name=f"green_wall_{selected_theme.replace(' ', '_').replace('🌴', '').replace('🏜️', '').replace('🎋', '').replace('🌸', '').replace('🌿', '').replace('🌺', '').strip()}.png",
                mime="image/png",
                use_container_width=True
            )
            
            # Also show preview of combined image
            st.image(combined, caption="Combined Green Wall", use_container_width=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #6b8e6b; font-size: 0.9rem;">
        🌿 Created with love for nature and pixels 🌿<br>
        <small>Tip: For best results, use a PixelLab API key for authentic pixel art generation</small>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()

