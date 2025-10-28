import json
from datetime import datetime
from gemini_client import gemini_client

def provide_feedback(answer, question, question_context=None):
    """
    Provide comprehensive, personalized feedback for interview answers
    """
    try:
        # Determine question type and context for better feedback
        context_info = question_context or {}
        question_category = _determine_question_category(question)
        
        prompt = f"""
You are an expert interview coach and career counselor. Provide detailed, constructive feedback on this interview answer.

QUESTION ASKED: "{question}"
QUESTION CATEGORY: {question_category}
CANDIDATE'S ANSWER: "{answer}"

Analyze the answer and provide feedback in this structure:

STRENGTHS:
[What the candidate did well - be specific and encouraging]

AREAS FOR IMPROVEMENT:
[Specific areas that could be enhanced - constructive criticism]

MISSING ELEMENTS:
[Important points that should have been included]

COMMUNICATION ASSESSMENT:
- Clarity: [How clear and articulate was the response?]
- Structure: [Was the answer well-organized?]
- Confidence: [Did the candidate sound confident?]
- Relevance: [How relevant was the answer to the question?]

SUGGESTED IMPROVEMENTS:
[Specific actionable advice for better answers]

SAMPLE ENHANCED ANSWER:
[Provide a brief example of how the answer could be improved]

OVERALL SCORE: [X/10] with justification

Make the feedback encouraging but honest, actionable, and specific to help the candidate improve.
"""

        print("Generating detailed feedback...")
        feedback_response = gemini_client.generate_text(prompt, max_tokens=1200)
        
        # Save feedback for analysis
        _save_feedback_log(question, answer, feedback_response)
        
        return feedback_response

    except Exception as e:
        print(f"Error generating feedback: {str(e)}")
        return _generate_basic_feedback(answer, question)

