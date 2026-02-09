#!/usr/bin/env python3
"""
Music Recommender - 音乐推荐机器人
支持：每日推荐、心情推荐、风格推荐、飞书发送
"""

import os
import json
import requests
import random
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# 配置
CONFIG_PATH = Path.home() / ".openclaw" / "openclaw.json"
SECRET_PATH = Path.home() / ".openclaw" / "secrets" / "feishu_app_secret"
RECEIVER_ID = "ou_a44cdd1c2064d3c9c22242b61ff8b926"


def load_config():
    default = {
        "mood_options": {
            "happy": "开心",
            "sad": "难过",
            "relaxed": "放松",
            "energetic": "充满活力",
            "focused": "专注",
            "sleepy": "犯困"
        },
        "genre_keywords": {
            "pop": ["流行", "Pop"],
            "rock": ["摇滚", "Rock"],
            "jazz": ["爵士", "Jazz"],
            "classical": ["古典", "Classical"],
            "electronic": ["电子", "Electronic"],
            "rnb": ["R&B", "Soul"],
            "folk": ["民谣", "Folk"],
            "hiphop": ["Hip-hop", "说唱"]
        },
        "default_mood": "happy",
        "top_tracks_count": 5
    }
    if Path("config.json").exists():
        with open("config.json") as f:
            default.update(json.load(f))
    return default


def load_openclaw_config():
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH) as f:
            return json.load(f)
    return {}


def load_secret():
    if SECRET_PATH.exists():
        with open(SECRET_PATH) as f:
            return f.read().strip()
    return None


