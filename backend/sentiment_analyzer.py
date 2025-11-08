from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from datetime import datetime
from googletrans import Translator


class SentimentAnalyzer:
    def __init__(self):
        self.analyzer = SentimentIntensityAnalyzer()
        self.translator = Translator()

    def analyze(self, text):
        if not text or not text.strip():
            return {'error': 'Text cannot be empty', 'sentiment': None}

        # 🌐 Translate non-English text (e.g., Hindi → English)
        try:
            detected = self.translator.detect(text)
            if detected.lang != 'en':
                translated = self.translator.translate(text, src=detected.lang, dest='en')
                text = translated.text
        except Exception as e:
            print("Translation error:", e)

        text_lower = text.lower()
        scores = self.analyzer.polarity_scores(text)
        compound = scores['compound']

        # 🎯 PRIORITY 1: Questions & Doubts (check first)
        if any(word in text_lower for word in ['how do i', 'how to', 'can someone', 'anyone know', 'help me', 'confused about']):
            sentiment, emoji = 'seeking help', '🆘'
        
        elif text.strip().endswith('?') and any(word in text_lower for word in ['why', 'what', 'when', 'where', 'how', 'who']):
            sentiment, emoji = 'asking question', '❓'
        
        elif any(word in text_lower for word in ['doubt', 'not sure', 'wondering', 'question about', 'clarify']):
            sentiment, emoji = 'doubtful', '🤔'
        
        # 🌟 PRIORITY 2: Reviews & Feedback
        elif any(word in text_lower for word in ['best ever', 'highly recommend', '10/10', '5 stars', 'must buy', 'worth it']):
            sentiment, emoji = 'glowing review', '⭐'
        
        elif any(word in text_lower for word in ['waste of money', 'regret buying', 'scam', 'terrible product', 'do not buy', 'avoid']):
            sentiment, emoji = 'negative review', '👎'
        
        elif any(word in text_lower for word in ['good but', 'decent but', 'okay but', 'not bad but', 'could be better']):
            sentiment, emoji = 'mixed review', '🤷'
        
        elif any(phrase in text_lower for phrase in ['it works', 'does the job', 'as expected', 'nothing special']):
            sentiment, emoji = 'neutral review', '😐'
        
        # 💬 PRIORITY 3: Complaints & Requests
        elif any(word in text_lower for word in ['please fix', 'broken', 'not working', 'issue with', 'bug', 'error']):
            sentiment, emoji = 'complaint', '⚠️'
        
        elif any(word in text_lower for word in ['suggestion', 'would be nice', 'please add', 'feature request', 'hope you']):
            sentiment, emoji = 'feedback', '💡'
        
        elif any(word in text_lower for word in ['you should', 'i recommend', 'try this', 'check out', 'definitely']):
            sentiment, emoji = 'recommendation', '👍'

        # 🔥 PRIORITY 4: Strong Emotions & Special Cases
        elif any(word in text_lower for word in ['horny', 'turned on', 'aroused', 'sexy', 'hot af', 'attractive']):
            sentiment, emoji = 'flirty', '😏'
        
        elif any(word in text_lower for word in ['jealous', 'envious', 'wish i had', 'lucky them']):
            sentiment, emoji = 'jealous', '😒'
        
        elif any(word in text_lower for word in ['cringe', 'cringy', 'awkward', 'embarrassing', 'uncomfortable']):
            sentiment, emoji = 'cringe', '😬'
        
        elif any(word in text_lower for word in ['stressed', 'overwhelmed', 'pressure', "can't handle", 'too much']):
            sentiment, emoji = 'stressed', '😫'
        
        elif any(word in text_lower for word in ['excited', 'hyped', "can't wait", 'pumped', 'stoked']):
            sentiment, emoji = 'excited', '🤩'
        
        elif any(word in text_lower for word in ['exhausted', 'tired', 'drained', 'burnt out', 'sleepy']):
            sentiment, emoji = 'exhausted', '😴'
        
        elif any(word in text_lower for word in ['lonely', 'alone', 'isolated', 'nobody cares', 'by myself']):
            sentiment, emoji = 'lonely', '😢'
        
        elif any(word in text_lower for word in ['betrayed', 'backstabbed', 'lied to', 'cheated', 'trust broken']):
            sentiment, emoji = 'betrayed', '💔'
        
        elif any(word in text_lower for word in ['relieved', 'phew', 'thank god', 'finally', "glad that's over"]):
            sentiment, emoji = 'relieved', '😌'
        
        elif any(word in text_lower for word in ['nostalgic', 'remember when', 'miss those days', 'throwback', 'good old days']):
            sentiment, emoji = 'nostalgic', '🥺'
        
        elif any(word in text_lower for word in ['determined', 'will do this', 'gonna make it', "won't give up", 'focused']):
            sentiment, emoji = 'determined', '💪'
        
        elif any(word in text_lower for word in ['guilty', 'feel bad', "shouldn't have", 'regret', 'my fault']):
            sentiment, emoji = 'guilty', '😞'
        
        elif any(word in text_lower for word in ['shocked', "can't believe", 'no way', 'wtf', 'omg']):
            sentiment, emoji = 'shocked', '😱'
        
        elif any(word in text_lower for word in ['amused', 'lol', 'lmao', 'haha', 'funny', 'hilarious']):
            sentiment, emoji = 'amused', '😂'
        
        elif any(word in text_lower for word in ['offended', 'insulted', 'disrespected', 'how dare', 'rude']):
            sentiment, emoji = 'offended', '😤'
        
        elif any(word in text_lower for word in ['playful', 'just kidding', 'jk', 'teasing', 'messing with']):
            sentiment, emoji = 'playful', '😜'
        
        elif any(word in text_lower for word in ['empowered', 'strong', 'confident', 'capable', 'got this']):
            sentiment, emoji = 'empowered', '👑'
        
        elif any(word in text_lower for word in ['heartbroken', 'devastated', 'crushed', 'shattered', 'broken']):
            sentiment, emoji = 'heartbroken', '💔'
        
        elif any(word in text_lower for word in ['frustrated', 'annoying', 'fed up', 'irritating', 'ugh']):
            sentiment, emoji = 'frustrated', '😠'
        
        elif any(word in text_lower for word in ['peaceful', 'calm', 'relaxed', 'serene', 'tranquil']):
            sentiment, emoji = 'peaceful', '☮️'

        # 😊 PRIORITY 5: Existing General Emotions
        elif any(word in text_lower for word in ['great!', 'amazing', 'awesome', 'fantastic', 'superb', 'love it']):
            sentiment, emoji = 'happy', '😊'

        elif any(word in text_lower for word in ['angry', 'furious', 'hate', 'worst', 'annoyed']):
            sentiment, emoji = 'angry', '😡'

        elif any(word in text_lower for word in ['sad', 'upset', 'disappointed', 'depressed', 'unhappy']):
            sentiment, emoji = 'sad', '😞'

        elif any(word in text_lower for word in ['yeah right', 'as if', 'sure thing', 'obviously', 'totally']):
            sentiment, emoji = 'sarcastic', '😏'

        elif any(word in text_lower for word in ['interesting', 'curious', 'want to know', 'learning']):
            sentiment, emoji = 'curious', '🧐'

        elif any(word in text_lower for word in ['thank you', 'thanks', 'grateful', 'appreciate']):
            sentiment, emoji = 'appreciative', '🙏'

        elif any(word in text_lower for word in ['inspired', 'motivated', 'driven']):
            sentiment, emoji = 'motivated', '🔥'

        elif any(word in text_lower for word in ["confused", "don't get it", 'unclear']):
            sentiment, emoji = 'confused', '😕'

        elif any(word in text_lower for word in ['keep it up', 'well done', 'good job']):
            sentiment, emoji = 'supportive', '👏'

        elif any(word in text_lower for word in ['hope', 'hopefully', 'fingers crossed']):
            sentiment, emoji = 'hopeful', '🌈'

        elif any(word in text_lower for word in ['scared', 'afraid', 'nervous', 'worried', 'anxious']):
            sentiment, emoji = 'anxious', '😰'

        elif any(word in text_lower for word in ['wow', 'unbelievable']):
            sentiment, emoji = 'surprised', '😲'

        elif any(word in text_lower for word in ['bored', 'boring', 'uninterested', 'meh']):
            sentiment, emoji = 'bored', '🥱'

        elif any(word in text_lower for word in ['proud of', 'accomplished', 'achieved']):
            sentiment, emoji = 'proud', '🦁'

        elif any(word in text_lower for word in ['love', 'adorable', 'cute', 'beautiful', 'sweet']):
            sentiment, emoji = 'love', '❤️'

        elif any(word in text_lower for word in ['disgusting', 'gross', 'yuck', 'ew']):
            sentiment, emoji = 'disgusted', '🤢'

        elif any(word in text_lower for word in ['sorry', 'apologies', 'my bad', 'oops']):
            sentiment, emoji = 'regretful', '😔'

        # 📊 PRIORITY 6: Compound-based fallback
        elif compound >= 0.6:
            sentiment, emoji = 'very positive', '😄'

        elif 0.05 <= compound < 0.6:
            sentiment, emoji = 'positive', '🙂'

        elif -0.05 < compound < 0.05:
            sentiment, emoji = 'neutral', '😐'

        elif -0.5 <= compound <= -0.05:
            sentiment, emoji = 'negative', '☹️'

        else:
            sentiment, emoji = 'very negative', '😭'

        return {
            'text': text,
            'sentiment': sentiment,
            'emoji': emoji,
            'scores': {
                'positive': round(scores['pos'], 3),
                'negative': round(scores['neg'], 3),
                'neutral': round(scores['neu'], 3),
                'compound': round(scores['compound'], 3)
            },
            'timestamp': datetime.now().isoformat()
        }