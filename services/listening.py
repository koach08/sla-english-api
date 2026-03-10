"""
Listening ビジネスロジック
==========================
元リポジトリ utils/listening.py から Streamlit 非依存部分を移植
"""

import json
from typing import Optional

# 話者用の声の設定
VOICES = {
    "A": "nova",
    "B": "echo",
    "C": "shimmer",
    "D": "onyx",
    "narrator": "alloy",
    "default": "alloy",
}

# デモ用音声スクリプト（元リポジトリ DEMO_LISTENING をそのまま移植）
DEMO_LISTENING = {
    "intro_conversation": {
        "title": "Meeting a New Classmate",
        "level": "A2",
        "category": "Daily Conversation",
        "duration": "1:30",
        "speakers": {"A": "Yuki (female)", "B": "Sarah (female)"},
        "script": (
            "A: Hi! Is this seat taken?\n"
            "B: No, go ahead. Are you in this class too?\n"
            "A: Yes, I just transferred here. My name is Yuki.\n"
            "B: Nice to meet you, Yuki. I'm Sarah. Where did you transfer from?\n"
            "A: I was studying in Osaka, but my family moved here last month.\n"
            "B: Oh, that must be a big change. How do you like it so far?\n"
            "A: It's different, but everyone has been really friendly. "
            "I'm still getting used to the campus though.\n"
            "B: I can show you around after class if you want. "
            "The library is a bit hard to find.\n"
            "A: That would be great! Thank you so much.\n"
            "B: No problem. By the way, do you have the textbook for this class?\n"
            "A: Not yet. Is there a bookstore nearby?\n"
            "B: Yes, there's one right next to the cafeteria. I can take you there too.\n"
            "A: You're so helpful. I really appreciate it."
        ),
        "questions": [
            {
                "question": "Where did Yuki transfer from?",
                "options": ["Tokyo", "Osaka", "Kyoto", "Nagoya"],
                "correct": "Osaka",
            },
            {
                "question": "What does Sarah offer to show Yuki?",
                "options": ["The classroom", "The campus", "The city", "Her notes"],
                "correct": "The campus",
            },
            {
                "question": "Where is the bookstore located?",
                "options": [
                    "Next to the library",
                    "Next to the cafeteria",
                    "Near the station",
                    "In the main building",
                ],
                "correct": "Next to the cafeteria",
            },
        ],
    },
    "news_report": {
        "title": "Tech Industry News",
        "level": "B1",
        "category": "News",
        "duration": "2:00",
        "speakers": {"narrator": "News Anchor"},
        "script": (
            "Good evening. Here are today's top stories in technology.\n"
            "A major smartphone company announced today that it will be releasing "
            "its newest model next month. The new phone features an improved camera "
            "system and longer battery life. Industry experts predict strong sales, "
            "especially in Asian markets.\n"
            "In other news, a study released today shows that more people are working "
            "remotely than ever before. According to the research, about 40 percent "
            "of employees now work from home at least part of the time. This trend "
            "is expected to continue even as pandemic restrictions ease.\n"
            "Finally, a new social media platform has gained 10 million users in just "
            "two weeks since its launch. The app focuses on short video content and "
            "has become particularly popular among teenagers. Some parents and educators "
            "have expressed concerns about screen time, but the company says it is "
            "implementing features to promote healthy usage.\n"
            "That's all for today's tech news. Stay tuned for weather and sports "
            "after the break."
        ),
        "questions": [
            {
                "question": "What features does the new smartphone have?",
                "options": [
                    "Larger screen and better speakers",
                    "Improved camera and longer battery",
                    "Faster processor and more storage",
                    "Better display and wireless charging",
                ],
                "correct": "Improved camera and longer battery",
            },
            {
                "question": "What percentage of employees work from home at least part-time?",
                "options": ["20 percent", "30 percent", "40 percent", "50 percent"],
                "correct": "40 percent",
            },
            {
                "question": "How many users did the new social media app gain?",
                "options": ["1 million", "5 million", "10 million", "20 million"],
                "correct": "10 million",
            },
        ],
    },
    "lecture_excerpt": {
        "title": "Introduction to Psychology",
        "level": "B2",
        "category": "Academic",
        "duration": "2:30",
        "speakers": {"narrator": "Professor"},
        "script": (
            "Today, we're going to begin our discussion of memory. Memory is one of "
            "the most fascinating aspects of human cognition, and understanding how it "
            "works has important implications for education, therapy, and everyday life.\n"
            "Psychologists generally divide memory into three main types. First, there's "
            "sensory memory, which holds information from our senses for a very brief "
            "period, usually less than a second. Think of it as a quick snapshot of what "
            "you're experiencing right now.\n"
            "Second, we have short-term memory, also called working memory. This is where "
            "we hold information we're currently thinking about. It has limited capacity, "
            "typically around seven items, and information here lasts only about 20 to 30 "
            "seconds without rehearsal.\n"
            "Finally, there's long-term memory, which can store vast amounts of information "
            "for extended periods, potentially a lifetime. The process of moving information "
            "from short-term to long-term memory is called consolidation, and it's influenced "
            "by factors like repetition, emotional significance, and sleep.\n"
            "For next class, I'd like you to read chapter three, which discusses the "
            "biological basis of memory. We'll explore how memories are actually formed "
            "in the brain."
        ),
        "questions": [
            {
                "question": "How long does sensory memory typically last?",
                "options": [
                    "Less than a second",
                    "About 10 seconds",
                    "About 30 seconds",
                    "Several minutes",
                ],
                "correct": "Less than a second",
            },
            {
                "question": "What is the typical capacity of short-term memory?",
                "options": ["Three items", "Five items", "Seven items", "Ten items"],
                "correct": "Seven items",
            },
            {
                "question": "What is the process called when information moves to long-term memory?",
                "options": ["Encoding", "Consolidation", "Retrieval", "Recognition"],
                "correct": "Consolidation",
            },
        ],
    },
    "job_interview": {
        "title": "Job Interview Practice",
        "level": "B1",
        "category": "Business",
        "duration": "2:00",
        "speakers": {"A": "Interviewer (male)", "B": "Candidate (female)"},
        "script": (
            "A: Good morning. Please have a seat. Thank you for coming in today.\n"
            "B: Good morning. Thank you for having me.\n"
            "A: So, I've looked at your resume. Can you tell me a little about yourself?\n"
            "B: Of course. I recently graduated from university with a degree in business "
            "administration. During my studies, I completed two internships at marketing "
            "companies.\n"
            "A: That's great. What interested you about this position?\n"
            "B: I've always admired your company's innovative approach to digital marketing. "
            "I believe my skills in social media management would be a good fit for your team.\n"
            "A: Can you give me an example of a project you're proud of?\n"
            "B: Yes. During my internship, I managed a social media campaign that increased "
            "our client's followers by 30 percent in just two months.\n"
            "A: Impressive. Where do you see yourself in five years?\n"
            "B: I hope to grow within the company and eventually lead my own marketing team.\n"
            "A: Do you have any questions for me?\n"
            "B: Yes, I'd like to know more about the team I would be working with."
        ),
        "questions": [
            {
                "question": "What did the candidate study at university?",
                "options": [
                    "Marketing",
                    "Business administration",
                    "Computer science",
                    "Communications",
                ],
                "correct": "Business administration",
            },
            {
                "question": "What was the result of the candidate's social media campaign?",
                "options": [
                    "10% increase in followers",
                    "20% increase in followers",
                    "30% increase in followers",
                    "50% increase in followers",
                ],
                "correct": "30% increase in followers",
            },
            {
                "question": "What does the candidate hope to do in five years?",
                "options": [
                    "Start their own company",
                    "Lead a marketing team",
                    "Move to another country",
                    "Get an MBA",
                ],
                "correct": "Lead a marketing team",
            },
        ],
    },
}


def parse_dialogue(script: str) -> list[dict]:
    """会話スクリプトを話者ごとに分割する

    "A: Hello" → [{"speaker": "A", "text": "Hello"}]
    ナレーション行 → [{"speaker": "narrator", "text": "..."}]
    """
    lines = script.strip().split("\n")
    parsed = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if len(line) > 2 and line[1] == ":":
            speaker = line[0].upper()
            text = line[2:].strip()
            parsed.append({"speaker": speaker, "text": text})
        else:
            parsed.append({"speaker": "narrator", "text": line})
    return parsed


def get_voice_for_speaker(speaker: str, speaker_info: Optional[str] = None) -> str:
    """話者に適した声を選択する"""
    if speaker_info:
        info_lower = speaker_info.lower()
        if any(w in info_lower for w in ("female", "woman", "girl")):
            return "nova" if speaker in ("A", "C") else "shimmer"
        if any(w in info_lower for w in ("male", "man", "boy")):
            return "echo" if speaker in ("A", "C") else "onyx"
    default_mapping = {
        "A": "nova",
        "B": "echo",
        "C": "shimmer",
        "D": "onyx",
        "narrator": "alloy",
    }
    return default_mapping.get(speaker, "alloy")
