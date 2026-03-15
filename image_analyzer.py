import cv2
import numpy as np
from PIL import Image
from colorsys import rgb_to_hsv

def analyze_mood(image):
    """
    Analyze image mood based on color, brightness, and contrast.
    
    Args:
        image: PIL Image object
        
    Returns:
        dict: Contains mood, confidence, colors, and visual properties
    """
    # Convert PIL image to numpy array
    img_array = np.array(image)
    
    # Get image properties
    brightness = calculate_brightness(img_array)
    contrast = calculate_contrast(img_array)
    saturation = calculate_saturation(img_array)
    dominant_colors = get_dominant_colors(img_array, n_colors=3)
    
    # Determine mood based on properties
    mood = determine_mood(brightness, contrast, saturation, dominant_colors)
    confidence = calculate_confidence(brightness, contrast, saturation)
    
    return {
        'mood': mood,
        'confidence': confidence,
        'brightness': brightness,
        'contrast': contrast,
        'saturation': saturation,
        'colors': dominant_colors,
        'dominant_hex': rgb_to_hex(dominant_colors[0])
    }


def calculate_brightness(img_array):
    """Calculate average brightness of image (0-255)"""
    if len(img_array.shape) == 3:
        # Convert RGB to grayscale
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    else:
        gray = img_array
    
    brightness = np.mean(gray)
    return brightness / 255.0  # Normalize to 0-1


def calculate_contrast(img_array):
    """Calculate contrast of image"""
    if len(img_array.shape) == 3:
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    else:
        gray = img_array
    
    contrast = np.std(gray)
    return contrast / 128.0  # Normalize


def calculate_saturation(img_array):
    """Calculate average saturation of image"""
    hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV).astype(np.float32)
    saturation = np.mean(hsv[:, :, 1]) / 255.0
    return saturation


def get_dominant_colors(img_array, n_colors=3):
    """
    Extract dominant colors from image.
    
    Returns:
        list: List of color names for dominant colors
    """
    # Reshape image
    pixel_values = img_array.reshape((-1, 3))
    pixel_values = np.float32(pixel_values)
    
    # K-means clustering
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
    _, _, centers = cv2.kmeans(pixel_values, n_colors, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
    
    centers = np.uint8(centers)
    
    # Convert to color names
    color_names = []
    for center in centers:
        color_name = rgb_to_color_name(tuple(center))
        color_names.append(color_name)
    
    return color_names


def rgb_to_hex(color_name):
    """Convert color name to hex code (simplified)"""
    color_map = {
        'Red': '#FF0000',
        'Green': '#00FF00',
        'Blue': '#0000FF',
        'Yellow': '#FFFF00',
        'Orange': '#FFA500',
        'Purple': '#800080',
        'Pink': '#FFC0CB',
        'Brown': '#A52A2A',
        'Gray': '#808080',
        'White': '#FFFFFF',
        'Black': '#000000'
    }
    return color_map.get(color_name, '#808080')


def rgb_to_color_name(rgb):
    """
    Convert RGB tuple to color name.
    
    Args:
        rgb: Tuple of (R, G, B) values
        
    Returns:
        str: Color name
    """
    r, g, b = rgb
    
    # Determine brightness
    brightness = (r + g + b) / 3
    
    if brightness < 50:
        return 'Black'
    elif brightness > 200:
        return 'White'
    
    # Determine dominant color
    if r > g and r > b:
        if r - g > 50:
            return 'Red'
        else:
            return 'Orange' if g > b else 'Red'
    elif g > r and g > b:
        return 'Green'
    elif b > r and b > g:
        return 'Blue'
    elif r > 100 and g > 100:
        return 'Yellow'
    elif r > 100 and b > 100:
        return 'Purple'
    elif g > 100 and b > 100:
        return 'Cyan'
    else:
        return 'Gray'


def determine_mood(brightness, contrast, saturation, colors):
    """
    Determine mood based on image properties.
    
    Returns:
        str: Mood name
    """
    mood_score = 0
    
    # Brightness scoring
    if brightness > 0.7:
        mood_score += 2  # Bright = Happy/Positive
    elif brightness < 0.3:
        mood_score -= 2  # Dark = Serious/Mysterious
    
    # Saturation scoring
    if saturation > 0.6:
        mood_score += 1  # Vibrant = Energetic
    elif saturation < 0.3:
        mood_score -= 1  # Desaturated = Calm/Sad
    
    # Contrast scoring
    if contrast > 0.6:
        mood_score += 1  # High contrast = Drama/Energy
    
    # Color influence
    warm_colors = ['Red', 'Orange', 'Yellow', 'Pink']
    cool_colors = ['Blue', 'Purple', 'Cyan', 'Green']
    
    warm_count = sum(1 for c in colors if c in warm_colors)
    cool_count = sum(1 for c in colors if c in cool_colors)
    
    if warm_count > cool_count:
        mood_score += 1
    elif cool_count > warm_count:
        mood_score -= 1
    
    # Map score to mood
    if mood_score >= 3:
        return '😊 Joyful & Vibrant'
    elif mood_score >= 1:
        return '😌 Calm & Peaceful'
    elif mood_score >= -1:
        return '😐 Neutral & Balanced'
    elif mood_score >= -3:
        return '😔 Serious & Contemplative'
    else:
        return '🌙 Dark & Mysterious'


def calculate_confidence(brightness, contrast, saturation):
    """Calculate confidence score for mood detection"""
    # Higher confidence with balanced properties
    properties = [brightness, contrast, saturation]
    variance = np.var(properties)
    confidence = 1 - (variance / 1.0)  # Normalize
    return max(0.6, min(0.95, confidence))
