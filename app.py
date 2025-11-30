"""
Event Discovery API - Dynamic Event Recommendation Engine
Author: Your Name
Institution: Dhanalakshmi Srinivasan University
Date: 30 November 2025
Project: Zoho EventClick Submission
"""

from flask import Flask, jsonify, request, redirect
from flask_cors import CORS
import requests
import os
from datetime import datetime
from urllib.parse import urlencode

# Import configuration
try:
    from config import Config
except ImportError:
    class Config:
        CLIENT_ID = os.getenv('CLIENT_ID', '')
        CLIENT_SECRET = os.getenv('CLIENT_SECRET', '')
        REDIRECT_URI = os.getenv('REDIRECT_URI', 'http://localhost:8000/callback')
        ORGANIZATION_KEY = os.getenv('ORGANIZATION_KEY', '')
        SHEET_ID = os.getenv('SHEET_ID', '0')
        ZOHO_DOMAIN = os.getenv('ZOHO_DOMAIN', 'https://sheet.zoho.com')
        OAUTH_AUTHORIZE_URL = "https://accounts.zoho.com/oauth/v2/auth"
        OAUTH_TOKEN_URL = "https://accounts.zoho.com/oauth/v2/token"
        SHEETS_API_URL = f"{ZOHO_DOMAIN}/api/v2"

# Initialize Flask app
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# Enable CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Set secret key
app.secret_key = os.getenv('CLIENT_SECRET', 'dev-key-change-in-production')

# Global token storage
tokens_store = {}

# ==================== HELPER FUNCTIONS ====================

def get_tokens():
    """Get stored tokens"""
    return tokens_store.get('access_token'), tokens_store.get('refresh_token')


def set_tokens(access_token, refresh_token=None):
    """Store tokens"""
    tokens_store['access_token'] = access_token
    if refresh_token:
        tokens_store['refresh_token'] = refresh_token


def validate_user_profile(user_profile):
    """Validate required fields in user profile"""
    required_fields = ['education_level', 'field', 'interests', 'location']
    
    for field in required_fields:
        if field not in user_profile:
            return False, f"Missing required field: {field}"
        if not user_profile[field]:
            return False, f"Empty value for field: {field}"
    
    if not isinstance(user_profile.get('interests'), list):
        return False, "interests must be a list"
    
    return True, "Valid"


def filter_and_recommend_events(events, user_profile):
    """
    AI-powered event recommendation algorithm
    Scoring: Type/Interests=40, Field=30, Location=20, Education=10
    Returns top 5 events
    """
    user_education = user_profile.get('education_level', '').lower().strip()
    user_field = user_profile.get('field', '').lower().strip()
    user_interests = [i.lower().strip() for i in user_profile.get('interests', [])]
    user_location = user_profile.get('location', '').lower().strip()
    
    scored_events = []
    
    for event in events:
        score = 0
        
        event_name_lower = event.get('event_name', '').lower()
        event_type_lower = event.get('type', '').lower()
        event_field_lower = event.get('field', '').lower()
        event_location_lower = event.get('location', '').lower()
        event_education_lower = event.get('education_level', '').lower()
        
        # 1. INTERESTS/TYPE MATCHING (40 points)
        for interest in user_interests:
            if interest and (interest in event_type_lower or interest in event_name_lower):
                score += 40
                break
        
        # 2. FIELD MATCHING (30 points)
        if user_field and event_field_lower:
            if user_field in event_field_lower or event_field_lower in user_field:
                score += 30
            elif event_field_lower == 'all':
                score += 15
        
        # 3. LOCATION MATCHING (20 points)
        if user_location and event_location_lower:
            if user_location in event_location_lower:
                score += 20
            elif event_location_lower == 'online':
                score += 20
        
        # 4. EDUCATION LEVEL MATCHING (10 points)
        if user_education and event_education_lower:
            if user_education in event_education_lower or event_education_lower == 'all':
                score += 10
        
        if score > 0:
            event_with_score = event.copy()
            event_with_score['relevance_score'] = score
            scored_events.append(event_with_score)
    
    scored_events.sort(key=lambda x: x['relevance_score'], reverse=True)
    return scored_events[:5]