class MusicRecommender:
    """音乐推荐机器人"""
    
    def __init__(self):
        self.config = load_config()
        self.mood_options = self.config.get("mood_options", {})
        self.genre_keywords = self.config.get("genre_keywords", {})
        
        # 内置歌曲库（模拟数据）
        self.songs = self.load_songs()
    
    def load_songs(self) -> List[Dict]:
        """加载歌曲库"""
        return [
            # Pop 流行
            {"title": "晴天", "artist": "周杰伦", "genre": "pop", "mood": ["happy", "relaxed"], "year": 2003},
            {"title": "稻香", "artist": "周杰伦", "genre": "pop", "mood": ["happy", "relaxed"], "year": 2008},
            {"title": "平凡之路", "artist": "朴树", "genre": "pop", "mood": ["relaxed", "focused"], "year": 2014},
            {"title": "演员", "artist": "薛之谦", "genre": "pop", "mood": ["sad"], "year": 2015},
            {"title": "等你下课", "artist": "周杰伦", "genre": "pop", "mood": ["happy", "relaxed"], "year": 2018},
            
            # Rock 摇滚
            {"title": "海阔天空", "artist": "Beyond", "genre": "rock", "mood": ["energetic", "happy"], "year": 1993},
            {"title": "追梦赤子心", "artist": "GALA", "genre": "rock", "mood": ["energetic", "focused"], "year": 2011},
            {"title": "夜空中最亮的星", "artist": "逃跑计划", "genre": "rock", "mood": ["relaxed", "focused"], "year": 2011},
            
            # Classical 古典
            {"title": "月光奏鸣曲", "artist": "贝多芬", "genre": "classical", "mood": ["relaxed", "focused"], "year": 1801},
            {"title": "命运交响曲", "artist": "贝多芬", "genre": "classical", "mood": ["energetic", "focused"], "year": 1808},
            {"title": "四季·春", "artist": "维瓦尔第", "genre": "classical", "mood": ["happy", "relaxed"], "year": 1725},
            
            # Jazz 爵士
            {"title": "What a Wonderful World", "artist": "Louis Armstrong", "genre": "jazz", "mood": ["happy", "relaxed"], "year": 1967},
            {"title": "Fly Me to the Moon", "artist": "Frank Sinatra", "genre": "jazz", "mood": ["happy", "relaxed"], "year": 1964},
            
            # Electronic 电子
            {"title": "Faded", "artist": "Alan Walker", "genre": "electronic", "mood": ["energetic", "focused"], "year": 2015},
            {"title": "The Nights", "artist": "Avicii", "genre": "electronic", "mood": ["energetic", "happy"], "year": 2014},
            
            # R&B / Soul
            {"title": "Just the Way You Are", "artist": "Bruno Mars", "genre": "rnb", "mood": ["happy", "relaxed"], "year": 2010},
            {"title": "Uptown Funk", "artist": "Bruno Mars", "genre": "rnb", "mood": ["energetic", "happy"], "year": 2014},
            
            # Folk 民谣
            {"title": "成都", "artist": "赵雷", "genre": "folk", "mood": ["relaxed", "sad"], "year": 2016},
            {"title": "南方姑娘", "artist": "赵雷", "genre": "folk", "mood": ["relaxed"], "year": 2011},
            
            # Hip-hop
            {"title": "致未来的自己", "artist": "Higher Brothers", "genre": "hiphop", "mood": ["energetic", "focused"], "year": 2018},
            {"title": "不用去猜", "artist": "GAI", "genre": "hiphop", "mood": ["energetic", "focused"], "year": 2017},
            
            # 轻音乐/纯音乐
            {"title": "雨的印记", "artist": "Yiruma", "genre": "instrumental", "mood": ["relaxed", "focused", "sleepy"], "year": 2001},
            {"title": "卡农", "artist": "帕赫贝尔", "genre": "instrumental", "mood": ["relaxed", "happy"], "year": 1694},
        ]
    
    def recommend(self, mood: str = None, genre: str = None, count: int = 1) -> List[Dict]:
        """推荐歌曲"""
        candidates = self.songs
        
        # 筛选
        if mood and mood in self.mood_options:
            candidates = [s for s in candidates if mood in s.get("mood", [])]
        
        if genre:
            candidates = [s for s in candidates if s.get("genre") == genre]
        
        if not candidates:
            candidates = self.songs
        
        # 随机选择
        selected = random.sample(candidates, min(count, len(candidates)))
        return selected
    
    def get_daily_recommendation(self) -> Dict:
        """每日推荐"""
        song = self.recommend(count=1)[0]
        
        # 心情推荐
        mood_song = self.recommend(mood=self.config.get("default_mood", "happy"), count=1)[0]
        
        return {
            "daily": song,
            "mood_recommendation": mood_song
        }
    
    def get_top_tracks(self, genre: str = None) -> List[Dict]:
        """获取热门歌曲"""
        candidates = self.songs
        if genre:
            candidates = [s for s in candidates if s.get("genre") == genre]
        
        # 按年份排序（越新越热门）
        sorted_songs = sorted(candidates, key=lambda x: x.get("year", 0), reverse=True)
        return sorted_songs[:self.config.get("top_tracks_count", 5)]
    
    def format_song(self, song: Dict, index: int = None) -> str:
        """格式化单首歌曲"""
        emoji_map = {
            "pop": "🎤",
            "rock": "🎸",
            "jazz": "🎷",
            "classical": "🎻",
            "electronic": "🎹",
            "rnb": "🎵",
            "folk": "🪕",
            "hiphop": "🎧",
            "instrumental": "🎼"
        }
        
        emoji = emoji_map.get(song.get("genre", ""), "🎵")
        year = song.get("year", "")
        
        lines = []
        if index:
            lines.append(f"{emoji} **{index}. {song['title']}**")
        else:
            lines.append(f"{emoji} **{song['title']}**")
        
        lines.append(f"   👤 {song['artist']}")
        if year:
            lines.append(f"   📅 {year}")
        
        # 心情标签
        moods = song.get("mood", [])
        mood_labels = {
            "happy": "开心",
            "sad": "难过",
            "relaxed": "放松",
            "energetic": "活力",
            "focused": "专注",
            "sleepy": "助眠"
        }
        mood_str = " | ".join([mood_labels.get(m, m) for m in moods])
        lines.append(f"   💭 {mood_str}")
        
        return "\n".join(lines)
    
    def format_daily_message(self) -> str:
        """格式化每日推荐消息"""
        recommendations = self.get_daily_recommendation()
        today = datetime.now().strftime("%Y-%m-%d")
        weekday = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][datetime.now().weekday()]
        
        message = [
            f"🎵 **每日音乐推荐** - {today} ({weekday})\n",
            f"{'='*45}\n",
            "",
            f"🌟 **今日推荐:**",
            self.format_song(recommendations["daily"]),
            "",
            f"💭 **心情推荐 ({self.mood_options.get(self.config.get('default_mood', 'happy'), '开心')}):**",
            self.format_song(recommendations["mood_recommendation"]),
            "",
            f"{'='*45}\n",
            f"🎯 **热门单曲 (Top 5):**\n"
        ]
        
        # 热门单曲
        top_tracks = self.get_top_tracks()
        for i, song in enumerate(top_tracks, 1):
            message.append(self.format_song(song, i))
            message.append("")
        
        # 分类推荐
        message.append(f"{'='*45}\n")
        message.append(f"🎸 **按风格探索:**\n")
        
        genres = ["pop", "rock", "classical", "electronic", "folk"]
        genre_names = {"pop": "流行", "rock": "摇滚", "classical": "古典", "electronic": "电子", "folk": "民谣"}
        
        for genre in genres:
            count = len([s for s in self.songs if s.get("genre") == genre])
            message.append(f"   🎵 {genre_names.get(genre, genre)}: {count} 首")
        
        message.append("")
        message.append("#音乐 #每日推荐 #好歌分享")
        
        return "\n".join(message)
    
    def format_recommendation_message(self, mood: str = None, genre: str = None) -> str:
        """格式化推荐消息"""
        emoji_map = {
            "happy": "😊",
            "sad": "😢",
            "relaxed": "😌",
            "energetic": "💪",
            "focused": "🎯",
            "sleepy": "😴"
        }
        
        mood_name = self.mood_options.get(mood, mood) if mood else "随机"
        mood_emoji = emoji_map.get(mood, "🎵")
        
        message = [
            f"{mood_emoji} **音乐推荐** - 心情: {mood_name}\n",
            f"{'='*45}\n"
        ]
        
        songs = self.recommend(mood=mood, genre=genre, count=5)
        
        for i, song in enumerate(songs, 1):
            message.append(self.format_song(song, i))
            message.append("")
        
        return "\n".join(message)


