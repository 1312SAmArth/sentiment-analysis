from reddit_streamer import RedditStreamer
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sentiment_analyzer import SentimentAnalyzer

# Initialize external classes
streamer = RedditStreamer()
analyzer = SentimentAnalyzer()

app = FastAPI(title="Sentiment Analysis API")

# Configure CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Models ---
class TextInput(BaseModel):
    text: str

class SubredditInput(BaseModel):
    subreddit: str
    limit: int = 10

class MultiSubredditInput(BaseModel):
    subreddits: list[str]
    limit_per_sub: int = 5

class UrlInput(BaseModel):
    url: str

# --- Endpoints ---
@app.get("/")
async def root():
    return {"message": "Sentiment Analysis API is running!"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/analyze")
async def analyze_text(input: TextInput):
    try:
        result = analyzer.analyze(input.text)
        if 'error' in result:
            raise HTTPException(status_code=400, detail=result['error'])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze-reddit")
async def analyze_reddit_url(input: UrlInput):
    """
    Accepts a Reddit URL, scrapes comments, and analyzes their sentiment.
    """
    try:
        raw_comments = streamer.get_comments_from_url(input.url)
        
        if not raw_comments:
            raise HTTPException(status_code=404, detail="No comments found for the provided Reddit URL.")

        analyzed_comments = []
        
        # Analyze sentiment for each raw comment text
        for comment_text in raw_comments:
            if not comment_text or not comment_text.strip():
                continue

            sentiment_result = analyzer.analyze(comment_text)
            
            # 💡 FIX APPLIED: Include the original comment_text in the result object
            analyzed_comments.append({
                "text": comment_text, # <--- THIS LINE WAS MISSING IN LOGIC
                "sentiment": sentiment_result.get('sentiment'),
                "confidence": sentiment_result.get('confidence', 0), 
            })

        return {
            "post_url": input.url,
            "comments_count": len(analyzed_comments),
            "comments": analyzed_comments
        }
    
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=f"Invalid Reddit URL or extraction error: {str(ve)}")
    except Exception as e:
        print(f"Error during Reddit analysis: {e}")
        raise HTTPException(status_code=500, detail="Failed to process Reddit URL. Check backend logs for detail.")


@app.post("/stream/subreddit")
async def stream_subreddit(input: SubredditInput):
    """
    Stream posts from a single subreddit
    """
    try:
        result = streamer.stream_subreddit(input.subreddit, input.limit)
        if 'error' in result:
            raise HTTPException(status_code=400, detail=result['error'])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/stream/multiple")
async def stream_multiple(input: MultiSubredditInput):
    """
    Stream from multiple subreddits
    """
    try:
        results = streamer.stream_multiple_subreddits(input.subreddits, input.limit_per_sub)
        return {
            'count': len(results),
            'results': results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))