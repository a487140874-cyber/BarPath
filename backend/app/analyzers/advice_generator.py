from __future__ import annotations


class AdviceGenerator:
    def build(self, issue_messages: list[str], suggestions: list[str]) -> list[str]:
        merged: list[str] = []
        for text in suggestions:
            if text not in merged:
                merged.append(text)
        if not merged and not issue_messages:
            merged.append("当前 MVP 未发现明显规则问题，但建议结合原视频和叠加轨迹继续人工复核。")
        return merged
