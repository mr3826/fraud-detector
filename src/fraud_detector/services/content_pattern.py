"""
Content Pattern Service - detects fraudulent patterns in user-generated content.
"""

from typing import Dict, Any
import re


class ContentPatternService:
    """
    Analyzes content patterns to detect fraud indicators.
    Looks for spam, manipulation, and other content-based fraud signals.
    """

    def analyze(self, user_id: str, user_data: Dict[str, Any]) -> float:
        """
        Analyze user content for fraud patterns.

        Args:
            user_id: User identifier
            user_data: User content and activity data

        Returns:
            Content fraud score (0.0 - 1.0)
        """
        scores = []

        # Analyze content diversity
        diversity_score = self._analyze_content_diversity(user_data)
        scores.append(diversity_score)

        # Analyze spam patterns
        spam_score = self._analyze_spam_patterns(user_data)
        scores.append(spam_score)

        # Analyze engagement patterns
        engagement_score = self._analyze_engagement_patterns(user_data)
        scores.append(engagement_score)

        # Analyze text quality
        quality_score = self._analyze_text_quality(user_data)
        scores.append(quality_score)

        return sum(scores) / len(scores) if scores else 0.0

    def _analyze_content_diversity(self, user_data: Dict[str, Any]) -> float:
        """Check if user content is suspiciously repetitive."""
        contents = user_data.get("recent_contents", [])
        if len(contents) < 3:
            return 0.0

        # Extract text content
        texts = [c.get("text", "") for c in contents[-10:]]
        texts = [t for t in texts if t]

        if len(texts) < 3:
            return 0.0

        # Calculate similarity
        identical_count = 0
        for i in range(len(texts) - 1):
            if texts[i].lower() == texts[i + 1].lower():
                identical_count += 1

        repetition_ratio = identical_count / len(texts)

        # Suspicious if >30% identical consecutive content
        if repetition_ratio > 0.3:
            return 0.7

        # Suspicious if >50% similar content overall
        unique_contents = len(set(t.lower() for t in texts))
        if unique_contents < len(texts) * 0.5:
            return 0.4

        return 0.0

    def _analyze_spam_patterns(self, user_data: Dict[str, Any]) -> float:
        """Detect spam patterns in user content."""
        contents = user_data.get("recent_contents", [])
        spam_score = 0.0

        for content in contents[-20:]:  # Analyze last 20 contents
            text = content.get("text", "")

            # Check for URL spam
            urls = re.findall(r"https?://\S+", text)
            if len(urls) > len(text) / 50:  # Too many URLs
                spam_score += 0.2
                break

            # Check for repeated words/characters
            words = text.split()
            if len(words) > 0:
                word_freq = {}
                for word in words:
                    word_freq[word] = word_freq.get(word, 0) + 1

                max_freq = max(word_freq.values()) if word_freq else 0
                if max_freq > len(words) * 0.3:  # One word >30% of content
                    spam_score += 0.2

            # Check for hashtag spam
            hashtags = text.count("#")
            if hashtags > 5:
                spam_score += 0.15

            # Check for mention spam
            mentions = text.count("@")
            if mentions > 10:
                spam_score += 0.15

        return min(1.0, spam_score)

    def _analyze_engagement_patterns(self, user_data: Dict[str, Any]) -> float:
        """Detect suspicious engagement patterns."""
        contents = user_data.get("recent_contents", [])
        if not contents:
            return 0.0

        score = 0.0

        for content in contents[-20:]:
            likes = content.get("likes_count", 0)
            shares = content.get("shares_count", 0)
            comments = content.get("comments_count", 0)
            views = content.get("views_count", 1)

            # Check for fake engagement (high ratio of engagement to views)
            if views > 0:
                engagement_ratio = (likes + shares + comments) / views

                # Suspicious if >50% engagement ratio
                if engagement_ratio > 0.5:
                    score += 0.25

            # Check for suspicious share patterns
            if shares > likes / 2:  # Shares > half of likes
                score += 0.15

        return min(1.0, score)

    def _analyze_text_quality(self, user_data: Dict[str, Any]) -> float:
        """Analyze quality of user-generated text."""
        contents = user_data.get("recent_contents", [])
        if not contents:
            return 0.0

        score = 0.0
        low_quality_count = 0

        for content in contents[-20:]:
            text = content.get("text", "")

            # Check for very short content (likely spam)
            if len(text) < 5:
                low_quality_count += 1
                score += 0.15
                continue

            # Check for excessive capitalization
            caps_ratio = sum(1 for c in text if c.isupper()) / len(text) if text else 0
            if caps_ratio > 0.5:
                score += 0.1

            # Check for excessive special characters
            special_chars = sum(1 for c in text if not c.isalnum() and c != " ")
            if special_chars / len(text) > 0.3:
                score += 0.15

        # If most content is low quality
        if low_quality_count > len(contents[-20:]) * 0.5:
            score += 0.3

        return min(1.0, score)
