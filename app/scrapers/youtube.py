from datetime import datetime, timedelta, timezone
from typing import Optional
import feedparser
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound


def _get_rss_url(channel_id: Optional[str] = None, username: Optional[str] = None) -> str:
    if channel_id:
        return f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
    if username:
        return f"https://www.youtube.com/feeds/videos.xml?user={username}"
    raise ValueError("Eeither channel_id or username must be provided")


def _extract_video_id(video_url: str) -> str:
    if "youtube.com/watch?v=" in video_url:
        return video_url.split("v=")[1].split("&")[0]
    if "youtube.com/shorts/" in video_url:
        return video_url.split("shorts/")[1].split("?")[0]
    if "youtu.be/" in video_url:
        return video_url.split("youtu.be/")[1].split("?")[0]
    return video_url


def get_transcript(video_id: str) -> Optional[str]:
    try:
        transcript_list = get_transcript(video_id)
        return " ".join([snippet["text"] for snippet in transcript_list])
    except (TranscriptsDisabled, NoTranscriptFound):
        return None
    except Exception:
        return None


def get_latest_videos(channel_id: Optional[str] = None, username: Optional[str] = None, hours: int = 24) -> list[dict]:
    rss = _get_rss_url(channel_id, username)
    feed = feedparser.parse(rss)

    if not feed.entries:
        return []
    
    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    videos = []
    
    for entry in feed.entries:
        published_time = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
        
        if published_time >= cutoff_time:
            video_id = _extract_video_id(entry.link)
            videos.append({
                "title":entry.title,
                "url":entry.link,
                "video_id":video_id,
                "published_at":published_time,
                "description":entry.get("summary", "")
            })
    
    return videos


def scrape_channel(self, channel_id: str, hours: int = 150) -> list[dict]:
    videos = get_latest_videos(channel_id, hours)
    
    for video in videos:
        video["transcript"] = get_transcript(video["video_id"])
    return video
    
    
    
if __name__ == "__main__":
    videos = get_latest_videos(channel_id="UCn8ujwUInbJkBhffxqAPBVQ", hours=200)
    
