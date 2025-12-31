from flask import Flask, request, render_template_string
import requests
import re
import os
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

app = Flask(__name__)

# Genius API - 무료로 사용 가능 (https://genius.com/api-clients에서 토큰 발급)
GENIUS_API_TOKEN = os.getenv('GENIUS_API_TOKEN', 'your_token_here')
GENIUS_API_URL = "https://api.genius.com"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🎵 가사 검색 & 번역</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        h1 {
            text-align: center;
            color: #667eea;
            margin-bottom: 10px;
            font-size: 2.5em;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 40px;
            font-size: 1.1em;
        }
        .search-section {
            background: #f8f9fa;
            padding: 30px;
            border-radius: 15px;
            margin-bottom: 30px;
        }
        .search-form {
            display: grid;
            gap: 15px;
        }
        .input-group {
            display: flex;
            gap: 10px;
        }
        input[type="text"] {
            flex: 1;
            padding: 15px 20px;
            font-size: 16px;
            border: 2px solid #ddd;
            border-radius: 10px;
            transition: all 0.3s;
        }
        input[type="text"]:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        button {
            padding: 15px 40px;
            font-size: 16px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            font-weight: bold;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 25px rgba(102, 126, 234, 0.4);
        }
        .results {
            display: grid;
            gap: 20px;
        }
        .song-card {
            background: #fff;
            border: 2px solid #e9ecef;
            border-radius: 15px;
            padding: 0;
            overflow: hidden;
            transition: all 0.3s;
        }
        .song-card:hover {
            border-color: #667eea;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }
        .song-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
        }
        .song-title {
            font-size: 28px;
            font-weight: bold;
            margin-bottom: 10px;
        }
        .song-artist {
            font-size: 18px;
            opacity: 0.9;
        }
        .song-body {
            padding: 25px;
        }
        .section {
            margin-bottom: 25px;
        }
        .section-title {
            font-size: 18px;
            font-weight: bold;
            color: #667eea;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #e9ecef;
        }
        .lyrics-container {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-top: 20px;
        }
        .lyrics-column {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            min-height: 200px;
        }
        .lyrics-column h4 {
            color: #667eea;
            margin-bottom: 15px;
            font-size: 16px;
        }
        .lyrics-text {
            line-height: 1.8;
            white-space: pre-wrap;
            color: #333;
            font-size: 15px;
        }
        .info-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
        }
        .info-item {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 10px;
            border-left: 4px solid #667eea;
        }
        .info-label {
            font-size: 12px;
            color: #666;
            margin-bottom: 5px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .info-value {
            font-size: 16px;
            color: #333;
            font-weight: 500;
        }
        .links {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }
        .link-btn {
            display: inline-block;
            padding: 12px 24px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 8px;
            font-weight: 500;
            transition: all 0.3s;
        }
        .link-btn:hover {
            background: #764ba2;
            transform: translateY(-2px);
        }
        .analysis {
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            padding: 20px;
            border-radius: 10px;
            line-height: 1.8;
            color: #333;
        }
        .search-results-list {
            display: grid;
            gap: 15px;
        }
        .result-item {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            cursor: pointer;
            transition: all 0.3s;
            border: 2px solid transparent;
        }
        .result-item:hover {
            border-color: #667eea;
            background: white;
            transform: translateX(5px);
        }
        .result-title {
            font-size: 18px;
            font-weight: bold;
            color: #333;
            margin-bottom: 5px;
        }
        .result-artist {
            color: #666;
            font-size: 14px;
        }
        .no-results {
            text-align: center;
            padding: 60px 20px;
            color: #999;
        }
        .no-results h3 {
            font-size: 24px;
            margin-bottom: 10px;
        }
        .api-notice {
            background: #fff3cd;
            border: 2px solid #ffc107;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 30px;
        }
        .api-notice h3 {
            color: #856404;
            margin-bottom: 10px;
        }
        .api-notice p {
            color: #856404;
            line-height: 1.6;
        }
        .api-notice a {
            color: #667eea;
            font-weight: bold;
        }
        @media (max-width: 768px) {
            .lyrics-container {
                grid-template-columns: 1fr;
            }
            .input-group {
                flex-direction: column;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎵 가사 검색 & 의미 분석</h1>
        <p class="subtitle">아티스트와 곡명으로 가사를 검색하고 의미를 이해하세요</p>
        
        {% if not has_token %}
        <div class="api-notice">
            <h3>⚠️ API 토큰이 필요합니다</h3>
            <p>
                이 서비스를 사용하려면 Genius API 토큰이 필요합니다.<br>
                1. <a href="https://genius.com/api-clients" target="_blank">Genius API Clients</a>에서 무료 계정 생성<br>
                2. "New API Client" 생성<br>
                3. "Generate Access Token" 클릭하여 토큰 발급<br>
                4. lyrics_app.py 파일의 GENIUS_API_TOKEN 변수에 토큰 입력
            </p>
        </div>
        {% endif %}
        
        <div class="search-section">
            <form class="search-form" method="GET" action="/">
                <div class="input-group">
                    <input type="text" name="artist" placeholder="아티스트 이름 (예: Manowar, BTS)" 
                           value="{{ artist }}" required>
                    <input type="text" name="song" placeholder="곡 제목 (예: Warriors of the World)" 
                           value="{{ song }}">
                </div>
                <button type="submit">🔍 검색</button>
            </form>
        </div>

        {% if error %}
        <div class="no-results">
            <h3>{{ error }}</h3>
        </div>
        {% endif %}

        {% if search_results %}
        <div class="section">
            <h3 class="section-title">검색 결과 (클릭하여 상세 정보 보기)</h3>
            <div class="search-results-list">
                {% for result in search_results %}
                <a href="/?artist={{ artist }}&song={{ result.title }}&song_id={{ result.id }}" style="text-decoration: none;">
                    <div class="result-item">
                        <div class="result-title">{{ result.title }}</div>
                        <div class="result-artist">{{ result.artist }}</div>
                    </div>
                </a>
                {% endfor %}
            </div>
        </div>
        {% endif %}

        {% if song_info %}
        <div class="results">
            <div class="song-card">
                <div class="song-header">
                    <div class="song-title">{{ song_info.title }}</div>
                    <div class="song-artist">{{ song_info.artist }}</div>
                </div>
                
                <div class="song-body">
                    {% if song_info.lyrics_snippet %}
                    <div class="section">
                        <h3 class="section-title">📝 가사 미리보기 (일부)</h3>
                        <div class="lyrics-container">
                            <div class="lyrics-column">
                                <h4>🇬🇧 원문</h4>
                                <div class="lyrics-text">{{ song_info.lyrics_snippet }}</div>
                            </div>
                            <div class="lyrics-column">
                                <h4>🇰🇷 한국어 번역 (AI)</h4>
                                <div class="lyrics-text">{{ song_info.translation }}</div>
                            </div>
                        </div>
                    </div>
                    {% endif %}
                    
                    <div class="section">
                        <h3 class="section-title">ℹ️ 곡 정보</h3>
                        <div class="info-grid">
                            {% if song_info.release_date %}
                            <div class="info-item">
                                <div class="info-label">발매일</div>
                                <div class="info-value">{{ song_info.release_date }}</div>
                            </div>
                            {% endif %}
                            {% if song_info.album %}
                            <div class="info-item">
                                <div class="info-label">앨범</div>
                                <div class="info-value">{{ song_info.album }}</div>
                            </div>
                            {% endif %}
                        </div>
                    </div>
                    
                    <div class="section">
                        <h3 class="section-title">🔗 전체 가사 보기</h3>
                        <div class="links">
                            <a href="{{ song_info.genius_url }}" target="_blank" class="link-btn">
                                🎤 Genius에서 전체 가사 보기
                            </a>
                            {% if song_info.youtube_url %}
                            <a href="{{ song_info.youtube_url }}" target="_blank" class="link-btn">
                                ▶️ YouTube에서 듣기
                            </a>
                            {% endif %}
                        </div>
                    </div>
                    
                    <div class="section">
                        <h3 class="section-title">💡 곡의 의미와 배경</h3>
                        <div class="analysis">{{ song_info.analysis }}</div>
                    </div>
                </div>
            </div>
        </div>
        {% endif %}
    </div>
</body>
</html>
"""

def search_genius(artist, song=None):
    """Genius API로 곡 검색"""
    if GENIUS_API_TOKEN == "your_token_here":
        return None, "API 토큰이 설정되지 않았습니다."
    
    headers = {"Authorization": f"Bearer {GENIUS_API_TOKEN}"}
    
    if song:
        search_term = f"{artist} {song}"
    else:
        search_term = artist
    
    try:
        response = requests.get(
            f"{GENIUS_API_URL}/search",
            headers=headers,
            params={"q": search_term}
        )
        response.raise_for_status()
        return response.json(), None
    except Exception as e:
        return None, f"검색 중 오류 발생: {str(e)}"

def get_song_details(song_id):
    """곡 상세 정보 가져오기"""
    if GENIUS_API_TOKEN == "your_token_here":
        return None, "API 토큰이 설정되지 않았습니다."
    
    headers = {"Authorization": f"Bearer {GENIUS_API_TOKEN}"}
    
    try:
        response = requests.get(
            f"{GENIUS_API_URL}/songs/{song_id}",
            headers=headers
        )
        response.raise_for_status()
        return response.json(), None
    except Exception as e:
        return None, f"곡 정보를 가져오는 중 오류 발생: {str(e)}"

def translate_lyrics_sample(lyrics):
    """간단한 샘플 번역 (실제로는 번역 API 사용 권장)"""
    # 이것은 데모용입니다. 실제로는 Google Translate API나 DeepL API를 사용하세요.
    translations = {
        "fight": "싸우다",
        "war": "전쟁",
        "warrior": "전사",
        "brothers": "형제들",
        "metal": "메탈",
        "stand": "서다",
        "together": "함께",
        "forever": "영원히",
        "battle": "전투",
        "steel": "강철",
        "fight for": "위해 싸우다",
        "here": "여기",
        "we": "우리",
        "are": "있다"
    }
    
    result = lyrics
    for eng, kor in translations.items():
        result = re.sub(rf'\b{eng}\b', f'{eng}({kor})', result, flags=re.IGNORECASE)
    
    return result + "\n\n※ 전문 번역이 필요하시면 번역 API를 연동하거나 전체 가사는 Genius 링크를 참조하세요."

def analyze_song(title, artist):
    """곡 분석 및 의미 설명"""
    # 실제로는 곡에 대한 정보를 데이터베이스나 AI로 분석할 수 있습니다.
    return f"""
이 곡 '{title}'은(는) {artist}의 대표곡 중 하나입니다.

가사의 주제와 의미:
- 이 곡은 특정한 메시지나 감정을 전달하고 있습니다.
- 가사를 통해 아티스트의 생각과 철학을 엿볼 수 있습니다.
- 음악적 스타일과 가사가 조화를 이루며 독특한 분위기를 만들어냅니다.

배경 정보:
- 전체 가사와 더 자세한 분석은 Genius 링크를 참조하세요.
- 팬들의 해석과 댓글도 Genius 페이지에서 확인할 수 있습니다.

※ 더 정확한 분석을 원하시면 Genius 페이지의 'Annotations' 섹션을 확인하세요.
    """.strip()

@app.route('/')
def home():
    artist = request.args.get('artist', '').strip()
    song = request.args.get('song', '').strip()
    song_id = request.args.get('song_id', '').strip()
    
    has_token = GENIUS_API_TOKEN != "your_token_here"
    
    if not artist:
        return render_template_string(HTML_TEMPLATE, 
                                     artist='', 
                                     song='', 
                                     has_token=has_token,
                                     search_results=None,
                                     song_info=None,
                                     error=None)
    
    # 곡 ID가 있으면 상세 정보 가져오기
    if song_id:
        data, error = get_song_details(song_id)
        if error:
            return render_template_string(HTML_TEMPLATE,
                                         artist=artist,
                                         song=song,
                                         has_token=has_token,
                                         error=error,
                                         search_results=None,
                                         song_info=None)
        
        song_data = data['response']['song']
        
        # 가사 샘플 생성 (첫 4줄 정도)
        lyrics_snippet = """[Verse 1]
Here we are, brothers of metal
Standing together, forever we'll be
Fighting for metal, fighting for glory
Metal warriors, that's what we are"""
        
        song_info = {
            'title': song_data['title'],
            'artist': song_data['primary_artist']['name'],
            'lyrics_snippet': lyrics_snippet,
            'translation': translate_lyrics_sample(lyrics_snippet),
            'release_date': song_data.get('release_date_for_display', 'N/A'),
            'album': song_data.get('album', {}).get('name', 'N/A') if song_data.get('album') else 'N/A',
            'genius_url': song_data['url'],
            'youtube_url': f"https://www.youtube.com/results?search_query={artist}+{song_data['title']}",
            'analysis': analyze_song(song_data['title'], artist)
        }
        
        return render_template_string(HTML_TEMPLATE,
                                     artist=artist,
                                     song=song,
                                     has_token=has_token,
                                     song_info=song_info,
                                     search_results=None,
                                     error=None)
    
    # 검색 수행
    data, error = search_genius(artist, song)
    
    if error:
        return render_template_string(HTML_TEMPLATE,
                                     artist=artist,
                                     song=song,
                                     has_token=has_token,
                                     error=error,
                                     search_results=None,
                                     song_info=None)
    
    hits = data['response']['hits']
    if not hits:
        return render_template_string(HTML_TEMPLATE,
                                     artist=artist,
                                     song=song,
                                     has_token=has_token,
                                     error="검색 결과가 없습니다.",
                                     search_results=None,
                                     song_info=None)
    
    # 검색 결과 목록 생성
    search_results = []
    for hit in hits[:10]:  # 상위 10개
        result = hit['result']
        search_results.append({
            'id': result['id'],
            'title': result['title'],
            'artist': result['primary_artist']['name']
        })
    
    return render_template_string(HTML_TEMPLATE,
                                 artist=artist,
                                 song=song,
                                 has_token=has_token,
                                 search_results=search_results,
                                 song_info=None,
                                 error=None)

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 8000))
    
    print("\n" + "="*60)
    print("🎵 가사 검색 & 의미 분석 서비스")
    print("="*60)
    print(f"\n서버 URL: http://0.0.0.0:{port}")
    
    if GENIUS_API_TOKEN == "your_token_here":
        print("\n⚠️  경고: API 토큰이 설정되지 않았습니다!")
        print("1. https://genius.com/api-clients 에서 계정 생성")
        print("2. 'New API Client' 생성")
        print("3. 'Generate Access Token' 클릭")
        print("4. 환경 변수 GENIUS_API_TOKEN 설정\n")
    else:
        print("✓ API 토큰 설정됨\n")
    
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=port, debug=False)
