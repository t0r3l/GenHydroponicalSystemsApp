"""
Pixel Art Green Wall Generator
A Streamlit app that generates pixel art green walls with persistent plant library.
"""

import streamlit as st
import os
import io
import json
import hashlib
from pathlib import Path
from PIL import Image
from typing import List, Dict, Optional
from datetime import datetime
import base64

# Configure page - must be first Streamlit command
st.set_page_config(
    page_title="Pixel Art Green Wall Generator",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============== PATHS & CONSTANTS ==============
DATA_DIR = Path(__file__).parent / "data"
LIBRARY_DIR = DATA_DIR / "plant_library"
LIBRARY_INDEX_FILE = DATA_DIR / "plant_library.json"

# Ensure directories exist
LIBRARY_DIR.mkdir(parents=True, exist_ok=True)

# ============== PLANT DATABASE WITH PROMPTS AND CARE INFO ==============
# Themes designed for vertical GREEN WALLS / LIVING WALLS
# Care info: temperature (°C), light level, water needs
PLANT_DATABASE = {
    "🌿 Lush Foliage": {
        "description": "Dense leafy plants for full wall coverage",
        "plants": {
            "pothos": {
                "name": "Golden Pothos",
                "prompt": "pixel art of golden pothos plant cell for green wall, heart-shaped variegated leaves, green and yellow foliage, vertical garden module, living wall plant, 64x64 sprite",
                "care": {"temperature": "18-30°C", "light": "Low to bright indirect", "water": "Moderate (weekly)"}
            },
            "philodendron": {
                "name": "Heartleaf Philodendron",
                "prompt": "pixel art of heartleaf philodendron for vertical garden, glossy green heart leaves, compact climbing plant, green wall module, living wall cell, 64x64 sprite",
                "care": {"temperature": "16-27°C", "light": "Medium indirect", "water": "Moderate (weekly)"}
            },
            "spathiphyllum": {
                "name": "Peace Lily",
                "prompt": "pixel art of peace lily for green wall, dark green leaves with white spathe flower, elegant vertical garden plant, living wall module, 64x64 sprite",
                "care": {"temperature": "18-26°C", "light": "Low to medium", "water": "Moderate (weekly)"}
            },
            "aglaonema": {
                "name": "Chinese Evergreen",
                "prompt": "pixel art of aglaonema for living wall, silver-green patterned leaves, compact bushy plant, green wall cell, vertical garden module, 64x64 sprite",
                "care": {"temperature": "18-27°C", "light": "Low to medium", "water": "Moderate (weekly)"}
            },
            "calathea": {
                "name": "Calathea",
                "prompt": "pixel art of calathea for vertical garden, decorative striped leaves purple and green, prayer plant, green wall module, living wall cell, 64x64 sprite",
                "care": {"temperature": "18-24°C", "light": "Low to medium", "water": "High (keep moist)"}
            },
            "dracaena": {
                "name": "Dracaena",
                "prompt": "pixel art of dracaena for green wall, long sword-shaped green leaves, compact upright plant, vertical garden cell, living wall module, 64x64 sprite",
                "care": {"temperature": "18-32°C", "light": "Low to bright", "water": "Low (every 2 weeks)"}
            },
            "croton": {
                "name": "Croton",
                "prompt": "pixel art of croton for living wall, colorful red orange yellow leaves, tropical foliage plant, green wall module, vertical garden cell, 64x64 sprite",
                "care": {"temperature": "18-29°C", "light": "Bright indirect", "water": "Moderate (weekly)"}
            },
            "dieffenbachia": {
                "name": "Dumb Cane",
                "prompt": "pixel art of dieffenbachia for vertical garden, large cream and green spotted leaves, tropical plant, green wall cell, living wall module, 64x64 sprite",
                "care": {"temperature": "18-27°C", "light": "Medium indirect", "water": "Moderate (weekly)"}
            },
            "maranta": {
                "name": "Prayer Plant",
                "prompt": "pixel art of maranta for green wall, oval leaves with red veins, herringbone pattern, living wall module, vertical garden cell, 64x64 sprite",
                "care": {"temperature": "18-26°C", "light": "Low to medium", "water": "High (keep moist)"}
            }
        }
    },
    "🌱 Trailing Vines": {
        "description": "Cascading plants that drape beautifully",
        "plants": {
            "string_of_hearts": {
                "name": "String of Hearts",
                "prompt": "pixel art of string of hearts for green wall, cascading heart-shaped leaves on thin vines, trailing succulent, vertical garden module, 64x64 sprite",
                "care": {"temperature": "15-25°C", "light": "Bright indirect", "water": "Low (every 2 weeks)"}
            },
            "string_of_pearls": {
                "name": "String of Pearls",
                "prompt": "pixel art of string of pearls for living wall, cascading round bead-like green leaves, trailing succulent, green wall cell, vertical garden, 64x64 sprite",
                "care": {"temperature": "15-24°C", "light": "Bright indirect", "water": "Low (every 2 weeks)"}
            },
            "english_ivy": {
                "name": "English Ivy",
                "prompt": "pixel art of english ivy for vertical garden, classic pointed green leaves, climbing trailing vine, green wall module, living wall cell, 64x64 sprite",
                "care": {"temperature": "10-25°C", "light": "Low to medium", "water": "Moderate (weekly)"}
            },
            "creeping_fig": {
                "name": "Creeping Fig",
                "prompt": "pixel art of creeping fig for green wall, tiny round green leaves, dense climbing vine, living wall module, vertical garden texture, 64x64 sprite",
                "care": {"temperature": "15-25°C", "light": "Medium indirect", "water": "Moderate (weekly)"}
            },
            "tradescantia": {
                "name": "Wandering Jew",
                "prompt": "pixel art of tradescantia for living wall, purple and silver striped leaves, trailing vine, green wall cell, vertical garden module, 64x64 sprite",
                "care": {"temperature": "15-27°C", "light": "Bright indirect", "water": "Moderate (weekly)"}
            },
            "lipstick_plant": {
                "name": "Lipstick Plant",
                "prompt": "pixel art of lipstick plant for vertical garden, glossy green leaves with red tubular flowers, trailing vine, green wall module, 64x64 sprite",
                "care": {"temperature": "18-28°C", "light": "Bright indirect", "water": "Moderate (weekly)"}
            },
            "hoya": {
                "name": "Hoya",
                "prompt": "pixel art of hoya wax plant for green wall, thick waxy oval leaves, trailing vine with pink flower cluster, living wall cell, 64x64 sprite",
                "care": {"temperature": "15-28°C", "light": "Bright indirect", "water": "Low (every 2 weeks)"}
            },
            "peperomia_trailing": {
                "name": "Trailing Peperomia",
                "prompt": "pixel art of trailing peperomia for living wall, small round fleshy leaves, cascading succulent vine, green wall module, 64x64 sprite",
                "care": {"temperature": "18-26°C", "light": "Medium indirect", "water": "Low (when dry)"}
            },
            "spider_plant": {
                "name": "Spider Plant",
                "prompt": "pixel art of spider plant for vertical garden, arching green and white striped leaves, with baby plantlets, green wall cell, 64x64 sprite",
                "care": {"temperature": "13-27°C", "light": "Medium indirect", "water": "Moderate (weekly)"}
            }
        }
    },
    "🪴 Succulent Wall": {
        "description": "Low-maintenance succulents for modern walls",
        "plants": {
            "echeveria": {
                "name": "Echeveria",
                "prompt": "pixel art of echeveria rosette for green wall, blue-green fleshy leaves in perfect spiral, succulent wall module, living wall cell, 64x64 sprite",
                "care": {"temperature": "10-25°C", "light": "Bright direct", "water": "Low (every 2 weeks)"}
            },
            "sempervivum": {
                "name": "Hens and Chicks",
                "prompt": "pixel art of sempervivum for vertical garden, tight rosette with baby offsets, hardy succulent, green wall cell, succulent wall module, 64x64 sprite",
                "care": {"temperature": "5-25°C", "light": "Full sun", "water": "Low (every 2 weeks)"}
            },
            "sedum": {
                "name": "Sedum",
                "prompt": "pixel art of sedum for living wall, tiny fleshy leaves in clusters, ground cover succulent, green wall module, vertical garden cell, 64x64 sprite",
                "care": {"temperature": "5-25°C", "light": "Full sun", "water": "Low (every 2 weeks)"}
            },
            "crassula": {
                "name": "Jade Plant",
                "prompt": "pixel art of crassula jade for green wall, thick oval green leaves on woody stem, compact succulent, living wall cell, 64x64 sprite",
                "care": {"temperature": "12-24°C", "light": "Bright direct", "water": "Low (every 2-3 weeks)"}
            },
            "aloe": {
                "name": "Aloe Vera",
                "prompt": "pixel art of aloe vera for vertical garden, thick spiky green leaves with white spots, succulent wall module, green wall cell, 64x64 sprite",
                "care": {"temperature": "13-27°C", "light": "Bright indirect", "water": "Low (every 2-3 weeks)"}
            },
            "haworthia": {
                "name": "Haworthia",
                "prompt": "pixel art of haworthia for living wall, small striped pointed succulent, zebra pattern leaves, green wall module, 64x64 sprite",
                "care": {"temperature": "10-25°C", "light": "Bright indirect", "water": "Low (every 2 weeks)"}
            },
            "graptoveria": {
                "name": "Graptoveria",
                "prompt": "pixel art of graptoveria for green wall, pastel pink and purple rosette succulent, chubby leaves, living wall cell, 64x64 sprite",
                "care": {"temperature": "10-25°C", "light": "Bright direct", "water": "Low (every 2 weeks)"}
            },
            "kalanchoe": {
                "name": "Kalanchoe",
                "prompt": "pixel art of kalanchoe for vertical garden, scalloped green leaves with red flower clusters, succulent wall module, 64x64 sprite",
                "care": {"temperature": "15-25°C", "light": "Bright indirect", "water": "Low (every 2 weeks)"}
            },
            "aeonium": {
                "name": "Aeonium",
                "prompt": "pixel art of aeonium for living wall, dark purple rosette on tall stem, dramatic succulent, green wall cell, 64x64 sprite",
                "care": {"temperature": "10-25°C", "light": "Full sun", "water": "Low (every 2 weeks)"}
            }
        }
    },
    "🍃 Fern Wall": {
        "description": "Delicate ferns for shaded green walls",
        "plants": {
            "boston_fern": {
                "name": "Boston Fern",
                "prompt": "pixel art of boston fern for green wall, arching bright green fronds, lush cascading fern, vertical garden module, living wall cell, 64x64 sprite",
                "care": {"temperature": "16-24°C", "light": "Low to medium", "water": "High (keep moist)"}
            },
            "maidenhair_fern": {
                "name": "Maidenhair Fern",
                "prompt": "pixel art of maidenhair fern for living wall, delicate fan-shaped light green leaves on black stems, elegant fern, green wall cell, 64x64 sprite",
                "care": {"temperature": "16-24°C", "light": "Low indirect", "water": "High (keep moist)"}
            },
            "birds_nest_fern": {
                "name": "Bird's Nest Fern",
                "prompt": "pixel art of birds nest fern for vertical garden, wavy bright green fronds growing from center rosette, tropical fern, green wall module, 64x64 sprite",
                "care": {"temperature": "18-27°C", "light": "Low to medium", "water": "Moderate (weekly)"}
            },
            "staghorn_fern": {
                "name": "Staghorn Fern",
                "prompt": "pixel art of staghorn fern for green wall, antler-shaped grey-green fronds, mounted epiphytic fern, living wall cell, 64x64 sprite",
                "care": {"temperature": "15-27°C", "light": "Bright indirect", "water": "Moderate (weekly)"}
            },
            "rabbits_foot_fern": {
                "name": "Rabbit's Foot Fern",
                "prompt": "pixel art of rabbits foot fern for living wall, feathery green fronds with fuzzy rhizomes, unique fern, vertical garden cell, 64x64 sprite",
                "care": {"temperature": "15-24°C", "light": "Medium indirect", "water": "Moderate (weekly)"}
            },
            "asparagus_fern": {
                "name": "Asparagus Fern",
                "prompt": "pixel art of asparagus fern for vertical garden, fluffy needle-like bright green foliage, airy texture, green wall module, 64x64 sprite",
                "care": {"temperature": "15-27°C", "light": "Bright indirect", "water": "Moderate (weekly)"}
            },
            "lemon_button_fern": {
                "name": "Lemon Button Fern",
                "prompt": "pixel art of lemon button fern for green wall, tiny round green leaflets on arching stems, compact fern, living wall cell, 64x64 sprite",
                "care": {"temperature": "15-24°C", "light": "Low to medium", "water": "Moderate (weekly)"}
            },
            "kangaroo_fern": {
                "name": "Kangaroo Fern",
                "prompt": "pixel art of kangaroo fern for living wall, glossy dark green fronds with wavy edges, hardy fern, vertical garden module, 64x64 sprite",
                "care": {"temperature": "15-26°C", "light": "Low to medium", "water": "Moderate (weekly)"}
            },
            "blue_star_fern": {
                "name": "Blue Star Fern",
                "prompt": "pixel art of blue star fern for vertical garden, blue-green wavy fronds, tropical fern, green wall cell, living wall module, 64x64 sprite",
                "care": {"temperature": "18-27°C", "light": "Low to medium", "water": "Moderate (weekly)"}
            }
        }
    },
    "🌸 Flowering Wall": {
        "description": "Colorful blooms for vibrant accent walls",
        "plants": {
            "anthurium": {
                "name": "Anthurium",
                "prompt": "pixel art of anthurium for green wall, glossy red heart-shaped flower with yellow spadix, tropical bloom, living wall module, 64x64 sprite",
                "care": {"temperature": "20-28°C", "light": "Bright indirect", "water": "Moderate (weekly)"}
            },
            "bromeliad": {
                "name": "Bromeliad",
                "prompt": "pixel art of bromeliad for vertical garden, colorful pink and red center spike, rosette shape, green wall cell, living wall flower, 64x64 sprite",
                "care": {"temperature": "15-27°C", "light": "Bright indirect", "water": "Low (fill cup)"}
            },
            "begonia": {
                "name": "Begonia",
                "prompt": "pixel art of begonia for living wall, pink flowers with decorative patterned leaves, compact flowering plant, green wall module, 64x64 sprite",
                "care": {"temperature": "18-24°C", "light": "Bright indirect", "water": "Moderate (weekly)"}
            },
            "african_violet": {
                "name": "African Violet",
                "prompt": "pixel art of african violet for green wall, purple flowers with fuzzy dark green leaves, compact bloom, living wall cell, 64x64 sprite",
                "care": {"temperature": "18-24°C", "light": "Bright indirect", "water": "Moderate (when dry)"}
            },
            "orchid": {
                "name": "Phalaenopsis Orchid",
                "prompt": "pixel art of phalaenopsis orchid for vertical garden, elegant white and pink moth orchid blooms, green wall accent, living wall module, 64x64 sprite",
                "care": {"temperature": "18-28°C", "light": "Bright indirect", "water": "Low (weekly)"}
            },
            "lipstick_flower": {
                "name": "Columnea",
                "prompt": "pixel art of columnea for living wall, bright red tubular flowers on trailing stems, tropical bloom, green wall cell, 64x64 sprite",
                "care": {"temperature": "18-27°C", "light": "Bright indirect", "water": "Moderate (weekly)"}
            },
            "impatiens": {
                "name": "Impatiens",
                "prompt": "pixel art of impatiens for green wall, clusters of pink and white flowers, shade-loving bloom, vertical garden module, 64x64 sprite",
                "care": {"temperature": "15-26°C", "light": "Partial shade", "water": "High (keep moist)"}
            },
            "fuchsia": {
                "name": "Fuchsia",
                "prompt": "pixel art of fuchsia for vertical garden, hanging pink and purple bell flowers, elegant trailing bloom, living wall cell, 64x64 sprite",
                "care": {"temperature": "12-24°C", "light": "Partial shade", "water": "High (keep moist)"}
            },
            "guzmania": {
                "name": "Guzmania",
                "prompt": "pixel art of guzmania for living wall, bright orange-red flower spike, tropical bromeliad, green wall module, 64x64 sprite",
                "care": {"temperature": "18-28°C", "light": "Bright indirect", "water": "Low (fill cup)"}
            }
        }
    },
    "🧱 Moss & Texture": {
        "description": "Living moss walls and textured plants",
        "plants": {
            "sheet_moss": {
                "name": "Sheet Moss",
                "prompt": "pixel art of sheet moss for green wall, soft dense green carpet texture, living moss wall module, vertical garden cell, 64x64 sprite",
                "care": {"temperature": "10-22°C", "light": "Low shade", "water": "High (mist daily)"}
            },
            "mood_moss": {
                "name": "Mood Moss",
                "prompt": "pixel art of mood moss for living wall, fluffy mounded bright green moss, cushion texture, green wall cell, moss wall module, 64x64 sprite",
                "care": {"temperature": "10-22°C", "light": "Low shade", "water": "High (mist daily)"}
            },
            "reindeer_moss": {
                "name": "Reindeer Moss",
                "prompt": "pixel art of reindeer moss for vertical garden, branching grey-green lichen texture, preserved moss wall, living wall module, 64x64 sprite",
                "care": {"temperature": "10-25°C", "light": "Any", "water": "None (preserved)"}
            },
            "selaginella": {
                "name": "Spikemoss",
                "prompt": "pixel art of selaginella for green wall, tiny scale-like bright green leaves, moss-like groundcover, living wall cell, 64x64 sprite",
                "care": {"temperature": "18-26°C", "light": "Low to medium", "water": "High (keep moist)"}
            },
            "baby_tears": {
                "name": "Baby Tears",
                "prompt": "pixel art of baby tears soleirolia for living wall, tiny round bright green leaves, dense mat texture, green wall module, 64x64 sprite",
                "care": {"temperature": "12-24°C", "light": "Low to medium", "water": "High (keep moist)"}
            },
            "fittonia": {
                "name": "Nerve Plant",
                "prompt": "pixel art of fittonia for vertical garden, pink and green veined leaves, colorful mosaic pattern, green wall cell, living wall, 64x64 sprite",
                "care": {"temperature": "18-26°C", "light": "Low to medium", "water": "High (keep moist)"}
            },
            "peperomia": {
                "name": "Peperomia",
                "prompt": "pixel art of peperomia for green wall, compact succulent-like leaves, textured foliage, living wall module, 64x64 sprite",
                "care": {"temperature": "18-26°C", "light": "Medium indirect", "water": "Low (when dry)"}
            },
            "pilea": {
                "name": "Pilea",
                "prompt": "pixel art of pilea peperomioides for living wall, round coin-shaped bright green leaves, chinese money plant, green wall cell, 64x64 sprite",
                "care": {"temperature": "15-26°C", "light": "Bright indirect", "water": "Moderate (weekly)"}
            },
            "tillandsia": {
                "name": "Air Plant",
                "prompt": "pixel art of tillandsia air plant for vertical garden, spiky silver-green leaves, no soil needed, green wall module, 64x64 sprite",
                "care": {"temperature": "10-30°C", "light": "Bright indirect", "water": "Low (mist weekly)"}
            }
        }
    }
}

# Default care info for custom plants
DEFAULT_CUSTOM_CARE = {
    "temperature": "15-25°C",
    "light": "Medium",
    "water": "Moderate (weekly)"
}


# ============== CUSTOM CSS ==============
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700&family=Source+Sans+Pro:wght@300;400;600&display=swap');
    
    .stApp {
        background: linear-gradient(135deg, #0d1b0d 0%, #1a2f1a 50%, #0f200f 100%);
    }
    
    .main-title {
        font-family: 'Playfair Display', serif;
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(90deg, #7cb342, #aed581, #c5e1a5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    .subtitle {
        font-family: 'Source Sans Pro', sans-serif;
        font-size: 1.1rem;
        color: #a5d6a7;
        text-align: center;
        margin-bottom: 1.5rem;
        font-weight: 300;
    }
    
    .section-header {
        font-family: 'Playfair Display', serif;
        color: #7cb342;
        font-size: 1.3rem;
        margin: 1rem 0 0.5rem 0;
        border-bottom: 1px solid rgba(124, 179, 66, 0.3);
        padding-bottom: 0.5rem;
    }
    
    .plant-card {
        background: rgba(30, 50, 30, 0.6);
        border-radius: 12px;
        padding: 10px;
        margin: 5px;
        border: 2px solid rgba(124, 179, 66, 0.3);
        cursor: pointer;
        transition: all 0.3s ease;
        text-align: center;
    }
    
    .plant-card:hover {
        border-color: #7cb342;
        transform: scale(1.02);
        box-shadow: 0 4px 15px rgba(124, 179, 66, 0.3);
    }
    
    .plant-card.selected {
        border-color: #aed581;
        box-shadow: 0 0 20px rgba(124, 179, 66, 0.5);
    }
    
    .grid-cell {
        background: rgba(20, 35, 20, 0.8);
        border-radius: 12px;
        padding: 8px;
        border: 2px solid rgba(124, 179, 66, 0.4);
        aspect-ratio: 1;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        transition: all 0.3s ease;
        cursor: pointer;
    }
    
    .grid-cell:hover {
        border-color: #7cb342;
        box-shadow: 0 0 15px rgba(124, 179, 66, 0.4);
    }
    
    .grid-cell.selected {
        border-color: #ffeb3b;
        box-shadow: 0 0 20px rgba(255, 235, 59, 0.5);
    }
    
    .cell-placeholder {
        color: #4a7c4a;
        font-size: 2rem;
    }
    
    .library-item {
        background: rgba(40, 60, 40, 0.5);
        border-radius: 10px;
        padding: 8px;
        margin: 4px;
        border: 1px solid rgba(124, 179, 66, 0.2);
        cursor: pointer;
        transition: all 0.2s ease;
    }
    
    .library-item:hover {
        background: rgba(60, 90, 60, 0.6);
        border-color: rgba(124, 179, 66, 0.5);
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #558b2f, #7cb342);
        color: white;
        font-family: 'Source Sans Pro', sans-serif;
        font-weight: 600;
        padding: 0.5rem 1.5rem;
        border-radius: 25px;
        border: none;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(85, 139, 47, 0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(124, 179, 66, 0.5);
    }
    
    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1b0d 0%, #1a2f1a 100%);
        border-right: 1px solid rgba(124, 179, 66, 0.2);
    }
    
    .swap-info {
        background: rgba(255, 235, 59, 0.1);
        border: 1px solid rgba(255, 235, 59, 0.3);
        border-radius: 10px;
        padding: 10px;
        margin: 10px 0;
        text-align: center;
        color: #ffeb3b;
    }
    
    .stats-box {
        background: rgba(30, 50, 30, 0.6);
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        border: 1px solid rgba(124, 179, 66, 0.3);
    }
    
    /* Plant name label */
    .plant-name {
        font-family: 'Source Sans Pro', sans-serif;
        font-size: 0.85rem;
        color: #c5e1a5;
        text-align: center;
        margin-top: 4px;
        font-weight: 500;
    }
    
    /* Tooltip container */
    .plant-tooltip-container {
        position: relative;
        display: inline-block;
        width: 100%;
    }
    
    /* Tooltip box */
    .plant-tooltip {
        visibility: hidden;
        opacity: 0;
        background: linear-gradient(135deg, #1a2f1a 0%, #2d4a2d 100%);
        color: #e8f5e9;
        text-align: left;
        padding: 12px 15px;
        border-radius: 10px;
        border: 1px solid #7cb342;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.5);
        position: absolute;
        z-index: 1000;
        bottom: 105%;
        left: 50%;
        transform: translateX(-50%);
        min-width: 200px;
        font-family: 'Source Sans Pro', sans-serif;
        font-size: 0.85rem;
        transition: all 0.3s ease;
    }
    
    .plant-tooltip::after {
        content: "";
        position: absolute;
        top: 100%;
        left: 50%;
        margin-left: -8px;
        border-width: 8px;
        border-style: solid;
        border-color: #7cb342 transparent transparent transparent;
    }
    
    .plant-tooltip-container:hover .plant-tooltip {
        visibility: visible;
        opacity: 1;
    }
    
    .tooltip-title {
        font-weight: 600;
        color: #aed581;
        font-size: 0.95rem;
        margin-bottom: 8px;
        border-bottom: 1px solid rgba(124, 179, 66, 0.3);
        padding-bottom: 5px;
    }
    
    .tooltip-row {
        display: flex;
        align-items: center;
        margin: 5px 0;
    }
    
    .tooltip-icon {
        margin-right: 8px;
        font-size: 1rem;
    }
    
    .tooltip-label {
        color: #81c784;
        font-weight: 500;
        min-width: 50px;
    }
    
    .tooltip-value {
        color: #e8f5e9;
    }
</style>
""", unsafe_allow_html=True)


# ============== PLANT LIBRARY MANAGER ==============
class PlantLibrary:
    """Manages persistent storage of generated plant images."""
    
    def __init__(self):
        self.library_dir = LIBRARY_DIR
        self.index_file = LIBRARY_INDEX_FILE
        self.index = self._load_index()
    
    def _load_index(self) -> Dict:
        """Load the library index from JSON file."""
        if self.index_file.exists():
            try:
                with open(self.index_file, 'r') as f:
                    return json.load(f)
            except:
                return {"plants": {}, "custom_plants": {}}
        return {"plants": {}, "custom_plants": {}}
    
    def _save_index(self):
        """Save the library index to JSON file."""
        with open(self.index_file, 'w') as f:
            json.dump(self.index, f, indent=2)
    
    def _get_plant_hash(self, theme: str, plant_id: str) -> str:
        """Generate a unique hash for a plant."""
        return hashlib.md5(f"{theme}:{plant_id}".encode()).hexdigest()[:12]
    
    def has_plant(self, theme: str, plant_id: str) -> bool:
        """Check if a plant image already exists in the library."""
        plant_hash = self._get_plant_hash(theme, plant_id)
        return plant_hash in self.index["plants"]
    
    def get_plant_image(self, theme: str, plant_id: str) -> Optional[Image.Image]:
        """Get a plant image from the library if it exists."""
        plant_hash = self._get_plant_hash(theme, plant_id)
        
        if plant_hash in self.index["plants"]:
            image_path = self.library_dir / f"{plant_hash}.png"
            if image_path.exists():
                return Image.open(image_path)
        return None
    
    def save_plant(self, theme: str, plant_id: str, plant_name: str, image: Image.Image, prompt: str, care: Dict = None):
        """Save a plant image to the library."""
        plant_hash = self._get_plant_hash(theme, plant_id)
        image_path = self.library_dir / f"{plant_hash}.png"
        
        # Get care info from database if not provided
        if care is None:
            care = PlantDesigner.get_care_for_plant(theme, plant_id)
        
        # Save image
        image.save(image_path, 'PNG')
        
        # Update index
        self.index["plants"][plant_hash] = {
            "theme": theme,
            "plant_id": plant_id,
            "name": plant_name,
            "prompt": prompt,
            "care": care,
            "created_at": datetime.now().isoformat(),
            "image_path": str(image_path)
        }
        self._save_index()
    
    def save_custom_plant(self, name: str, prompt: str, image: Image.Image, care: Dict = None) -> str:
        """Save a custom plant to the library."""
        custom_id = hashlib.md5(f"custom:{name}:{datetime.now().isoformat()}".encode()).hexdigest()[:12]
        image_path = self.library_dir / f"custom_{custom_id}.png"
        
        # Use default care for custom plants if not provided
        if care is None:
            care = DEFAULT_CUSTOM_CARE.copy()
        
        # Save image
        image.save(image_path, 'PNG')
        
        # Update index
        self.index["custom_plants"][custom_id] = {
            "name": name,
            "prompt": prompt,
            "care": care,
            "created_at": datetime.now().isoformat(),
            "image_path": str(image_path)
        }
        self._save_index()
        return custom_id
    
    def get_plant_care(self, theme: str, plant_id: str) -> Dict:
        """Get care info for a plant from library or database."""
        plant_hash = self._get_plant_hash(theme, plant_id)
        
        # Check library first
        if plant_hash in self.index["plants"]:
            return self.index["plants"][plant_hash].get("care", DEFAULT_CUSTOM_CARE)
        
        # Fall back to database
        return PlantDesigner.get_care_for_plant(theme, plant_id)
    
    def get_custom_plant_care(self, custom_id: str) -> Dict:
        """Get care info for a custom plant."""
        if custom_id in self.index["custom_plants"]:
            return self.index["custom_plants"][custom_id].get("care", DEFAULT_CUSTOM_CARE)
        return DEFAULT_CUSTOM_CARE
    
    def get_all_plants(self) -> List[Dict]:
        """Get all plants in the library."""
        plants = []
        
        # Standard plants
        for hash_id, info in self.index["plants"].items():
            image_path = Path(info["image_path"])
            if image_path.exists():
                plants.append({
                    "id": hash_id,
                    "type": "standard",
                    **info
                })
        
        # Custom plants
        for custom_id, info in self.index["custom_plants"].items():
            image_path = Path(info["image_path"])
            if image_path.exists():
                plants.append({
                    "id": custom_id,
                    "type": "custom",
                    **info
                })
        
        return sorted(plants, key=lambda x: x.get("created_at", ""), reverse=True)
    
    def get_custom_plant_image(self, custom_id: str) -> Optional[Image.Image]:
        """Get a custom plant image."""
        if custom_id in self.index["custom_plants"]:
            image_path = Path(self.index["custom_plants"][custom_id]["image_path"])
            if image_path.exists():
                return Image.open(image_path)
        return None
    
    def get_library_stats(self) -> Dict:
        """Get library statistics."""
        return {
            "total_plants": len(self.index["plants"]) + len(self.index["custom_plants"]),
            "standard_plants": len(self.index["plants"]),
            "custom_plants": len(self.index["custom_plants"])
        }


# ============== DESIGNER (NO AI, PRE-DEFINED PROMPTS) ==============
class PlantDesigner:
    """Designer that uses pre-defined prompts for plants."""
    
    @staticmethod
    def get_prompt_for_plant(theme: str, plant_id: str) -> str:
        """Get the pre-defined prompt for a plant."""
        if theme in PLANT_DATABASE:
            plants = PLANT_DATABASE[theme]["plants"]
            if plant_id in plants:
                return plants[plant_id]["prompt"]
        return f"pixel art of {plant_id}, green plant, 64x64 sprite, game asset"
    
    @staticmethod
    def get_care_for_plant(theme: str, plant_id: str) -> Dict:
        """Get the care info for a plant from the database."""
        if theme in PLANT_DATABASE:
            plants = PLANT_DATABASE[theme]["plants"]
            if plant_id in plants and "care" in plants[plant_id]:
                return plants[plant_id]["care"]
        return DEFAULT_CUSTOM_CARE.copy()
    
    @staticmethod
    def generate_custom_prompt(plant_name: str, description: str = "") -> str:
        """Generate a prompt for a custom plant."""
        base_prompt = f"pixel art of {plant_name}"
        if description:
            base_prompt += f", {description}"
        base_prompt += ", vibrant colors, 64x64 pixel sprite, game asset style, clean design"
        return base_prompt
    
    @staticmethod
    def get_plants_for_theme(theme: str) -> Dict:
        """Get all plants available for a theme."""
        if theme in PLANT_DATABASE:
            return PLANT_DATABASE[theme]["plants"]
        return {}


# ============== TOOLTIP HELPER ==============
def create_plant_tooltip_html(name: str, care: Dict, is_custom: bool = False) -> str:
    """Create HTML for plant tooltip with care info."""
    custom_badge = ' <span style="color: #ffeb3b;">✨</span>' if is_custom else ''
    
    return f'''
    <div class="plant-tooltip-container">
        <div class="plant-name">{name}{custom_badge}</div>
        <div class="plant-tooltip">
            <div class="tooltip-title">🌱 {name}</div>
            <div class="tooltip-row">
                <span class="tooltip-icon">🌡️</span>
                <span class="tooltip-label">Temp:</span>
                <span class="tooltip-value">{care.get("temperature", "N/A")}</span>
            </div>
            <div class="tooltip-row">
                <span class="tooltip-icon">☀️</span>
                <span class="tooltip-label">Light:</span>
                <span class="tooltip-value">{care.get("light", "N/A")}</span>
            </div>
            <div class="tooltip-row">
                <span class="tooltip-icon">💧</span>
                <span class="tooltip-label">Water:</span>
                <span class="tooltip-value">{care.get("water", "N/A")}</span>
            </div>
        </div>
    </div>
    '''


# ============== IMAGE GENERATOR ==============
class ImageGenerator:
    """Handles image generation via PixelLab or fallback."""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.client = None
        
        if api_key:
            try:
                import pixellab
                self.client = pixellab.Client(secret=api_key)
            except ImportError:
                st.warning("PixelLab SDK not installed. Using fallback generator.")
            except Exception as e:
                st.warning(f"PixelLab init failed: {e}")
    
    def generate(self, prompt: str, size: int = 64) -> Image.Image:
        """Generate a pixel art image."""
        if self.client:
            try:
                response = self.client.generate_image_pixflux(
                    description=prompt,
                    image_size={"width": size, "height": size}
                )
                return response.image.pil_image()
            except Exception as e:
                st.warning(f"PixelLab error: {e}")
        
        return self._procedural_generate(prompt, size)
    
    def _procedural_generate(self, prompt: str, size: int = 64) -> Image.Image:
        """Fallback procedural pixel art generation."""
        import random
        
        # Use prompt as seed
        seed = int(hashlib.md5(prompt.encode()).hexdigest()[:8], 16)
        random.seed(seed)
        
        img = Image.new('RGBA', (size, size), (20, 35, 20, 255))
        pixels = img.load()
        
        # Color palette based on keywords
        if any(w in prompt.lower() for w in ['cactus', 'desert', 'succulent', 'agave']):
            colors = [(107, 142, 35), (154, 205, 50), (85, 107, 47), (189, 183, 107)]
            bg = (62, 39, 35)
        elif any(w in prompt.lower() for w in ['flower', 'rose', 'bloom', 'peony', 'lavender']):
            colors = [(34, 139, 34), (255, 105, 180), (255, 182, 193), (186, 85, 211)]
            bg = (25, 45, 25)
        elif any(w in prompt.lower() for w in ['mushroom', 'fungus', 'toadstool']):
            colors = [(255, 69, 0), (255, 255, 255), (139, 69, 19), (34, 139, 34)]
            bg = (30, 40, 30)
        elif any(w in prompt.lower() for w in ['bamboo', 'zen', 'bonsai']):
            colors = [(34, 139, 34), (85, 139, 47), (107, 142, 35), (143, 188, 143)]
            bg = (35, 35, 30)
        else:
            colors = [(34, 139, 34), (50, 205, 50), (144, 238, 144), (0, 100, 0), (85, 139, 47)]
            bg = (20, 35, 20)
        
        # Fill background
        for x in range(size):
            for y in range(size):
                pixels[x, y] = bg + (255,)
        
        # Draw plant structure
        center_x = size // 2
        
        # Stem
        stem_color = colors[-1] if colors else (34, 139, 34)
        stem_width = random.randint(1, 3)
        for y in range(size // 3, size - 2):
            for dx in range(-stem_width, stem_width + 1):
                if 0 <= center_x + dx < size:
                    pixels[center_x + dx, y] = stem_color + (255,)
        
        # Leaves/elements
        num_elements = random.randint(6, 15)
        for _ in range(num_elements):
            ex = random.randint(size // 5, 4 * size // 5)
            ey = random.randint(size // 8, 2 * size // 3)
            color = random.choice(colors)
            elem_size = random.randint(4, 10)
            
            for dx in range(-elem_size, elem_size + 1):
                for dy in range(-elem_size, elem_size + 1):
                    dist = dx * dx + dy * dy
                    if dist <= elem_size * elem_size:
                        nx, ny = ex + dx, ey + dy
                        if 0 <= nx < size and 0 <= ny < size:
                            # Add some variation
                            if random.random() > 0.2:
                                pixels[nx, ny] = color + (255,)
        
        return img.convert('RGB')


# ============== MAIN APPLICATION ==============
def main():
    # Title
    st.markdown('<h1 class="main-title">🌿 Pixel Art Green Wall</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Design, generate, and collect pixel art plants for your vertical garden</p>', unsafe_allow_html=True)
    
    # Initialize library
    library = PlantLibrary()
    
    # Initialize session state
    if 'grid' not in st.session_state:
        # Grid stores: {"plant_id": str, "theme": str, "image": Image or None, "custom_id": str or None}
        st.session_state.grid = [[None for _ in range(3)] for _ in range(3)]
    if 'selected_cell' not in st.session_state:
        st.session_state.selected_cell = None
    if 'selected_theme' not in st.session_state:
        st.session_state.selected_theme = list(PLANT_DATABASE.keys())[0]
    if 'swap_mode' not in st.session_state:
        st.session_state.swap_mode = False
    if 'first_swap_cell' not in st.session_state:
        st.session_state.first_swap_cell = None
    
    # Sidebar
    with st.sidebar:
        st.markdown("## 🎨 Theme Selection")
        
        selected_theme = st.selectbox(
            "Choose Theme",
            list(PLANT_DATABASE.keys()),
            index=list(PLANT_DATABASE.keys()).index(st.session_state.selected_theme),
            key="theme_selector"
        )
        st.session_state.selected_theme = selected_theme
        
        theme_info = PLANT_DATABASE[selected_theme]
        st.caption(f"*{theme_info['description']}*")
        
        st.markdown("---")
        
        # API Key
        st.markdown("## ⚙️ Settings")
        pixellab_key = st.text_input(
            "PixelLab API Key",
            type="password",
            help="For professional pixel art. Leave empty for procedural fallback."
        )
        
        cell_size = st.slider("Cell Size (px)", 32, 128, 64, 16)
        
        st.markdown("---")
        
        # Library stats
        stats = library.get_library_stats()
        st.markdown("## 📚 Library Stats")
        st.markdown(f"""
        <div class="stats-box">
            <strong>Total Plants:</strong> {stats['total_plants']}<br>
            <strong>Standard:</strong> {stats['standard_plants']}<br>
            <strong>Custom:</strong> {stats['custom_plants']}
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Add Custom Plant
        st.markdown("## ➕ Add Custom Plant")
        custom_name = st.text_input("Plant Name", placeholder="e.g., Venus Flytrap")
        custom_desc = st.text_area(
            "Description (optional)",
            placeholder="e.g., carnivorous plant with snap traps, green and red coloring",
            height=80
        )
        
        if st.button("🌱 Generate Custom Plant", use_container_width=True):
            if custom_name:
                with st.spinner(f"Generating {custom_name}..."):
                    generator = ImageGenerator(pixellab_key)
                    prompt = PlantDesigner.generate_custom_prompt(custom_name, custom_desc)
                    image = generator.generate(prompt, cell_size)
                    custom_id = library.save_custom_plant(custom_name, prompt, image)
                    st.success(f"✅ {custom_name} added to library!")
                    st.rerun()
            else:
                st.error("Please enter a plant name")
    
    # Main content
    col_grid, col_plants = st.columns([1.2, 1])
    
    with col_grid:
        st.markdown('<p class="section-header">🖼️ Your Green Wall Grid</p>', unsafe_allow_html=True)
        
        # Swap mode indicator
        if st.session_state.swap_mode:
            st.markdown("""
            <div class="swap-info">
                🔄 <strong>Swap Mode Active</strong> - Click another cell to swap plants
            </div>
            """, unsafe_allow_html=True)
            if st.button("Cancel Swap"):
                st.session_state.swap_mode = False
                st.session_state.first_swap_cell = None
                st.rerun()
        
        # Display 3x3 grid
        for row in range(3):
            cols = st.columns(3)
            for col in range(3):
                with cols[col]:
                    cell_data = st.session_state.grid[row][col]
                    cell_key = f"cell_{row}_{col}"
                    
                    if cell_data and cell_data.get("image"):
                        st.image(cell_data["image"], use_container_width=True)
                        
                        # Get care info for tooltip
                        care_info = cell_data.get("care", DEFAULT_CUSTOM_CARE)
                        is_custom = cell_data.get("custom_id") is not None
                        plant_name = cell_data.get("name", "Plant")
                        
                        # Display name with tooltip
                        tooltip_html = create_plant_tooltip_html(plant_name, care_info, is_custom)
                        st.markdown(tooltip_html, unsafe_allow_html=True)
                    else:
                        st.markdown(
                            '<div class="grid-cell"><span class="cell-placeholder">🌱</span></div>',
                            unsafe_allow_html=True
                        )
                    
                    # Cell actions
                    col_a, col_b = st.columns(2)
                    with col_a:
                        if st.button("📍", key=f"select_{cell_key}", help="Select this cell"):
                            if st.session_state.swap_mode and st.session_state.first_swap_cell:
                                # Perform swap
                                r1, c1 = st.session_state.first_swap_cell
                                temp = st.session_state.grid[r1][c1]
                                st.session_state.grid[r1][c1] = st.session_state.grid[row][col]
                                st.session_state.grid[row][col] = temp
                                st.session_state.swap_mode = False
                                st.session_state.first_swap_cell = None
                                st.rerun()
                            else:
                                st.session_state.selected_cell = (row, col)
                    with col_b:
                        if st.button("🔄", key=f"swap_{cell_key}", help="Swap with another cell"):
                            st.session_state.swap_mode = True
                            st.session_state.first_swap_cell = (row, col)
                            st.rerun()
        
        st.markdown("---")
        
        # Auto Generate button - single button that does everything
        if st.button("🚀 Auto Generate Green Wall", use_container_width=True, type="primary"):
            import random
            
            # Get plants for the selected theme
            plants = PlantDesigner.get_plants_for_theme(selected_theme)
            plant_ids = list(plants.keys())
            
            # Initialize generator
            generator = ImageGenerator(pixellab_key)
            
            # Progress tracking
            progress = st.progress(0)
            status = st.empty()
            
            # Create placeholder for real-time grid display
            grid_display = st.empty()
            
            # Process each cell
            for idx in range(9):
                row = idx // 3
                col = idx % 3
                
                # Step 1: Randomly select a plant (with repetition allowed)
                plant_id = random.choice(plant_ids)
                plant_info = plants[plant_id]
                plant_name = plant_info["name"]
                
                status.markdown(f"**Cell {idx + 1}/9:** Processing *{plant_name}*...")
                
                # Step 2: Check if image already exists in library
                existing_image = library.get_plant_image(selected_theme, plant_id)
                
                if existing_image:
                    # Use cached image
                    status.markdown(f"**Cell {idx + 1}/9:** ✅ Found *{plant_name}* in library!")
                    image = existing_image
                else:
                    # Step 3: Get prompt (always exists for theme plants)
                    prompt = plant_info.get("prompt")
                    
                    if not prompt:
                        # Step 4: If somehow no prompt, designer creates one
                        status.markdown(f"**Cell {idx + 1}/9:** 🧠 Creating prompt for *{plant_name}*...")
                        prompt = PlantDesigner.generate_custom_prompt(plant_name, f"plant from {selected_theme} theme")
                    
                    # Step 5: Generate via PixelLab
                    status.markdown(f"**Cell {idx + 1}/9:** 🎨 Generating *{plant_name}* via PixelLab...")
                    image = generator.generate(prompt, cell_size)
                    
                    # Step 6: Store in library for future use
                    library.save_plant(
                        selected_theme,
                        plant_id,
                        plant_name,
                        image,
                        prompt
                    )
                    status.markdown(f"**Cell {idx + 1}/9:** 💾 Saved *{plant_name}* to library!")
                
                # Get care info for the plant
                care_info = plant_info.get("care", DEFAULT_CUSTOM_CARE)
                
                # Update grid with the new cell
                st.session_state.grid[row][col] = {
                    "plant_id": plant_id,
                    "theme": selected_theme,
                    "name": plant_name,
                    "prompt": plant_info.get("prompt", ""),
                    "care": care_info,
                    "image": image,
                    "custom_id": None
                }
                
                # Real-time grid display update
                with grid_display.container():
                    for r in range(3):
                        display_cols = st.columns(3)
                        for c in range(3):
                            with display_cols[c]:
                                cell_data = st.session_state.grid[r][c]
                                if cell_data and cell_data.get("image"):
                                    st.image(cell_data["image"], use_container_width=True)
                                    # Show name with tooltip
                                    cell_care = cell_data.get("care", DEFAULT_CUSTOM_CARE)
                                    tooltip_html = create_plant_tooltip_html(
                                        cell_data.get("name", ""),
                                        cell_care,
                                        cell_data.get("custom_id") is not None
                                    )
                                    st.markdown(tooltip_html, unsafe_allow_html=True)
                                else:
                                    st.markdown("🌱", unsafe_allow_html=True)
                
                # Update progress
                progress.progress((idx + 1) / 9)
            
            status.markdown("### ✨ Green Wall Complete!")
            st.balloons()
            st.rerun()
        
        # Secondary actions
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🎨 Regenerate Empty Cells", use_container_width=True):
                generator = ImageGenerator(pixellab_key)
                progress = st.progress(0)
                status = st.empty()
                
                cells_to_process = [
                    (r, c) for r in range(3) for c in range(3)
                    if st.session_state.grid[r][c] and not st.session_state.grid[r][c].get("image")
                ]
                
                for idx, (row, col) in enumerate(cells_to_process):
                    cell = st.session_state.grid[row][col]
                    status.text(f"Generating {cell.get('name', 'plant')}...")
                    
                    # Check library first
                    if cell.get("custom_id"):
                        existing = library.get_custom_plant_image(cell["custom_id"])
                    else:
                        existing = library.get_plant_image(cell["theme"], cell["plant_id"])
                    
                    if existing:
                        st.session_state.grid[row][col]["image"] = existing
                    else:
                        prompt = cell.get("prompt")
                        if not prompt:
                            prompt = PlantDesigner.generate_custom_prompt(cell.get("name", "plant"))
                        
                        image = generator.generate(prompt, cell_size)
                        st.session_state.grid[row][col]["image"] = image
                        
                        if not cell.get("custom_id"):
                            library.save_plant(
                                cell["theme"],
                                cell["plant_id"],
                                cell["name"],
                                image,
                                prompt
                            )
                    
                    progress.progress((idx + 1) / len(cells_to_process) if cells_to_process else 1)
                
                if cells_to_process:
                    status.text("✨ Generation complete!")
                    st.balloons()
                st.rerun()
        
        with col2:
            # Clear grid
            if st.button("🗑️ Clear Grid", use_container_width=True):
                st.session_state.grid = [[None for _ in range(3)] for _ in range(3)]
                st.rerun()
        
        # Download section
        has_images = any(
            st.session_state.grid[r][c] and st.session_state.grid[r][c].get("image")
            for r in range(3) for c in range(3)
        )
        
        if has_images:
            st.markdown("---")
            st.markdown("### 💾 Download")
            
            # Combine images
            grid_size = cell_size * 3
            combined = Image.new('RGB', (grid_size, grid_size), (20, 35, 20))
            
            for row in range(3):
                for col in range(3):
                    cell = st.session_state.grid[row][col]
                    if cell and cell.get("image"):
                        img = cell["image"]
                        if img.size != (cell_size, cell_size):
                            img = img.resize((cell_size, cell_size), Image.NEAREST)
                        combined.paste(img, (col * cell_size, row * cell_size))
            
            buf = io.BytesIO()
            combined.save(buf, format='PNG')
            buf.seek(0)
            
            st.download_button(
                "⬇️ Download Green Wall",
                data=buf,
                file_name="pixel_green_wall.png",
                mime="image/png",
                use_container_width=True
            )
            
            st.image(combined, caption="Preview", use_container_width=True)
    
    with col_plants:
        # Tab selection for plants source
        tab_theme, tab_library = st.tabs(["🌿 Theme Plants", "📚 My Library"])
        
        with tab_theme:
            st.markdown(f'<p class="section-header">Available Plants</p>', unsafe_allow_html=True)
            st.caption("Click a plant to add it to the selected cell. Hover for care info.")
            
            plants = PlantDesigner.get_plants_for_theme(selected_theme)
            
            # Display plants in a grid
            plant_cols = st.columns(3)
            for idx, (plant_id, plant_info) in enumerate(plants.items()):
                with plant_cols[idx % 3]:
                    # Check if we have this plant in library
                    existing_image = library.get_plant_image(selected_theme, plant_id)
                    
                    if existing_image:
                        st.image(existing_image, use_container_width=True)
                    else:
                        st.markdown(
                            f'<div class="plant-card"><span style="font-size:2rem">🌱</span></div>',
                            unsafe_allow_html=True
                        )
                    
                    # Show name with tooltip for care info
                    care_info = plant_info.get("care", DEFAULT_CUSTOM_CARE)
                    tooltip_html = create_plant_tooltip_html(plant_info["name"], care_info, False)
                    st.markdown(tooltip_html, unsafe_allow_html=True)
                    
                    if st.button("Add", key=f"add_{plant_id}", use_container_width=True):
                        if st.session_state.selected_cell:
                            row, col = st.session_state.selected_cell
                            st.session_state.grid[row][col] = {
                                "plant_id": plant_id,
                                "theme": selected_theme,
                                "name": plant_info["name"],
                                "prompt": plant_info["prompt"],
                                "care": care_info,
                                "image": existing_image,
                                "custom_id": None
                            }
                            st.success(f"Added {plant_info['name']}!")
                            st.rerun()
                        else:
                            st.warning("Select a cell first (click 📍)")
        
        with tab_library:
            st.markdown('<p class="section-header">Generated Plants Library</p>', unsafe_allow_html=True)
            st.caption("All plants you've generated are saved here. Hover for care info.")
            
            all_plants = library.get_all_plants()
            
            if not all_plants:
                st.info("No plants in library yet. Generate some to build your collection!")
            else:
                lib_cols = st.columns(3)
                for idx, plant in enumerate(all_plants):
                    with lib_cols[idx % 3]:
                        image_path = Path(plant["image_path"])
                        if image_path.exists():
                            img = Image.open(image_path)
                            st.image(img, use_container_width=True)
                            
                            # Get care info (from library or default)
                            care_info = plant.get("care", DEFAULT_CUSTOM_CARE)
                            is_custom = plant["type"] == "custom"
                            
                            # Show name with tooltip
                            tooltip_html = create_plant_tooltip_html(plant["name"], care_info, is_custom)
                            st.markdown(tooltip_html, unsafe_allow_html=True)
                            
                            if st.button("Use", key=f"lib_{plant['id']}", use_container_width=True):
                                if st.session_state.selected_cell:
                                    row, col = st.session_state.selected_cell
                                    
                                    if plant["type"] == "custom":
                                        st.session_state.grid[row][col] = {
                                            "plant_id": plant["id"],
                                            "theme": "custom",
                                            "name": plant["name"],
                                            "prompt": plant["prompt"],
                                            "care": care_info,
                                            "image": img,
                                            "custom_id": plant["id"]
                                        }
                                    else:
                                        st.session_state.grid[row][col] = {
                                            "plant_id": plant["plant_id"],
                                            "theme": plant["theme"],
                                            "name": plant["name"],
                                            "prompt": plant["prompt"],
                                            "care": care_info,
                                            "image": img,
                                            "custom_id": None
                                        }
                                    st.success(f"Added {plant['name']}!")
                                    st.rerun()
                                else:
                                    st.warning("Select a cell first")
    
    # Instructions
    with st.expander("📖 How to Use"):
        st.markdown("""
        ### Creating Your Green Wall
        
        1. **Select a Theme** from the sidebar dropdown
        2. **Click 📍** on a grid cell to select it
        3. **Click a plant** from the Theme Plants tab to add it
        4. **Repeat** for all 9 cells (plants can repeat!)
        5. **Click "Generate All Images"** to create pixel art
        6. **Download** your finished green wall
        
        ### Swapping Plants
        - Click **🔄** on a cell to enter swap mode
        - Click **📍** on another cell to swap them
        
        ### Custom Plants
        - Enter a plant name and optional description in the sidebar
        - Click "Generate Custom Plant" to add it to your library
        
        ### Library
        - All generated plants are saved automatically
        - Access them anytime from the "My Library" tab
        - Custom plants show a ✨ icon
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #6b8e6b; font-size: 0.85rem;">
        🌿 Pixel Art Green Wall Generator • Plants are cached and reused automatically 🌿
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
