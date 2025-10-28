import json
import random
from datetime import datetime
from gemini_client import gemini_client

def generate_questions(resume_data, jd_data, difficulty_level="mixed", num_questions=8):
    """
    Generate diverse, intelligent interview questions based on resume and job description
    """
    try:
        # Extract comprehensive information
        skills = resume_data.get('skills', [])
        experience = resume_data.get('experience', [])
        projects = resume_data.get('projects', [])
        education = resume_data.get('education', [])
        
        position = jd_data.get('position', 'Software Engineer')
        jd_skills = jd_data.get('skills', [])
        responsibilities = jd_data.get('responsibilities', [])
        qualifications = jd_data.get('qualifications', [])

        prompt = f"""
You are an expert technical interviewer and HR professional. Generate a comprehensive set of interview questions.

CANDIDATE PROFILE:
Skills: {skills}
Experience: {experience}
Projects: {projects}
Education: {education}

JOB DETAILS:
Position: {position}
Required Skills: {jd_skills}
Responsibilities: {responsibilities}
Qualifications: {qualifications}

Generate {num_questions} diverse interview questions covering these categories:

1. BEHAVIORAL QUESTIONS (2-3 questions)
- Leadership and teamwork scenarios
- Problem-solving situations
- Career motivation and goals

2. TECHNICAL QUESTIONS (3-4 questions)
- Specific to skills mentioned in resume and job description
- Practical problem-solving scenarios
- System design or architecture (if applicable)

3. SITUATIONAL QUESTIONS (2-3 questions)
- Job-specific scenarios based on responsibilities
- Conflict resolution
- Priority management

IMPORTANT REQUIREMENTS:
- Questions should be specific to the candidate's background
- Include follow-up probes for deeper insights
- Mix of easy, medium, and challenging questions
- Relevant to the target role and industry
- Include both theoretical and practical aspects

Return ONLY a JSON object with this structure:
{{
    "questions": [
        {{
            "id": 1,
            "category": "behavioral/technical/situational",
            "difficulty": "easy/medium/hard",
            "question": "The main question text",
            "follow_up": "Follow-up question or probe",
            "key_points": ["point1", "point2", "point3"],
            "evaluation_criteria": "What to look for in the answer"
        }}
    ]
}}

Generate unique, thoughtful questions that will reveal the candidate's true capabilities:
"""

        print(f"Generating {num_questions} interview questions...")
        response = gemini_client.generate_text(prompt, max_tokens=2000)
        
        # Clean response
        response = response.strip()
        if response.startswith('```json'):
            response = response[7:]
        if response.endswith('```'):
            response = response[:-3]
        response = response.strip()

        try:
            questions_data = json.loads(response)
            questions_list = questions_data.get('questions', [])
            
            # If we got structured questions, extract just the question text for backward compatibility
            if questions_list and isinstance(questions_list[0], dict):
                simple_questions = []
                detailed_questions = []
                
                for q in questions_list:
                    simple_questions.append(q.get('question', ''))
                    detailed_questions.append(q)
                
                # Save detailed questions for advanced features
                _save_detailed_questions(detailed_questions, position)
                
                return simple_questions
            else:
                return questions_list
                
        except json.JSONDecodeError:
            print("Failed to parse structured questions, falling back to simple format")
            return _generate_fallback_questions(resume_data, jd_data, num_questions)

    except Exception as e:
        print(f"Error generating questions: {str(e)}")
        return _generate_fallback_questions(resume_data, jd_data, num_questions)

def generate_adaptive_question(previous_answers, current_question_index, resume_data, jd_data):
    """
    Generate next question based on previous answers (adaptive interviewing)
    """
    try:
        if not previous_answers:
            return generate_questions(resume_data, jd_data, num_questions=1)[0]
        
        last_answer = previous_answers[-1] if previous_answers else ""
        skills = resume_data.get('skills', [])
        position = jd_data.get('position', 'the role')

        prompt = f"""
You are conducting an adaptive interview. Based on the candidate's previous answer, generate the next most relevant question.

CANDIDATE'S SKILLS: {skills}
TARGET POSITION: {position}
QUESTION NUMBER: {current_question_index + 1}

PREVIOUS ANSWER: "{last_answer}"

Based on their response, generate a follow-up question that:
- Digs deeper into their mentioned experience
- Explores areas that need clarification
- Tests related technical or behavioral aspects
- Maintains interview flow and engagement

Provide only the question text, make it natural and conversational:
"""

        adaptive_question = gemini_client.generate_text(prompt, max_tokens=300)
        return adaptive_question.strip()

    except Exception as e:
        print(f"Error generating adaptive question: {str(e)}")
        fallback_questions = [
            "Can you describe a challenging project you worked on recently?",
            "How do you stay updated with the latest technologies in your field?",
            "Tell me about a time when you had to work with a difficult team member.",
            "What interests you most about this position?"
        ]
        return fallback_questions[current_question_index % len(fallback_questions)]

