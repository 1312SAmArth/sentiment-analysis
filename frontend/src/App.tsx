import React, { useState } from "react";
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
} from "recharts";
import {
  Send,
  TrendingUp,
  MessageSquare,
  ThumbsUp,
  Brain,
  Sparkles,
  Play,
  Trash2,
} from "lucide-react";

interface SentimentResult {
  text: string;
  sentiment: string;
  confidence: number;
}

const COLORS = [
  "hsl(var(--positive))",
  "hsl(var(--neutral))",
  "hsl(var(--negative))",
];

const Index = () => {
  const [text, setText] = useState("");
  const [history, setHistory] = useState<SentimentResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [toastMessage, setToastMessage] = useState("");
  const [toastType, setToastType] = useState<"success" | "error" | "info">("info");
  const [subreddit, setSubreddit] = useState("");
  const [chartData, setChartData] = useState([
    { name: "Positive", value: 0 },
    { name: "Neutral", value: 0 },
    { name: "Negative", value: 0 },
  ]);

  const showToast = (message: string, type: "success" | "error" | "info" = "info") => {
    setToastMessage(message);
    setToastType(type);
    setTimeout(() => setToastMessage(""), 3000);
  };

  const updateChartData = (updatedHistory: SentimentResult[]) => {
    const counts = updatedHistory.reduce(
      (acc, item) => {
        const sentiment = item.sentiment.charAt(0).toUpperCase() + item.sentiment.slice(1);
        if (sentiment === "Positive" || sentiment === "Negative" || sentiment === "Neutral") {
          acc[sentiment] = (acc[sentiment] || 0) + 1;
        }
        return acc;
      },
      { Positive: 0, Neutral: 0, Negative: 0 } as Record<string, number>
    );

    setChartData([
      { name: "Positive", value: counts.Positive },
      { name: "Neutral", value: counts.Neutral },
      { name: "Negative", value: counts.Negative },
    ]);
  };

  const analyzeSentiment = async () => {
    if (!text.trim()) {
      showToast("Please enter some text to analyze!", "error");
      return;
    }

    setLoading(true);
    try {
      const response = await fetch("http://localhost:8000/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });

      if (!response.ok) throw new Error("API request failed");

      const result = await response.json();
      const newResult: SentimentResult = {
        text,
        sentiment: result.sentiment,
        confidence: result.scores?.compound || 0,
      };

      const updatedHistory = [newResult, ...history].slice(0, 50);
      setHistory(updatedHistory);
      setText("");
      updateChartData(updatedHistory);
      showToast("Sentiment analyzed successfully!", "success");
    } catch (error) {
      console.error(error);
      showToast("Failed to analyze sentiment.", "error");
    } finally {
      setLoading(false);
    }
  };

  const analyzeReddit = async () => {
    if (!subreddit.trim()) {
      showToast("Please enter a subreddit name!", "error");
      return;
    }

    setLoading(true);
    try {
      const response = await fetch("http://localhost:8000/stream/subreddit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ subreddit: subreddit, limit: 10 }),
      });

      if (!response.ok) throw new Error("API request failed");

      const result = await response.json();
      
      if (result.error) {
        showToast(result.error, "error");
        return;
      }

      // Add all posts to history
      const newResults: SentimentResult[] = result.posts.map((post: any) => ({
        text: post.title,
        sentiment: post.sentiment,
        confidence: post.scores?.compound || 0,
      }));

      const updatedHistory = [...newResults, ...history].slice(0, 50);
      setHistory(updatedHistory);
      setSubreddit("");
      updateChartData(updatedHistory);
      showToast(`Analyzed ${newResults.length} Reddit posts from r/${result.subreddit}!`, "success");
    } catch (error) {
      console.error(error);
      showToast("Failed to stream from Reddit. Check subreddit name.", "error");
    } finally {
      setLoading(false);
    }
  };

  const clearHistory = () => {
    setHistory([]);
    setChartData([
      { name: "Positive", value: 0 },
      { name: "Neutral", value: 0 },
      { name: "Negative", value: 0 },
    ]);
    showToast("History cleared!", "info");
  };

  const getToastColor = () => {
    switch (toastType) {
      case "success": return "bg-[hsl(var(--positive)/0.1)] text-[hsl(var(--positive))] border border-[hsl(var(--positive)/0.2)]";
      case "error": return "bg-[hsl(var(--negative)/0.1)] text-[hsl(var(--negative))] border border-[hsl(var(--negative)/0.2)]";
      default: return "bg-[hsl(var(--neutral)/0.1)] text-[hsl(var(--neutral))] border border-[hsl(var(--neutral)/0.2)]";
    }
  };
  
  const getSentimentStyle = (sentiment: string) => {
    const sentimentLower = sentiment.toLowerCase();
    if (sentimentLower.includes("positive") || sentimentLower === "happy" || sentimentLower === "excited") {
      return {
        bg: "bg-[hsl(var(--positive)/0.1)] border-[hsl(var(--positive)/0.3)]",
        text: "text-[hsl(var(--positive))]",
        glow: "shadow-[0_0_10px_hsl(var(--positive-glow)/0.3)]",
      };
    } else if (sentimentLower.includes("negative") || sentimentLower === "sad" || sentimentLower === "angry") {
      return {
        bg: "bg-[hsl(var(--negative)/0.1)] border-[hsl(var(--negative)/0.3)]",
        text: "text-[hsl(var(--negative))]",
        glow: "shadow-[0_0_10px_hsl(var(--negative-glow)/0.3)]",
      };
    } else {
      return {
        bg: "bg-[hsl(var(--neutral)/0.1)] border-[hsl(var(--neutral)/0.3)]",
        text: "text-[hsl(var(--neutral))]",
        glow: "shadow-[0_0_10px_hsl(var(--neutral-glow)/0.3)]",
      };
    }
  };

  return (
    <div className="min-h-screen p-4 md:p-8 overflow-x-hidden bg-[hsl(var(--background))]">
      {toastMessage && (
        <div className={`fixed top-4 right-4 ${getToastColor()} px-6 py-3 rounded-xl shadow-lg z-50 animate-fade-in font-medium`}>
          {toastMessage}
        </div>
      )}

      <div className="max-w-7xl mx-auto space-y-6">
        <header className="text-center space-y-4 pt-8 pb-4">
          <div className="inline-block">
            <div className="flex items-center justify-center gap-3 mb-2">
              <div className="relative">
                <Brain className="w-12 h-12 text-[hsl(var(--primary))]" />
                <Sparkles className="w-5 h-5 text-[hsl(var(--accent))] absolute -top-1 -right-1" />
              </div>
              <h1 className="text-5xl md:text-6xl font-bold bg-gradient-to-r from-[hsl(var(--foreground))] via-[hsl(var(--primary))] to-[hsl(var(--foreground))] bg-clip-text text-transparent">
                SentiMind
              </h1>
            </div>
            <p className="text-[hsl(var(--foreground))] text-lg font-medium">
              AI-powered sentiment analysis dashboard
            </p>
            <div className="h-1 w-full animated-gradient rounded-full mt-3"></div>
          </div>
        </header>

        <div className="grid md:grid-cols-2 gap-6">
          <div className="glass-card rounded-2xl p-6 hover-lift border-l-4 border-l-[hsl(var(--primary))] shadow-soft">
            <div className="mb-4">
              <h2 className="text-xl font-semibold flex items-center gap-2 text-[hsl(var(--foreground))]">
                <MessageSquare className="text-[hsl(var(--primary))]" /> Enter Text for Analysis
              </h2>
              <p className="text-[hsl(var(--muted-foreground))] text-sm mt-1">
                Type or paste any sentence to detect sentiment.
              </p>
            </div>
            <div>
              <textarea
                value={text}
                onChange={(e) => setText(e.target.value)}
                placeholder="Type something like — 'I love using this app!'"
                rows={5}
                className="w-full resize-none mt-2 bg-[hsl(var(--card))] border border-[hsl(var(--border))] rounded-xl p-3 text-[hsl(var(--foreground))] focus:outline-none focus:ring-2 focus:ring-[hsl(var(--primary-glow)/0.5)] focus:border-[hsl(var(--primary))] transition-all placeholder-[hsl(var(--muted-foreground))]"
              />
              <div className="flex gap-3 mt-4">
                <button
                  onClick={analyzeSentiment}
                  disabled={loading}
                  className="flex items-center gap-2 bg-[hsl(var(--primary))] hover:bg-[hsl(var(--primary-glow))] text-white px-5 py-2.5 rounded-xl hover-glow transition-all disabled:opacity-50 disabled:cursor-not-allowed font-medium"
                >
                  {loading ? (
                    <>
                      <Play className="animate-spin w-4 h-4" /> Analyzing...
                    </>
                  ) : (
                    <>
                      <Send className="w-4 h-4" /> Analyze
                    </>
                  )}
                </button>
                <button
                  onClick={clearHistory}
                  className="flex items-center gap-2 border border-[hsl(var(--border))] text-[hsl(var(--foreground))] px-5 py-2.5 rounded-xl hover:bg-[hsl(var(--muted)/0.5)] transition-all font-medium"
                >
                  <Trash2 className="w-4 h-4" /> Clear
                </button>
              </div>
            </div>
          </div>

          <div className="glass-card rounded-2xl p-6 hover-lift border-l-4 border-l-[hsl(var(--secondary))] shadow-soft">
            <div className="mb-4">
              <h2 className="text-xl font-semibold flex items-center gap-2 text-[hsl(var(--foreground))]">
                <MessageSquare className="text-[hsl(var(--secondary))]" /> Stream from Reddit
              </h2>
              <p className="text-[hsl(var(--muted-foreground))] text-sm mt-1">
                Enter a subreddit name (e.g., python, news, technology)
              </p>
            </div>
            <div>
              <input
                type="text"
                value={subreddit}
                onChange={(e) => setSubreddit(e.target.value)}
                placeholder="e.g., python, technology, worldnews"
                className="w-full mt-2 bg-[hsl(var(--card))] border border-[hsl(var(--border))] rounded-xl p-3 text-[hsl(var(--foreground))] focus:outline-none focus:ring-2 focus:ring-[hsl(var(--secondary-glow)/0.5)] focus:border-[hsl(var(--secondary))] transition-all placeholder-[hsl(var(--muted-foreground))]"
              />
              <div className="flex gap-3 mt-4">
                <button
                  onClick={analyzeReddit}
                  disabled={loading}
                  className="flex items-center gap-2 bg-[hsl(var(--secondary))] hover:bg-[hsl(var(--secondary-glow))] text-[hsl(var(--foreground))] px-5 py-2.5 rounded-xl hover-glow transition-all disabled:opacity-50 disabled:cursor-not-allowed font-medium"
                >
                  {loading ? (
                    <>
                      <Play className="animate-spin w-4 h-4" /> Streaming...
                    </>
                  ) : (
                    <>
                      <Send className="w-4 h-4" /> Stream Posts
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>
        </div>

        <div className="grid md:grid-cols-2 gap-6">
          <div className="glass-card rounded-2xl p-6 border-l-4 border-l-[hsl(var(--positive))] shadow-soft">
            <div className="mb-4">
              <h2 className="flex items-center gap-2 text-xl font-semibold text-[hsl(var(--foreground))]">
                <TrendingUp className="text-[hsl(var(--positive))]" /> Sentiment Overview
              </h2>
              <p className="text-[hsl(var(--muted-foreground))] text-sm mt-1">Visual distribution of sentiments</p>
            </div>
            <div>
              <ResponsiveContainer width="100%" height={250}>
                <PieChart>
                  <Pie
                    data={chartData}
                    cx="50%"
                    cy="50%"
                    outerRadius={90}
                    fill="#8884d8"
                    dataKey="value"
                    label={(entry: any) => entry.name}
                  >
                    {chartData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', borderRadius: '12px', border: '1px solid hsl(var(--border))', boxShadow: '0 4px 6px hsl(var(--foreground)/0.05)' }} />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="glass-card rounded-2xl p-6 hover-lift border-l-4 border-l-[hsl(var(--negative))] shadow-soft">
            <div className="mb-4">
              <h2 className="flex items-center gap-2 text-xl font-semibold text-[hsl(var(--foreground))]">
                <TrendingUp className="text-[hsl(var(--negative))]" /> Sentiment Frequency
              </h2>
              <p className="text-[hsl(var(--muted-foreground))] text-sm mt-1">Count of each sentiment in recent analyses</p>
            </div>
            <div>
              <ResponsiveContainer width="100%" height={250}>
                <BarChart data={chartData}>
                  <XAxis dataKey="name" stroke="hsl(var(--muted-foreground))" />
                  <YAxis stroke="hsl(var(--muted-foreground))" />
                  <Tooltip contentStyle={{ backgroundColor: 'hsl(var(--card))', borderRadius: '12px', border: '1px solid hsl(var(--border))', boxShadow: '0 4px 6px hsl(var(--foreground)/0.05)' }} />
                  <Bar dataKey="value" fill="hsl(var(--primary))" radius={[10, 10, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        <div className="glass-card rounded-2xl p-6 hover-lift shadow-soft">
          <div className="mb-4">
            <h2 className="flex items-center gap-2 font-semibold text-xl text-[hsl(var(--foreground))]">
              <ThumbsUp className="text-[hsl(var(--primary))]" /> Recent Analyses
            </h2>
            <p className="text-[hsl(var(--muted-foreground))] text-sm mt-1">Latest analyzed sentences</p>
          </div>
          <div>
            <div className="space-y-3 max-h-96 overflow-y-auto custom-scrollbar">
              {history.length === 0 ? (
                <p className="text-[hsl(var(--muted-foreground))] text-center italic py-8">No analysis yet - try analyzing some text or streaming from Reddit!</p>
              ) : (
                history.map((item, i) => {
                  const style = getSentimentStyle(item.sentiment);
                  return (
                    <div
                      key={i}
                      className={`p-4 rounded-xl border transition-all hover-lift ${style.bg} hover:${style.glow}`}
                    >
                      <p className="text-sm mb-2 text-[hsl(var(--foreground))]">{item.text}</p>
                      <div className="flex justify-between text-xs">
                        <span className="text-[hsl(var(--muted-foreground))]">
                          Sentiment:{" "}
                          <b className={style.text}>{item.sentiment}</b>
                        </span>
                        <span className="text-[hsl(var(--muted-foreground))]">Score: {(item.confidence * 100).toFixed(0)}%</span>
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Index;