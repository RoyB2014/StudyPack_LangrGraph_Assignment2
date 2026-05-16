# Study Notes Generator - Learn LangGraph Step by Step
This agent will take a User's choice on a topic of study and runs it through multi-node LangGraph
pipeline to generate Beginner or Advanced Study Packs
      START
        |
understand_Study_Topic
      |
      +--> explain_core_concepts ----+ (Explain key concepts.)
      +--> generate_examples --+--> (Provide examples or analogies)
      +--> create_quiz_questions -----+  (Create practice questions)   
                                                |
                                          Decide_StudyPack_Type
                                                |              |
                                          conditional
                                      /              \
                              beginner_pack     advanced_Pack
                                      |               |
                              create_beginner_pack    create_advanced_pack
                                      |               |             
                                     END             END

# Nodes used in the project                                    

| Node |                        | Role |

| understand_Study_Topic => Takes input from user to understand the preferred Study Topic
| explain_core_concepts =>  Explain Key concepts based on the topic provided
| generate_examples =>      Provide examples or analogies on the core concepts
| create_quiz_questions =>  Create Practice questions based on the topic provided
| Decide_StudyPack_Type =>  Based on the above 3 inputs, decide on the Study pack to be generated
| beginner_pack  =>  Creates a beginner study pack for the user 
| advanced_pack  =>  Creates a beginner study pack for the user 

## LangGraph Concepts Covered

Pydantic State => UserTopic class holds all data flowing through the graph
Parallel Nodes => 3 specialist nodes run at the same time from START
Fan_in => All 3 nodes feed into Decide_StudyPack_Type
Conditional Edges => Routes to beginner pack or advanced pack based on decision
StateGraph => Wires all nodes and edges together
Final output | `beginner_pack` or `advanced_pack` |
Message accumulation | `messages: Annotated[list, operator.add]` 
---

## Project Files

```text
StudyNotes_Generator_LG.py   Main LangGraph project
architecture.md              Architecture explanation
architecture.drawio          Diagram source file
requirements.txt             Python dependencies
.env.example                 Example environment file
.gitignore                   Ignored local files
```

## Setup

### 1. Create and activate a virtual environment

python -m venv venv
venv\Scripts\activate
```

On macOS/Linux:

```bash
python -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure your OpenAI API key

On Windows PowerShell:

```powershell
copy .env.example .env
```

On macOS/Linux or Git Bash:

```bash
cp .env.example .env
```

Edit `.env` and add your API key:

Never commit your real `.env` file.

### 4. Run the project

```powershell
python StudyNotes_Generator_LG.py
```

If you are using macOS/Linux, use the same command in your shell:

```bash
python StudyNotes_Generator_LG.py
```

---

## Expected Flow

Example:

Your topic idea: > I want to learn about Earthquakes

The graph will run all 3 specialist nodes in parallel, decide on study pack type, then print your study pack - beginner or advanced pack.

## Key Takeaways

1. State holds the data that travels through the graph.
2. Nodes are normal Python functions that read state and return updates.
3. Parallel execution happens when one node connects to multiple next nodes.
4. Fan-in happens when multiple nodes connect into one later node.
5. Conditional edges let the graph choose the next path at runtime.

⚠️ Important
Never commit your .env file. It is listed in .gitignore. Only .env.example with a placeholder goes to GitHub.