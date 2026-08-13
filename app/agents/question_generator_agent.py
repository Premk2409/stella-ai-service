from typing import Dict, Any

class QuestionGeneratorAgent:
    def __init__(self):
        pass

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Agent node that dynamically generates technical interview questions.
        """
        experience = state.get("experience_level", "Mid")
        skills = state.get("skills", ["Python"])
        
        # Simple dynamic generation based on state details
        next_question = f"Since you have experience with {skills[0]}, can you describe your favorite feature in it?"
        
        return {
            "next_question": next_question,
            "difficulty": "medium"
        }