def get_events_from_zoho_sheets():
    """Fetch all events from Zoho Sheets API"""
    access_token, _ = get_tokens()
    
    if not access_token:
        raise Exception('No access token available. Please authenticate first.')
    
    headers = {
        'Authorization': f'Zoho-oauthtoken {access_token}',
        'Content-Type': 'application/json'
    }
    
    url = f"{Config.SHEETS_API_URL}/worksheets/{Config.ORGANIZATION_KEY}/{Config.SHEET_ID}/rows"
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        rows = data.get('rows', [])
        
        if not rows:
            raise Exception('No data found in Zoho Sheets')
        
        column_names = [
            'event_name', 'date', 'end_date', 'location', 'type', 'field',
            'education_level', 'certificate', 'credits', 'prize_money',
            'registration_link', 'deadline', 'organizer', 'description',
            'skills_required', 'duration'
        ]
        
        events = []
        
        for row in rows[1:]:
            if not any(row):
                continue
            
            event = {}
            for idx, col_name in enumerate(column_names):
                if idx < len(row):
                    value = row[idx]
                    event[col_name] = str(value).strip() if value else ''
                else:
                    event[col_name] = ''
            
            events.append(event)
        
        return events
    
    except requests.exceptions.Timeout:
        raise Exception('Zoho API request timed out (15 seconds)')
    except requests.exceptions.ConnectionError:
        raise Exception('Failed to connect to Zoho API')
    except requests.exceptions.HTTPError as e:
        raise Exception(f'Zoho API error: {e.response.status_code}')
    except Exception as e:
        raise Exception(f'Error fetching events: {str(e)}')


# ==================== ROUTES ====================

@app.route('/', methods=['GET'])
def home():
    """API Documentation"""
    return jsonify({
        'service': 'Event Discovery API',
        'version': '1.0.0',
        'status': 'running',
        'description': 'AI-powered event recommendation system for Zoho SalesIQ',
        'author': 'Venkatesh',
        'institution': 'Dhanalakshmi Srinivasan University',
        'created': '30 November 2025',
        'endpoints': {
            'GET /': 'This documentation',
            'GET /health': 'Health check',
            'GET /auth': 'Start OAuth authentication',
            'GET /callback': 'OAuth callback',
            'POST /get-recommended-events': 'Get recommended events (MAIN)',
            'POST /test-filter': 'Test filtering with sample data',
            'GET /all-events': 'Get all events from database',
        },
        'github': 'https://github.com/YOUR_USERNAME/event-discovery-api'
    }), 200


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Event Discovery API',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat(),
        'environment': os.getenv('FLASK_ENV', 'development')
    }), 200


@app.route('/auth', methods=['GET'])
def initiate_oauth():
    """Step 1: Initiate OAuth flow"""
    try:
        params = {
            'client_id': Config.CLIENT_ID,
            'response_type': 'code',
            'scope': 'ZohoSheet.sheets.READ',
            'redirect_uri': Config.REDIRECT_URI,
            'state': 'secure_state_token_123'
        }
        
        auth_url = f"{Config.OAUTH_AUTHORIZE_URL}?{urlencode(params)}"
        return redirect(auth_url)
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Failed to initiate authentication: {str(e)}'
        }), 500


