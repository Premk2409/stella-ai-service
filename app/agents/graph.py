from typing import TypedDict, Annotated, List, Dict, Any, Literal
from langgraph.graph import StateGraph, START, END
from app.agents.interviewer_agent import InterviewerAgent
from app.agents.question_generator_agent import QuestionGeneratorAgent
from app.agents.evaluator_agent import EvaluatorAgent

class AgentState(TypedDict):
    session_id: int
    candidate_id: int
    experience_level: str
    skills: List[str]
    history: List[tuple]
    candidate_answer: str
    interviewer_question: str
    next_question: str
    evaluation_result: Dict[str, Any]
    difficulty: str
    turn_count: int

# Initialize agents
interviewer = InterviewerAgent()
question_generator = QuestionGeneratorAgent()
evaluator = EvaluatorAgent()

# Define nodes
async def resume_analyzer_node(state: AgentState) -> Dict[str, Any]:
    # Extract skills/exp from resume
    return {"skills": ["Python", "FastAPI"], "experience_level": "Mid", "turn_count": 0}

async def interview_planner_node(state: AgentState) -> Dict[str, Any]:
    # Formulate plan
    return {"difficulty": "medium"}

async def question_generator_node(state: AgentState) -> Dict[str, Any]:
    res = await question_generator.run(state)
    return {"next_question": res["next_question"], "interviewer_question": res["next_question"]}

async def candidate_response_node(state: AgentState) -> Dict[str, Any]:
    # A placeholder node where graph halts or resumes with websocket inputs
    return {}

async def evaluator_node(state: AgentState) -> Dict[str, Any]:
    res = await evaluator.run(state)
    return {"evaluation_result": res["evaluation_result"]}

async def difficulty_adjustment_node(state: AgentState) -> Dict[str, Any]:
    eval_res = state.get("evaluation_result", {})
    score = eval_res.get("technical_score", 80)
    
    current_difficulty = state.get("difficulty", "medium")
    next_diff = current_difficulty
    if score > 85:
        next_diff = "hard"
    elif score < 60:
        next_diff = "easy"
        
    return {"difficulty": next_diff, "turn_count": state.get("turn_count", 0) + 1}

def should_continue(state: AgentState) -> Literal["question_generator", "end"]:
    # End after 5 questions/turns
    if state.get("turn_count", 0) >= 5:
        return "end"
    return "question_generator"

# Build StateGraph
workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("resume_analyzer", resume_analyzer_node)
workflow.add_node("interview_planner", interview_planner_node)
workflow.add_node("question_generator", question_generator_node)
workflow.add_node("candidate_response", candidate_response_node)
workflow.add_node("evaluator", evaluator_node)
workflow.add_node("difficulty_adjustment", difficulty_adjustment_node)

# Set Entry & Edges
workflow.add_edge(START, "resume_analyzer")
workflow.add_edge("resume_analyzer", "interview_planner")
workflow.add_edge("interview_planner", "question_generator")
workflow.add_edge("question_generator", "candidate_response")
workflow.add_edge("candidate_response", "evaluator")
workflow.add_edge("evaluator", "difficulty_adjustment")

# Conditional Routing
workflow.add_conditional_edges(
    "difficulty_adjustment",
    should_continue,
    {
        "question_generator": "question_generator",
        "end": END
    }
)

# Compile graph
interview_graph = workflow.compile()
