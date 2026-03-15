import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini API
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)


def generate_hashtags(mood_data, platform="Instagram"):
    """
    Generate relevant and trending hashtags based on mood and platform.
    
    Args:
        mood_data: dict with mood analysis
        platform: str (Instagram, Twitter, LinkedIn, TikTok)
        
    Returns:
        dict: Trending hashtags and niche hashtags
    """
    
    platform_limits = {
        'Instagram': 30,
        'Twitter': 3,
        'LinkedIn': 5,
        'TikTok': 15
    }
    
    hashtag_limit = platform_limits.get(platform, 15)
    
    prompt = f"""
    Generate exactly {hashtag_limit} relevant hashtags for {platform}.
    
    Image Mood: {mood_data['mood']}
    Dominant Colors: {', '.join(mood_data['colors'])}
    Platform: {platform}
    
    Requirements:
    - Generate trending hashtags that match the mood
    - Mix of popular (#) and niche hashtags
    - Avoid hashtags that are too generic
    - Each hashtag should be relevant to the mood and colors
    - Format: Just list the hashtags, one per line, WITHOUT the # symbol
    - Return exactly {hashtag_limit} hashtags
    
    Return ONLY the hashtag words (without #), one per line.
    """
    
    try:
        if GOOGLE_API_KEY:
            model = genai.GenerativeModel('gemini-1.5-flash')
            response = model.generate_content(prompt)
            hashtags = parse_hashtag_response(response.text, hashtag_limit)
        else:
            hashtags = get_fallback_hashtags(mood_data, platform, hashtag_limit)
        
        return {
            'trending': hashtags,
            'platform': platform,
            'count': len(hashtags)
        }
        
    except Exception as e:
        print(f"Error generating hashtags: {e}")
        return get_fallback_hashtags(mood_data, platform, hashtag_limit)


def parse_hashtag_response(response_text, limit):
    """Parse AI response into hashtag list"""
    
    # Extract hashtags from response
    lines = response_text.strip().split('\n')
    hashtags = []
    
    for line in lines:
        # Clean the line
        tag = line.strip().replace('#', '').strip()
        
        # Filter out empty lines and invalid tags
        if tag and len(tag) > 2 and tag not in hashtags:
            hashtags.append(tag)
        
        # Stop if we have enough
        if len(hashtags) >= limit:
            break
    
    # Ensure we return exact number
    return hashtags[:limit]


def get_fallback_hashtags(mood_data, platform, limit):
    """Return fallback hashtags if API fails"""
    
    # Mood-based hashtag suggestions
    mood_hashtags = {
        '😊 Joyful & Vibrant': [
            'happy', 'vibrant', 'joy', 'positive', 'energy', 'bright',
            'smile', 'goodvibes', 'cheerful', 'radiant', 'sparkle',
            'inspiration', 'positivevibes', 'love', 'blessed', 'grateful'
        ],
        '😌 Calm & Peaceful': [
            'calm', 'peaceful', 'serenity', 'meditation', 'mindful',
            'relax', 'zen', 'tranquil', 'nature', 'wellness', 'healing',
            'breathe', 'stillness', 'balance', 'harmony', 'chill'
        ],
        '😐 Neutral & Balanced': [
            'balance', 'neutral', 'perspective', 'thoughtful', 'honest',
            'real', 'authentic', 'genuine', 'reflection', 'mindful',
            'present', 'awareness', 'life', 'journey', 'moments', 'daily'
        ],
        '😔 Serious & Contemplative': [
            'serious', 'thoughtful', 'deep', 'reflection', 'honest',
            'authentic', 'reallife', 'growth', 'journey', 'learning',
            'wisdom', 'perspective', 'strength', 'resilience', 'depth'
        ],
        '🌙 Dark & Mysterious': [
            'dark', 'mysterious', 'moody', 'artistic', 'deep', 'shadow',
            'night', 'drama', 'gothic', 'mysterious', 'intrigue', 'noir',
            'cinematic', 'aesthetic', 'vibe', 'mood', 'atmosphere'
        ]
    }
    
    # Get mood-specific hashtags
    mood = mood_data['mood']
    base_tags = mood_hashtags.get(mood, mood_hashtags['😐 Neutral & Balanced'])
    
    # Platform-specific additions
    platform_tags = {
        'Instagram': ['insta', 'instadaily', 'photooftheday', 'instagood', 'instamood'],
        'Twitter': ['twitter', 'tweet', 'trending'],
        'LinkedIn': ['linkedin', 'professional', 'business', 'work', 'career'],
        'TikTok': ['tiktok', 'fyp', 'foryou', 'viral', 'trending', 'content']
    }
    
    platform_additions = platform_tags.get(platform, [])
    
    # Combine and return requested number
    all_tags = base_tags + platform_additions
    selected_tags = all_tags[:limit]
    
    return selected_tags


def format_hashtags_for_platform(hashtags, platform):
    """Format hashtags appropriately for each platform"""
    
    hashtag_list = hashtags.get('trending', [])
    
    if platform == 'Instagram':
        # All hashtags on separate lines or grouped
        return ' '.join([f'#{tag}' for tag in hashtag_list])
    
    elif platform == 'Twitter':
        # Limited hashtags, space-efficient
        limited_tags = hashtag_list[:3]
        return ' '.join([f'#{tag}' for tag in limited_tags])
    
    elif platform == 'LinkedIn':
        # Professional spacing
        return ' '.join([f'#{tag}' for tag in hashtag_list[:5]])
    
    elif platform == 'TikTok':
        # Many hashtags, trending-focused
        return ' '.join([f'#{tag}' for tag in hashtag_list])
    
    return ' '.join([f'#{tag}' for tag in hashtag_list])


# Trending hashtags library (updated quarterly)
TRENDING_HASHTAGS = {
    'social_media': ['socialmedia', 'instagram', 'facebook', 'twitter', 'tiktok'],
    'photography': ['photography', 'photooftheday', 'instaphotography', 'shutterstock'],
    'lifestyle': ['lifestyle', 'dailylife', 'lifeisbeautiful', 'lifestyle'],
    'business': ['business', 'entrepreneur', 'startup', 'businessowner'],
    'wellness': ['wellness', 'health', 'fitness', 'mindfulness', 'selfcare'],
    'creative': ['creative', 'art', 'design', 'creative', 'artisan'],
}


def add_trending_context(hashtags, trend_category='social_media'):
    """Add trending hashtags from current trends"""
    
    trending = TRENDING_HASHTAGS.get(trend_category, TRENDING_HASHTAGS['social_media'])
    
    # Merge with generated hashtags (avoid duplicates)
    combined = list(dict.fromkeys(trending + hashtags))
    
    return combined
