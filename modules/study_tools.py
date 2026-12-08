
def generate_study_content(client, task, context):

    prompt = f"""
You are an educational AI assistant.

Create the requested study material using ONLY
the supplied document content.

TASK: {task}

DOCUMENT CONTENT:
{context}

Instructions:
- Use simple and clear English.
- Keep the information accurate.
- Do not invent facts.
- Organize the response with headings and bullet points.
- Do not output HTML tags such as <br>.
- Use Markdown formatting.
- Include source filenames and page numbers where possible.

For quizzes:
- Create 10 multiple-choice questions.
- Give four options for each question.
- Show the correct answer and a short explanation.

For flashcards:
- Create 10 cards.
- Each card must have a question and an answer.

For study guides:
- Include important topics, definitions and key points.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3
    )

    return response.choices[0].message.content
