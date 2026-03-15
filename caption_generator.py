import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini API
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
genai.configure(api_key=GOOGLE_API_KEY)


def generate_captions(image, mood_data, platform="Instagram", tone="Casual"):
    """
    Generate captions for social media using Gemini API.
    
    Args:
        image: PIL Image object
        mood_data: dict with mood analysis
        platform: str (Instagram, Twitter, LinkedIn, TikTok)
        tone: str (Professional, Casual, Funny, Inspirational, Trendy)
        
    Returns:
        dict: Main caption and alternatives
    """
    
    # Get platform-specific constraints
    constraints = get_platform_constraints(platform)
    
    # Create prompt
    prompt = create_caption_prompt(mood_data, platform, tone, constraints)
    
    try:
        # Use Gemini with vision capability
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content([prompt, image])
        
        # Parse response
        captions = parse_caption_response(response.text, platform)
        
        return captions
        
    except Exception as e:
        print(f"Error generating captions: {e}")
        return get_fallback_captions(mood_data, platform, tone)


def get_platform_constraints(platform):
    """Get character limits and specifications for each platform"""
    constraints = {
        'Instagram': {
            'max_chars': 2200,
            'recommended_chars': 150,
            'hashtags': 30,
            'features': 'Emojis encouraged, line breaks helpful'
        },
        'Twitter': {
            'max_chars': 280,
            'recommended_chars': 200,
            'hashtags': 2,
            'features': 'Concise, hashtags count toward limit'
        },
        'LinkedIn': {
            'max_chars': 3000,
            'recommended_chars': 150,
            'hashtags': 5,
            'features': 'Professional tone, industry-relevant'
        },
        'TikTok': {
            'max_chars': 2200,
            'recommended_chars': 120,
            'hashtags': 15,
            'features': 'Trendy, relatable, use trending sounds reference'
        }
    }
    return constraints.get(platform, constraints['Instagram'])


def create_caption_prompt(mood_data, platform, tone, constraints):
    """Create the prompt for caption generation"""
    
    prompt = f"""
    You are a professional social media content creator specializing in {platform} captions.
    
    IMAGE ANALYSIS:
    - Detected Mood: {mood_data['mood']}
    - Confidence: {mood_data['confidence']:.0%}
    - Dominant Colors: {', '.join(mood_data['colors'])}
    - Brightness: {mood_data['brightness']:.0%}
    - Saturation: {mood_data['saturation']:.0%}
    
    REQUIREMENTS:
    - Platform: {platform}
    - Desired Tone: {tone}
    - Max Characters: {constraints['max_chars']}
    - Recommended Length: {constraints['recommended_chars']} characters
    - Features: {constraints['features']}
    
    TASK:
    Generate EXACTLY 4 captions for this image:
    1. One main caption ({constraints['recommended_chars']} characters, {tone} tone)
    2-4. Three alternative variations with different approaches
    
    Format your response exactly as:
    MAIN:
    [main caption here]
    
    ALT1:
    [first alternative]
    
    ALT2:
    [second alternative]
    
    ALT3:
    [third alternative]
    
    Guidelines:
    - Match the detected mood in your writing
    - Use appropriate emojis for {platform}
    - Be engaging and authentic
    - Include a call-to-action if relevant
    - Stay under character limits
    - Make captions relevant to the image content and mood
    """
    
    return prompt


def parse_caption_response(response_text, platform):
    """Parse the AI response into structured captions"""
    
    lines = response_text.strip().split('\n')
    captions = {
        'instagram': '',
        'twitter': '',
        'linkedin': '',
        'tiktok': '',
        'alternatives': []
    }
    
    current_section = None
    current_text = ""
    
    for line in lines:
        line = line.strip()
        
        if line.startswith('MAIN:'):
            current_section = 'main'
            current_text = ""
        elif line.startswith('ALT1:') or line.startswith('ALT 1:'):
            if current_text:
                captions['alternatives'].append(current_text.strip())
            current_section = 'alt'
            current_text = ""
        elif line.startswith('ALT2:') or line.startswith('ALT 2:'):
            if current_text:
                captions['alternatives'].append(current_text.strip())
            current_section = 'alt'
            current_text = ""
        elif line.startswith('ALT3:') or line.startswith('ALT 3:'):
            if current_text:
                captions['alternatives'].append(current_text.strip())
            current_section = 'alt'
            current_text = ""
        elif line and current_section:
            current_text += " " + line
    
    # Add last caption
    if current_text:
        captions['alternatives'].append(current_text.strip())
    
    # Store main caption in platform-specific key
    main_caption = captions['alternatives'].pop(0) if captions['alternatives'] else "Great photo! Check it out."
    
    platform_key = platform.lower()
    captions[platform_key] = main_caption
    
    return captions


def get_fallback_captions(mood_data, platform, tone):
    """Return fallback captions if API fails"""
    
    mood_emoji_map = {
        '😊 Joyful & Vibrant': '✨',
        '😌 Calm & Peaceful': '🌿',
        '😐 Neutral & Balanced': '📸',
        '😔 Serious & Contemplative': '🎭',
        '🌙 Dark & Mysterious': '🌑'
    }
    
    emoji = mood_emoji_map.get(mood_data['mood'], '📸')
    
    fallback_captions = {
        'instagram': f"{emoji} Mood: {mood_data['mood']} | Feeling this vibe! 💯 #socialmedia #content",
        'twitter': f"{emoji} {mood_data['mood']} | What do you think? #thoughts",
        'linkedin': f"{emoji} Captured: {mood_data['mood']} | Professional insights shared. #LinkedIn",
        'tiktok': f"{emoji} {mood_data['mood']} vibes | FYP #foryou #trending",
        'alternatives': [
            f"Love this moment! {emoji}",
            f"Perfect capture! {emoji}",
            f"Sharing the {mood_data['mood']} energy! {emoji}"
        ]
    }
    
    return fallback_captions