def generate_domain_specific_questions(domain, experience_level, num_questions=5):
    """
    Generate questions specific to a domain (e.g., Frontend, Backend, DevOps, Data Science)
    """
    try:
        domain_prompts = {
            "frontend": "React, Vue, Angular, JavaScript, CSS, HTML, responsive design, user experience",
            "backend": "APIs, databases, server architecture, microservices, system design, performance optimization",
            "fullstack": "both frontend and backend development, system integration, database design",
            "devops": "CI/CD, containerization, cloud services, monitoring, infrastructure as code",
            "data_science": "machine learning, data analysis, Python, R, statistics, data visualization",
            "mobile": "iOS, Android, React Native, Flutter, mobile app development",
            "ai_ml": "artificial intelligence, machine learning, deep learning, neural networks, NLP"
        }
        
        domain_skills = domain_prompts.get(domain.lower(), "general software development")
        
        prompt = f"""
Generate {num_questions} {experience_level} level interview questions specifically for {domain} development.

Focus on: {domain_skills}
Experience Level: {experience_level}

Questions should cover:
- Technical concepts and best practices
- Real-world problem-solving scenarios
- Tools and frameworks commonly used
- Industry standards and methodologies

Provide questions as a numbered list:
"""

        response = gemini_client.generate_text(prompt, max_tokens=800)
        questions = [q.strip() for q in response.split('\n') if q.strip() and any(char.isdigit() for char in q[:5])]
        
        if not questions:
            questions = response.split('\n')
            questions = [q.strip() for q in questions if q.strip() and len(q.strip()) > 20]
        
        return questions[:num_questions]

    except Exception as e:
        print(f"Error generating domain-specific questions: {str(e)}")
        return _get_default_domain_questions(domain, num_questions)

def _generate_fallback_questions(resume_data, jd_data, num_questions):
    """Generate basic fallback questions when AI fails"""
    skills = resume_data.get('skills', [])
    position = jd_data.get('position', 'this role')
    
    basic_questions = [
        f"Can you tell me about your experience with {skills[0] if skills else 'your primary technology stack'}?",
        f"What interests you most about {position}?",
        "Describe a challenging project you've worked on and how you overcame the difficulties.",
        "How do you handle working under tight deadlines?",
        "What's your approach to learning new technologies?",
        "Tell me about a time when you had to work with a difficult team member.",
        "How do you ensure the quality of your code/work?",
        "Where do you see yourself in the next 3-5 years?",
        "What questions do you have for us about the role or company?"
    ]
    
    # Randomize and return requested number
    random.shuffle(basic_questions)
    return basic_questions[:num_questions]

def _save_detailed_questions(questions, position):
    """Save detailed question structure for advanced analysis"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"outputs/interview_questions_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump({
                "position": position,
                "generated_at": datetime.now().isoformat(),
                "questions": questions
            }, f, indent=2, ensure_ascii=False)
        
        print(f"Detailed questions saved to: {filename}")
        
    except Exception as e:
        print(f"Error saving detailed questions: {str(e)}")

def _get_default_domain_questions(domain, num_questions):
    """Provide default questions when generation fails"""
    default_questions = {
        "frontend": [
            "How do you ensure cross-browser compatibility?",
            "Explain the difference between var, let, and const in JavaScript.",
            "How do you optimize website performance?",
            "What's your approach to responsive design?",
            "How do you handle state management in React/Vue?"
        ],
        "backend": [
            "How do you design RESTful APIs?",
            "Explain database indexing and when to use it.",
            "How do you handle authentication and authorization?",
            "What's your approach to error handling?",
            "How do you optimize database queries?"
        ],
        "devops": [
            "Explain your CI/CD pipeline setup.",
            "How do you handle container orchestration?",
            "What's your approach to monitoring and logging?",
            "How do you manage infrastructure as code?",
            "Describe your experience with cloud platforms."
        ],
        "data_science": [
            "How do you handle missing data in datasets?",
            "Explain the bias-variance tradeoff.",
            "What's your approach to feature engineering?",
            "How do you validate machine learning models?",
            "Describe your experience with A/B testing."
        ]
    }
    
    questions = default_questions.get(domain.lower(), [
        "Describe your technical experience.",
        "How do you approach problem-solving?",
        "What technologies are you most comfortable with?",
        "How do you handle challenging situations?",
        "What interests you about this field?"
    ])
    
    return questions[:num_questions]