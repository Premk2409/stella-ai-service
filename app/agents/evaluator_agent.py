from typing import Dict, Any

class EvaluatorAgent:
    def __init__(self):
        pass

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Agent node that evaluates candidate's technical and communication aspects of answers.
        """
        candidate_answer = state.get("candidate_answer", "")
        
        # Run mock evaluation based on response length or content
        technical_score = 75 if len(candidate_answer) < 30 else 90
        communication_score = 80 if len(candidate_answer) < 30 else 95
        
        return {
            "evaluation_result": {
                "technical_score": technical_score,
                "communication_score": communication_score,
                "feedback": "Clear explanation with strong architectural terminology."
            }
        }