def get_tenant_access_token(app_id, app_secret):
    url = "https://open.larksuite.com/open-apis/auth/v3/tenant_access_token/internal"
    resp = requests.post(url, json={"app_id": app_id, "app_secret": app_secret})
    result = resp.json()
    return result.get("tenant_access_token") if result.get("code") == 0 else None


def send_to_feishu(token, receiver_id, content):
    url = "https://open.larksuite.com/open-apis/im/v1/messages"
    params = {"receive_id_type": "open_id"}
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    data = {
        "receive_id": receiver_id,
        "msg_type": "text",
        "content": json.dumps({"text": content})
    }
    resp = requests.post(url, params=params, headers=headers, json=data)
    return resp.json().get("code") == 0


def main():
    import sys
    
    recommender = MusicRecommender()
    
    if len(sys.argv) > 1:
        # 心情推荐
        if sys.argv[1] == "--mood" and len(sys.argv) > 2:
            mood = sys.argv[2]
            genre = sys.argv[3] if len(sys.argv) > 3 else None
            print(f"\n{recommender.format_recommendation_message(mood, genre)}")
            return
        
        # 风格推荐
        elif sys.argv[1] == "--genre" and len(sys.argv) > 2:
            genre = sys.argv[2]
            print(f"\n{recommender.format_recommendation_message(genre=genre)}")
            return
        
        # 每日推荐
        elif sys.argv[1] == "--daily":
            print(f"\n{recommender.format_daily_message()}")
            return
        
        # 发送到飞书
        elif sys.argv[1] == "--send":
            content = recommender.format_daily_message()
            
            app_config = load_openclaw_config()
            app_id = app_config.get("channels", {}).get("feishu", {}).get("appId")
            app_secret = load_secret()
            
            if app_id and app_secret:
                token = get_tenant_access_token(app_id, app_secret)
                if token:
                    if send_to_feishu(token, RECEIVER_ID, content):
                        print("\n✅ 已发送至飞书！")
                        return
            print("\n❌ 发送失败或未配置")
            return
    
    # 默认每日推荐
    print(f"\n{'='*50}")
    print(f"🎵 音乐推荐 - {datetime.now().strftime('%Y-%m-%d')}")
    print(f"{'='*50}\n")
    print(recommender.format_daily_message())


if __name__ == "__main__":
    main()
