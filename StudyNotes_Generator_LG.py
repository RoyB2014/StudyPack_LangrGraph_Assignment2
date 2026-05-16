import sys
import operator
import json
from typing import Annotated

from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END

sys.stdout.reconfigure(encoding="utf-8")
load_dotenv()


class UserTopic(BaseModel):
    study_topic: str = ""
    core_concepts: str = ""
    topic_examples: str = ""
    quiz_questions: str = ""
    needs_advanced_pack: bool = False
    decision_reason: str = ""
    final_pack: str = ""
    messages: Annotated[list, operator.add] = []


llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.8)


def explain_core_concepts(state: UserTopic) -> dict:
    response = llm.invoke(
        f"You are a creative study notes generator. "
        f"The user has this topic idea: '{state.study_topic}'. "
        f"Explain the core concepts in a way that is easy to understand and remember. "
        f"For each core concept, also include a link to a helpful resource for further learning. "
        f"Keep the content in a easy-to-read format."
    )
    return {
        "core_concepts": response.content,
        "messages": [f"[explain_core_concepts] Done"]
    }


def generate_examples(state: UserTopic) -> dict:
    response = llm.invoke(
        f"You are a skilled study notes guide. "
        f"The user has this study idea: '{state.study_topic}'. "
        f"For each core concept generated in: '{state.core_concepts}', "
        f"create a clear and concise example that illustrates the concept in action. "
        f"Include real-world applications or analogies or characters to make the ideas more relatable. "
        f"Keep each part to 3-5 sentences."
    )
    return {
        "topic_examples": response.content,
        "messages": [f"[generate_examples] Done"]
    }


def create_quiz_questions(state: UserTopic) -> dict:
    response = llm.invoke(
        f"You are a knowledgeable quiz creator. "
        f"The user has this study idea: '{state.study_topic}'. "
        f"Based on the core concepts and examples generated, "
        f"create 5 multiple-choice quiz questions that test understanding. "
        f"Include a clear explanation for each correct answer. "
        f"Keep the questions focused and relevant."
    )
    return {
        "quiz_questions": response.content,
        "messages": [f"[create_quiz_questions] Done"]
    }


def decide_studypack_type(state: UserTopic) -> dict:
    response = llm.invoke(
        f"You are a study notes editor. The user's idea is: '{state.study_topic}'.\n\n"
        f"Here is what the specialists have created:\n\n"
        f"CORE CONCEPTS:\n{state.core_concepts}\n\n"
        f"EXAMPLES:\n{state.topic_examples}\n\n"
        f"QUIZ QUESTIONS:\n{state.quiz_questions}\n\n"
        f"Decide: does this study idea have enough complexity for an ADVANCED study pack "
        f"(700-900 words, rich detail, multiple sections) "
        f"or is a BEGINNER study pack better (400-500 words, focused, section wise)?\n\n"
        f"Reply STRICTLY in this JSON format (no other text):\n"
        f'{{"needs_advanced_pack": true/false, "reason": "one sentence explanation"}}'
    )
    try:
        result = json.loads(response.content)
        needs_advanced = result["needs_advanced_pack"]
        reason = result["reason"]
    except (json.JSONDecodeError, KeyError):
        needs_advanced = False
        reason = "Could not parse decision, defaulting to beginner pack."

    return {
        "needs_advanced_pack": needs_advanced,
        "decision_reason": reason,
        "messages": [f"[decide_studypack_type] advanced={needs_advanced} reason='{reason}'"]
    }

def beginner_pack(state: UserTopic) -> dict:
    response = llm.invoke(
        f"You are a talented study notes creator. "
        f"Write a beginner-friendly study pack (400-500 words) based on these elements:\n\n"
        f"STUDY IDEA: {state.study_topic}\n"
        f"CORE CONCEPTS: {state.core_concepts}\n"
        f"EXAMPLES: {state.topic_examples}\n"
        f"QUIZ QUESTIONS: {state.quiz_questions}\n\n"
        f"Give the study pack a compelling title on the first line. "
        f"Write in third-person past tense. "
        f"Keep it focused on a single powerful concept. "
        f"Organize the content into clear sections with headings. "
        f"Use simple language and relatable examples. "
        f"End with a memorable closing line."
    )
    return {
        "final_pack": f"BEGINNER STUDY PACK (400-500 words)\n{'='*45}\n{response.content}",
        "messages": [f"[beginner_pack] Done"]
    }


def advanced_pack(state: UserTopic) -> dict:
    response = llm.invoke(
        f"You are a talented study notes creator. "
        f"Write an advanced study pack (700-900 words) based on these elements:\n\n"
        f"STUDY IDEA: {state.study_topic}\n"
        f"CORE CONCEPTS: {state.core_concepts}\n"
        f"EXAMPLES: {state.topic_examples}\n"
        f"QUIZ QUESTIONS: {state.quiz_questions}\n\n"
        f"Give the study pack a compelling title on the first line. "
        f"Write in third-person past tense. "
        f"Include multiple sections that follow the beginning, middle, and ending. "
        f"Use vivid sensory language and dialogue. "
        f"End with a satisfying and memorable conclusion."
    )
    return {
        "final_pack": f"ADVANCED STUDY PACK (700-900 words)\n{'='*45}\n{response.content}",
        "messages": [f"[advanced_pack] Done"]
    }


def route_after_decision(state: UserTopic) -> str:
    if state.needs_advanced_pack:
        return "advanced"
    else:
        return "beginner"


graph = StateGraph(UserTopic)

graph.add_node("explain_core_concepts", explain_core_concepts)
graph.add_node("generate_examples", generate_examples)
graph.add_node("create_quiz_questions", create_quiz_questions)
graph.add_node("decide_studypack_type", decide_studypack_type)
graph.add_node("beginner_pack", beginner_pack)
graph.add_node("advanced_pack", advanced_pack)

graph.add_edge(START, "explain_core_concepts")
graph.add_edge(START, "generate_examples")
graph.add_edge(START, "create_quiz_questions")

graph.add_edge("explain_core_concepts", "decide_studypack_type")
graph.add_edge("generate_examples", "decide_studypack_type")
graph.add_edge("create_quiz_questions", "decide_studypack_type")

graph.add_conditional_edges(
    "decide_studypack_type",
    route_after_decision,
    {
        "beginner": "beginner_pack",
        "advanced": "advanced_pack",
    }
)

graph.add_edge("beginner_pack", END)
graph.add_edge("advanced_pack", END)

app = graph.compile()


def run_study_graph(study_topic: str):
    print("=" * 55)
    print("  STUDY NOTES GENERATOR")
    print(f"  Your topic: \"{study_topic}\"")
    print("=" * 55)

    result = app.invoke({
        "study_topic": study_topic,
        "messages": [],
    })

    print("\n" + "=" * 55)
    print("  YOUR STUDY NOTES")
    print("=" * 55)
    print(f"\n{result['final_pack']}")

    print("\n" + "-" * 55)
    print("  NODE LOG")
    print("-" * 55)
    for msg in result["messages"]:
        print(f"  {msg}")

    return result


if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("  STUDY NOTES GENERATOR")
    print("  Powered by LangGraph + OpenAI")
    print("=" * 55)
    print("\n  Give me a study topic and I'll create notes for you.")
    print("  Type 'quit' to exit.\n")

    while True:
        study_topic = input("  Your study topic: > ").strip()

        if study_topic.lower() in ("quit", "exit", "q"):
            print("\n  Happy studying! Goodbye!\n")
            break

        if not study_topic:
            continue

        run_study_graph(study_topic)
        print("\n")
