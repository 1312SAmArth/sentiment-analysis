import praw
import os
from dotenv import load_dotenv
from sentiment_analyzer import SentimentAnalyzer
from urllib.parse import urlparse
import re

load_dotenv()

class RedditStreamer:
    def __init__(self):
        # 1. Initialize PRAW connection using environment variables
        # Ensure your .env file has valid REDDIT_CLIENT_ID, SECRET, and USER_AGENT
        self.reddit = praw.Reddit(
            client_id=os.getenv('REDDIT_CLIENT_ID'),
            client_secret=os.getenv('REDDIT_CLIENT_SECRET'),
            user_agent=os.getenv('REDDIT_USER_AGENT')
        )
        self.analyzer = SentimentAnalyzer()
    
    # --- Helper Method ---
    def _extract_submission_id(self, url: str) -> str | None:
        """Extracts the submission ID from a full Reddit URL."""
        parsed = urlparse(url)
        clean_path = parsed.path.strip('/')
        
        # Regex to find the ID (e.g., the 6-character string after /comments/)
        match = re.search(r'comments/(\w+)', clean_path)
        
        if match:
            return match.group(1)
        
        return None

    # 🚀 NEW METHOD ADDED: Fetches comments from a specific post URL
    def get_comments_from_url(self, url: str, limit=50) -> list[str]:
        """
        Extracts the submission ID from a Reddit URL, fetches the top comments, 
        and returns them as a list of text strings.
        """
        submission_id = self._extract_submission_id(url)

        if not submission_id:
            raise ValueError(f"Could not extract a valid Reddit submission ID from the URL: {url}")

        try:
            # Use PRAW to fetch the submission by ID
            submission = self.reddit.submission(id=submission_id)
            
            # Replace 'MoreComments' objects with actual comments (fetch up to 50 for simplicity)
            submission.comments.replace_more(limit=0) 
            comment_list = submission.comments.list()
            
            comments_text = []
            
            # Iterate through the fetched comments up to the limit
            for comment in comment_list[:limit]:
                # Filter out deleted, removed, or empty comments
                if comment.author and comment.body:
                    comments_text.append(comment.body)
            
            return comments_text

        except Exception as e:
            # Re-raise PRAW exceptions for better error reporting in FastAPI
            raise Exception(f"PRAW/Reddit API Error while fetching comments: {e}")

    # --- Existing Methods ---

    def stream_subreddit(self, subreddit_name, limit=10):
        """
        Fetch recent posts from a subreddit and analyze sentiment
        """
        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            posts = []
            
            for submission in subreddit.new(limit=limit):
                analysis = self.analyzer.analyze(submission.title)
                
                posts.append({
                    'id': submission.id,
                    'title': submission.title,
                    'score': submission.score,
                    'url': submission.url,
                    'created_utc': submission.created_utc,
                    'num_comments': submission.num_comments,
                    'sentiment': analysis['sentiment'],
                    'confidence': analysis.get('confidence', 0),
                    'emoji': analysis.get('emoji', '❓'),
                    'scores': analysis.get('scores', {})
                })
            
            return {
                'subreddit': subreddit_name,
                'count': len(posts),
                'posts': posts
            }
        except Exception as e:
            return {
                'error': str(e),
                'subreddit': subreddit_name
            }
    
    def stream_multiple_subreddits(self, subreddit_names, limit_per_sub=5):
        """
        Stream from multiple subreddits at once
        """
        all_results = []
        
        for subreddit_name in subreddit_names:
            result = self.stream_subreddit(subreddit_name, limit_per_sub)
            all_results.append(result)
        
        return all_results