@app.route('/callback', methods=['GET'])
def oauth_callback():
    """Step 2: Handle OAuth callback"""
    try:
        code = request.args.get('code')
        error = request.args.get('error')
        
        if error:
            return jsonify({
                'status': 'error',
                'message': f'Authorization failed: {error}'
            }), 401
        
        if not code:
            return jsonify({
                'status': 'error',
                'message': 'No authorization code received'
            }), 400
        
        token_data = {
            'grant_type': 'authorization_code',
            'client_id': Config.CLIENT_ID,
            'client_secret': Config.CLIENT_SECRET,
            'redirect_uri': Config.REDIRECT_URI,
            'code': code
        }
        
        response = requests.post(Config.OAUTH_TOKEN_URL, data=token_data, timeout=10)
        response.raise_for_status()
        
        token_response = response.json()
        
        set_tokens(
            token_response.get('access_token'),
            token_response.get('refresh_token')
        )
        
        return jsonify({
            'status': 'success',
            'message': 'Successfully authenticated with Zoho!',
            'next_step': 'Use /get-recommended-events endpoint',
            'token_type': 'Bearer'
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Token exchange failed: {str(e)}'
        }), 500


@app.route('/test-filter', methods=['POST'])
def test_filter():
    """Test filtering endpoint (No auth needed - uses dummy data)"""
    try:
        user_profile = request.get_json()
        
        if not user_profile:
            return jsonify({
                'status': 'error',
                'message': 'No user profile provided'
            }), 400
        
        # Dummy events for testing
        dummy_events = [
            {
                'event_name': 'Smart India Hackathon 2024',
                'date': '15/01/2026',
                'end_date': '16/01/2026',
                'type': 'Hackathon',
                'field': 'All',
                'location': 'Pan India',
                'education_level': 'UG',
                'certificate': 'Yes',
                'registration_link': 'https://sih.gov.in/',
                'skills_required': 'Problem-solving, Innovation, Teamwork',
                'duration': '2 days'
            },
            {
                'event_name': 'Python Workshop',
                'date': '20/01/2026',
                'end_date': '22/01/2026',
                'type': 'Workshop',
                'field': 'CSE',
                'location': 'Online',
                'education_level': 'All',
                'certificate': 'Yes',
                'registration_link': 'https://example.com/',
                'skills_required': 'Python, Web Development',
                'duration': '3 days'
            }
        ]
        
        filtered = filter_and_recommend_events(dummy_events, user_profile)
        
        return jsonify({
            'status': 'success',
            'filtered_events': filtered
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/get-recommended-events', methods=['POST'])
def get_recommended_events():
    """MAIN ENDPOINT: Get recommended events based on user profile"""
    try:
        user_profile = request.get_json()
        
        if not user_profile:
            return jsonify({
                'status': 'error',
                'message': 'No user profile data provided'
            }), 400
        
        is_valid, message = validate_user_profile(user_profile)
        if not is_valid:
            return jsonify({
                'status': 'error',
                'message': message
            }), 400
        
        all_events = get_events_from_zoho_sheets()
        
        if not all_events:
            return jsonify({
                'status': 'error',
                'message': 'No events found in database'
            }), 404
        
        recommended_events = filter_and_recommend_events(all_events, user_profile)
        
        response = {
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'user_profile': user_profile,
            'database_stats': {
                'total_events': len(all_events),
                'matching_events': len(recommended_events)
            },
            'recommended_events': []
        }
        
        for idx, event in enumerate(recommended_events, 1):
            event_display = {
                'rank': idx,
                'event_name': event.get('event_name', 'N/A'),
                'date': event.get('date', 'N/A'),
                'end_date': event.get('end_date', 'N/A'),
                'location': event.get('location', 'N/A'),
                'type': event.get('type', 'N/A'),
                'field': event.get('field', 'N/A'),
                'registration_link': event.get('registration_link', '#'),
                'deadline': event.get('deadline', 'N/A'),
                'organizer': event.get('organizer', 'N/A'),
                'skills': event.get('skills_required', 'N/A'),
                'relevance_score': event.get('relevance_score', 0)
            }
            
            response['recommended_events'].append(event_display)
            
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error processing request: {str(e)}'
        }), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port, debug=True)