def provide_progressive_feedback(all_answers, all_questions, overall_performance=True):
    """
    Provide comprehensive feedback across all interview questions
    """
    try:
        if not all_answers or not all_questions:
            return "No answers to analyze."
        
        # Prepare data for analysis
        qa_pairs = []
        for i, (question, answer) in enumerate(zip(all_questions, all_answers)):
            qa_pairs.append(f"Q{i+1}: {question}\nA{i+1}: {answer}\n")
        
        conversation_text = "\n".join(qa_pairs)
        
        prompt = f"""
You are a senior interview coach conducting a comprehensive interview debrief.

COMPLETE INTERVIEW TRANSCRIPT:
{conversation_text}

Provide a detailed overall assessment covering:

EXECUTIVE SUMMARY:
[Overall impression and interview performance summary]

PERFORMANCE BY CATEGORY:
- Technical Knowledge: [Score/10 and analysis]
- Communication Skills: [Score/10 and analysis] 
- Problem-Solving Ability: [Score/10 and analysis]
- Cultural Fit Indicators: [Score/10 and analysis]
- Leadership Potential: [Score/10 and analysis]

STRONGEST RESPONSES:
[Highlight 2-3 best answers with specific reasons]

AREAS NEEDING DEVELOPMENT:
[Identify key improvement areas with specific examples]

OVERALL INTERVIEW SCORE: [X/10]

NEXT STEPS & RECOMMENDATIONS:
1. [Immediate action item]
2. [Short-term development goal]
3. [Long-term skill building suggestion]

INTERVIEW PREPARATION TIPS:
[Specific advice for future interviews]

Provide honest, constructive feedback that will help the candidate grow professionally.
"""

        comprehensive_feedback = gemini_client.generate_text(prompt, max_tokens=1500)
        
        # Save comprehensive assessment
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"outputs/interview_assessment_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("COMPREHENSIVE INTERVIEW ASSESSMENT\n")
            f.write("="*50 + "\n\n")
            f.write(comprehensive_feedback)
            f.write(f"\n\nGenerated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            f.write(f"\nTotal Questions: {len(all_questions)}")
        
        return comprehensive_feedback

    except Exception as e:
        print(f"Error generating progressive feedback: {str(e)}")
        return f"Error generating comprehensive feedback: {str(e)}"

def analyze_communication_patterns(all_answers):
    """
    Analyze communication patterns and provide insights
    """
    try:
        combined_text = " ".join(all_answers)
        
        prompt = f"""
Analyze these interview responses for communication patterns:

RESPONSES: {combined_text}

Provide analysis on:

COMMUNICATION STYLE:
- Tone and approach
- Use of technical language
- Storytelling ability
- Confidence level

LINGUISTIC PATTERNS:
- Sentence structure
- Vocabulary richness  
- Use of examples
- Clarity of expression

AREAS FOR IMPROVEMENT:
- Specific communication weaknesses
- Suggested improvements
- Practice recommendations

STRENGTHS TO LEVERAGE:
- Natural communication abilities
- Effective techniques used
- Confident areas

Provide actionable insights for communication improvement.
"""

        analysis = gemini_client.generate_text(prompt, max_tokens=800)
        return analysis

    except Exception as e:
        print(f"Error analyzing communication patterns: {str(e)}")
        return "Unable to analyze communication patterns."

def generate_personalized_study_plan(feedback_history, target_role):
    """
    Generate a personalized study plan based on interview performance
    """
    try:
        prompt = f"""
Based on interview performance feedback, create a personalized improvement plan for {target_role}.

FEEDBACK HISTORY: {feedback_history}

Create a structured development plan:

IMMEDIATE FOCUS (Next 2 weeks):
[Most critical areas needing attention]

SHORT-TERM GOALS (1-2 months):
[Skills and knowledge to develop]

LONG-TERM DEVELOPMENT (3-6 months):
[Advanced skills and career growth areas]

For each area, provide:
- Specific learning resources
- Practice exercises
- Success metrics
- Timeline expectations

MOCK INTERVIEW SCHEDULE:
[Suggested practice schedule and focus areas]

Make the plan actionable and realistic for working professionals.
"""

        study_plan = gemini_client.generate_text(prompt, max_tokens=1000)
        
        # Save the study plan
        with open("outputs/personalized_study_plan.txt", 'w', encoding='utf-8') as f:
            f.write("PERSONALIZED INTERVIEW PREPARATION PLAN\n")
            f.write("="*50 + "\n\n")
            f.write(study_plan)
            f.write(f"\n\nGenerated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return study_plan

    except Exception as e:
        print(f"Error generating study plan: {str(e)}")
        return f"Error generating study plan: {str(e)}"

def _determine_question_category(question):
    """Determine the category of the interview question"""
    question_lower = question.lower()
    
    # Technical indicators
    technical_keywords = ['code', 'implement', 'algorithm', 'database', 'api', 'design', 'architecture', 
                         'performance', 'optimize', 'debug', 'programming', 'technology', 'framework']
    
    # Behavioral indicators
    behavioral_keywords = ['tell me about', 'describe a time', 'how do you handle', 'experience with',
                          'challenging situation', 'conflict', 'leadership', 'team', 'difficult']
    
    # Situational indicators
    situational_keywords = ['what would you do', 'how would you approach', 'if you were', 'scenario',
                           'imagine', 'suppose', 'what if']
    
    if any(keyword in question_lower for keyword in technical_keywords):
        return "technical"
    elif any(keyword in question_lower for keyword in behavioral_keywords):
        return "behavioral"  
    elif any(keyword in question_lower for keyword in situational_keywords):
        return "situational"
    else:
        return "general"

def _generate_basic_feedback(answer, question):
    """Generate basic feedback when AI fails"""
    answer_length = len(answer.split())
    
    if answer_length < 20:
        return """
FEEDBACK:
Your answer seems quite brief. Consider providing more details and examples to fully demonstrate your experience and knowledge.

SUGGESTIONS:
- Expand on your answer with specific examples
- Use the STAR method (Situation, Task, Action, Result) for behavioral questions
- Include quantifiable achievements where possible

SCORE: 4/10 - Answer needs more depth and detail.
"""
    elif answer_length > 200:
        return """
FEEDBACK:
Your answer is very detailed, which shows good knowledge. However, try to be more concise while still covering key points.

SUGGESTIONS:
- Focus on the most relevant aspects
- Structure your answer clearly
- Practice summarizing complex topics

SCORE: 6/10 - Good content but needs better structure and concision.
"""
    else:
        return """
FEEDBACK:
Your answer demonstrates good understanding and appropriate length.

SUGGESTIONS:
- Continue to use specific examples
- Maintain clear structure in your responses
- Show enthusiasm and confidence

SCORE: 7/10 - Solid response with room for enhancement.
"""

def _save_feedback_log(question, answer, feedback):
    """Save individual feedback for tracking improvement"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_entry = {
            "timestamp": timestamp,
            "question": question,
            "answer": answer,
            "feedback": feedback,
            "answer_length": len(answer.split())
        }
        
        # Append to feedback log
        log_file = "outputs/feedback_log.json"
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                feedback_log = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            feedback_log = []
        
        feedback_log.append(log_entry)
        
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(feedback_log, f, indent=2, ensure_ascii=False)
            
    except Exception as e:
        print(f"Error saving feedback log: {str(e)}")